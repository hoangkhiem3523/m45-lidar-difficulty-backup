"""T1.6 — Core mathematical & audit P0 invariant tests (B6, C6, B2, E4, E5, E11, A1, A4, A5, E9)."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock

import numpy as np
import pandas as pd
from nuscenes.utils.data_classes import Box
from pyquaternion import Quaternion

from src.geometry_pilot import (
    compute_bev_grid_occupancy,
    compute_normalized_pca_ratio,
    compute_pilot_features,
    compute_robust_spans,
)
from src.nusc_utils import extract_clean_local_points, get_safe_velocity
from src.scoring import (
    TIER_GREEN,
    TIER_RED,
    TIER_UNOBSERVABLE,
    TIER_YELLOW,
    classify_pilot,
    compute_risk_score,
)
from src.select_blind_cases import select_blind_cases


class TestCoreInvariants(unittest.TestCase):
    def setUp(self) -> None:
        self.pilot_cfg = {
            "min_pts_for_pca": 3,
            "red_max_density": 0.5,
            "yellow_max_density": 2.0,
            "l_shape_class_prefixes": ["vehicle."],
            "min_pca_spread_ratio": 0.15,
            "min_span_x": 0.35,
            "min_span_y": 0.35,
            "span_quantile_min_pts": 10,
            "span_q_low": 0.05,
            "span_q_high": 0.95,
            "bev_grid_nx": 4,
            "bev_grid_ny": 2,
            "min_bev_grid_occ": 0.375,
            "min_z_span_ratio": 0.25,
            "require_camera_visible": True,
            "risk_weights": {"density": 0.45, "geometry": 0.35, "camera": 0.20},
        }

    def test_b6_asymmetric_box_axis_lock(self) -> None:
        """B6: Box l=10 (X), w=2 (Y) with points along local +X must give span_x=1.0, span_y=0.0."""
        # nuScenes Box size = [w, l, h]
        box = Box(center=[0.0, 0.0, 0.0], size=[2.0, 10.0, 2.0], orientation=Quaternion())
        pts = np.column_stack([np.linspace(-5.0, 5.0, 5), np.zeros(5), np.zeros(5)]).astype(np.float32)
        local = extract_clean_local_points(pts, box, z_cut_max_m=0.0, z_cut_height_ratio=0.0)
        sx, sy, _sz = compute_robust_spans(local, w=2.0, l=10.0, h=2.0, quantile_min_pts=10)
        self.assertAlmostEqual(sx, 1.0, places=4)
        self.assertAlmostEqual(sy, 0.0, places=4)

    def test_c6_se3_rigid_transform_invariance(self) -> None:
        """C6: Applying any SE(3) rigid transform to both box & cloud leaves all Pilot features invariant."""
        w, l, h = 2.4, 8.0, 2.5
        box0 = Box(center=[0.0, 0.0, 0.0], size=[w, l, h], orientation=Quaternion())
        edge_x = np.column_stack([np.linspace(-3.8, 3.8, 12), np.full(12, -1.1), np.linspace(-0.5, 1.0, 12)])
        edge_y = np.column_stack([np.full(8, -3.8), np.linspace(-1.1, 1.1, 8), np.linspace(-0.4, 0.9, 8)])
        pts0 = np.vstack([edge_x, edge_y]).astype(np.float32)

        local0 = extract_clean_local_points(pts0, box0, z_cut_max_m=0.15, z_cut_height_ratio=0.15)
        feats0 = compute_pilot_features(local0, w=w, l=l, h=h, pilot_cfg=self.pilot_cfg)

        # Arbitrary SE(3): rotate around arbitrary axis + translate
        q_rand = Quaternion(axis=[0.2, -0.3, 0.93], angle=1.23)
        t_rand = np.array([17.5, -24.2, 3.1], dtype=np.float64)
        pts1 = (pts0.astype(np.float64) @ q_rand.rotation_matrix.T + t_rand).astype(np.float32)
        box1 = Box(center=t_rand.tolist(), size=[w, l, h], orientation=q_rand)

        local1 = extract_clean_local_points(pts1, box1, z_cut_max_m=0.15, z_cut_height_ratio=0.15)
        feats1 = compute_pilot_features(local1, w=w, l=l, h=h, pilot_cfg=self.pilot_cfg)

        for key in ("num_pts_box", "density", "pca_ratio", "span_x", "span_y", "bev_grid_occ", "z_span_ratio"):
            self.assertAlmostEqual(feats0[key], feats1[key], places=3, msg=f"SE(3) drift on {key}")

    def test_b2_bus_l_shape_fairness_and_scale_blindness_guard(self) -> None:
        """B2: Normalized PCA rescues true bus L-shape; span + BEV grid blocks small corner clump."""
        w, l, h = 3.0, 12.0, 3.2
        # True L-shape along full bus length and width
        edge_x = np.column_stack([np.linspace(-5.8, 5.8, 20), np.full(20, -1.4), np.zeros(20)])
        edge_y = np.column_stack([np.full(10, -5.8), np.linspace(-1.4, 1.4, 10), np.zeros(10)])
        bus_l = np.vstack([edge_x, edge_y]).astype(np.float32)
        feats_l = compute_pilot_features(bus_l, w=w, l=l, h=h, pilot_cfg=self.pilot_cfg)
        self.assertGreater(feats_l["pca_ratio"], feats_l["pca_ratio_raw"])
        self.assertGreaterEqual(feats_l["pca_ratio"], 0.15)
        self.assertGreaterEqual(feats_l["span_x"], 0.35)
        self.assertGreaterEqual(feats_l["span_y"], 0.35)
        self.assertGreaterEqual(feats_l["bev_grid_occ"], 0.375)

        # Scale-blindness trap: tiny 2.0m x 0.5m clump at one corner of the 12m x 3m bus
        gx, gy = np.meshgrid(np.linspace(-5.9, -3.9, 5), np.linspace(-1.45, -0.95, 5))
        clump = np.column_stack([gx.ravel(), gy.ravel(), np.zeros(gx.size)]).astype(np.float32)
        feats_c = compute_pilot_features(clump, w=w, l=l, h=h, pilot_cfg=self.pilot_cfg)
        # Normalized PCA looks ~1.0 (false easy trap!), but span_x, span_y, and bev_grid_occ catch it!
        self.assertGreater(feats_c["pca_ratio"], 0.5)
        self.assertLess(feats_c["span_x"], 0.35)
        self.assertLess(feats_c["span_y"], 0.35)
        self.assertLess(feats_c["bev_grid_occ"], 0.375)

        tier, reason = classify_pilot(
            num_pts=feats_c["num_pts_box"],
            density=3.0,
            pca_ratio=feats_c["pca_ratio"],
            cam_visible=True,
            pilot_cfg=self.pilot_cfg,
            class_name="vehicle.bus.rigid",
            span_x=feats_c["span_x"],
            span_y=feats_c["span_y"],
            bev_grid_occ=feats_c["bev_grid_occ"],
        )
        self.assertEqual(tier, TIER_YELLOW)
        self.assertIn("low_span", reason)
        self.assertIn("clumped_bev_grid", reason)

    def test_e4_adaptive_ground_cut_and_outlier_resistance(self) -> None:
        """E4: Adaptive bottom cut preserves low traffic_cone; P95-P05 resists 1-point noise outlier."""
        # Traffic cone h=0.75m -> z_cut = min(0.15, 0.15*0.75) = 0.1125m -> z_min_keep = -0.375 + 0.1125 = -0.2625m
        cone = Box(center=[0.0, 0.0, 0.0], size=[0.4, 0.4, 0.75], orientation=Quaternion())
        pts = np.array(
            [
                [0.0, 0.0, -0.35],   # ground leakage -> cut
                [0.0, 0.0, -0.25],   # kept by adaptive cut (would be wrongly cut by fixed 0.15m -> -0.225m!)
                [0.0, 0.0, 0.20],    # top of cone -> kept
            ],
            dtype=np.float32,
        )
        clean = extract_clean_local_points(pts, cone, z_cut_max_m=0.15, z_cut_height_ratio=0.15)
        self.assertEqual(clean.shape[0], 2)

        # Single outlier test: 19 points clustered in [0.0, 0.2] + 1 outlier at 4.9 in l=10m box
        cluster = np.column_stack([np.linspace(0.0, 0.2, 19), np.zeros(19), np.zeros(19)])
        outlier = np.array([[4.9, 0.0, 0.0]])
        pts_out = np.vstack([cluster, outlier]).astype(np.float32)
        sx, _sy, _sz = compute_robust_spans(pts_out, w=2.0, l=10.0, h=2.0, quantile_min_pts=10)
        self.assertLess(sx, 0.10)  # raw max-min would have been 0.49!

    def test_b2_class_aware_non_vehicle_not_penalized_for_l_shape(self) -> None:
        """Non-vehicle (pedestrian) with dense points is Green without L-shape requirement."""
        tier, reason = classify_pilot(
            num_pts=15,
            density=20.0,
            pca_ratio=0.05,
            cam_visible=True,
            pilot_cfg=self.pilot_cfg,
            class_name="human.pedestrian.adult",
            span_x=0.1,
            span_y=0.1,
            bev_grid_occ=0.125,
        )
        self.assertEqual(tier, TIER_GREEN)
        self.assertEqual(reason, "ok_dense_non_vehicle")

    def test_e11_safe_velocity_nan_handling(self) -> None:
        """E11: NaN velocity must map to Unknown_Velocity, never 0.0/Static."""
        mock_nusc = MagicMock()
        mock_nusc.box_velocity.return_value = np.array([np.nan, np.nan, np.nan])
        spd, state = get_safe_velocity(mock_nusc, "tok_nan", moving_speed_mps=0.5)
        self.assertTrue(np.isnan(spd))
        self.assertEqual(state, "Unknown_Velocity")

        mock_nusc.box_velocity.return_value = np.array([0.2, 0.1, 0.0])
        spd, state = get_safe_velocity(mock_nusc, "tok_static", moving_speed_mps=0.5)
        self.assertEqual(state, "Static")

        mock_nusc.box_velocity.return_value = np.array([3.0, 4.0, 0.0])
        spd, state = get_safe_velocity(mock_nusc, "tok_move", moving_speed_mps=0.5)
        self.assertAlmostEqual(spd, 5.0, places=3)
        self.assertEqual(state, "Moving")

    def test_d2_risk_score_bounds_and_monotonicity(self) -> None:
        """D2-lite: risk_score in [0, 1] and harder case scores strictly higher than easy case."""
        easy = compute_risk_score(
            num_pts=50, density=5.0, pca_ratio=0.4, span_x=0.8, span_y=0.8,
            bev_grid_occ=0.75, z_span_ratio=0.8, cam_visible=True,
            pilot_cfg=self.pilot_cfg, class_name="vehicle.car",
        )
        hard = compute_risk_score(
            num_pts=3, density=0.3, pca_ratio=0.05, span_x=0.1, span_y=0.1,
            bev_grid_occ=0.125, z_span_ratio=0.1, cam_visible=False,
            pilot_cfg=self.pilot_cfg, class_name="vehicle.car",
        )
        unobs = compute_risk_score(
            num_pts=0, density=0.0, pca_ratio=0.0, span_x=0.0, span_y=0.0,
            bev_grid_occ=0.0, z_span_ratio=0.0, cam_visible=False,
            pilot_cfg=self.pilot_cfg, class_name="vehicle.car",
        )
        self.assertGreaterEqual(easy, 0.0)
        self.assertLessEqual(hard, 1.0)
        self.assertEqual(unobs, 1.0)
        self.assertGreater(hard, easy)

    def test_a1_a4_a5_e9_select_blind_cases_invariants(self) -> None:
        """A1+A4+A5+E9: Excludes Unobservable, enforces unique instances, builds Control + Warmup + Sentinel."""
        rows = []
        # 5 Unobservable rows (must be excluded)
        for i in range(5):
            rows.append({
                "sample_token": f"s_{i}", "ann_token": f"u_{i}", "instance_token": f"inst_u_{i}",
                "class": "vehicle.car", "dist": 50.0, "num_pts": 0, "density": 0.0, "pca_ratio": 0.0,
                "cam_visible": True, "tier_baseline": TIER_UNOBSERVABLE, "tier_pilot": TIER_UNOBSERVABLE, "reason": "zero",
            })
        # 10 Baseline_Red (each instance repeated twice -> must deduplicate!)
        for i in range(10):
            for dup in range(2):
                rows.append({
                    "sample_token": f"sb_{i}_{dup}", "ann_token": f"ab_{i}_{dup}", "instance_token": f"inst_b_{i}",
                    "class": "human.pedestrian.adult" if i % 2 == 0 else "vehicle.car",
                    "dist": 15.0 if i < 5 else 35.0, "num_pts": 4, "density": 5.0, "pca_ratio": 0.3,
                    "cam_visible": True, "tier_baseline": TIER_RED, "tier_pilot": TIER_GREEN, "reason": "ok",
                })
        # 10 Pilot_Red
        for i in range(10):
            rows.append({
                "sample_token": f"sp_{i}", "ann_token": f"ap_{i}", "instance_token": f"inst_p_{i}",
                "class": "vehicle.bus.rigid" if i % 2 == 0 else "vehicle.car",
                "dist": 25.0 if i < 5 else 55.0, "num_pts": 8, "density": 0.3, "pca_ratio": 0.05,
                "cam_visible": True, "tier_baseline": TIER_YELLOW, "tier_pilot": TIER_RED, "reason": "low_density",
            })
        # 15 Control / Warmup candidates (Pilot != Red)
        for i in range(15):
            rows.append({
                "sample_token": f"sc_{i}", "ann_token": f"ac_{i}", "instance_token": f"inst_c_{i}",
                "class": "vehicle.car", "dist": 12.0 + i * 2.0, "num_pts": 25, "density": 3.0, "pca_ratio": 0.4,
                "cam_visible": True, "tier_baseline": TIER_GREEN, "tier_pilot": TIER_GREEN, "reason": "ok",
            })

        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "hard.csv"
            pd.DataFrame(rows).to_csv(csv_path, index=False)

            pub, sec, man = select_blind_cases(
                hard_case_csv=csv_path,
                n_baseline_red=6,
                n_pilot_red=6,
                n_control=4,
                n_warmup=2,
                n_sentinel=2,
                seed=42,
                annotators=("A", "B"),
            )
            self.assertEqual(len(pub), 18)  # 6 + 6 + 4 + 2
            self.assertEqual(sec["instance_token"].nunique(), 18)  # A1: zero duplicate instances
            self.assertTrue((sec["num_pts"] > 0).all())  # A5: zero Unobservable
            self.assertEqual(sec["source_group"].value_counts().to_dict()["Control"], 4)  # A4
            # E9: each annotator has 2 warmup + 16 main + 2 sentinel = 20 rows, warmup first
            for ann in ("A", "B"):
                sub = man[man["annotator"] == ann].reset_index(drop=True)
                self.assertEqual(len(sub), 20)
                self.assertTrue(sub.iloc[:2]["is_warmup"].all())
                self.assertEqual(int(sub["is_sentinel"].sum()), 2)


if __name__ == "__main__":
    unittest.main()
