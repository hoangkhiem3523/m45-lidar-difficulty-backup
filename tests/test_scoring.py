"""Unit tests for J1.3 Baseline & Pilot scoring rules (src/scoring.py)."""

from __future__ import annotations

import unittest

from src.scoring import (
    DATA_CONTRACT_COLUMNS,
    TIER_GREEN,
    TIER_RED,
    TIER_UNOBSERVABLE,
    TIER_YELLOW,
    classify_baseline,
    classify_pilot,
)


class TestScoringRules(unittest.TestCase):
    def setUp(self) -> None:
        self.baseline_cfg = {
            "red_max_pts": 5,
            "yellow_max_pts": 15,
        }
        self.pilot_cfg = {
            "min_pts_for_pca": 3,
            "red_max_density": 0.5,
            "yellow_max_density": 2.0,
            "min_pca_spread_ratio": 0.15,
            "require_camera_visible": True,
        }

    def test_baseline_thresholds(self) -> None:
        self.assertEqual(classify_baseline(0, self.baseline_cfg), TIER_UNOBSERVABLE)
        self.assertEqual(classify_baseline(1, self.baseline_cfg), TIER_RED)
        self.assertEqual(classify_baseline(5, self.baseline_cfg), TIER_RED)
        self.assertEqual(classify_baseline(6, self.baseline_cfg), TIER_YELLOW)
        self.assertEqual(classify_baseline(15, self.baseline_cfg), TIER_YELLOW)
        self.assertEqual(classify_baseline(16, self.baseline_cfg), TIER_GREEN)

    def test_baseline_respects_custom_config(self) -> None:
        custom = {"red_max_pts": 2, "yellow_max_pts": 4}
        self.assertEqual(classify_baseline(3, custom), TIER_YELLOW)
        self.assertEqual(classify_baseline(5, custom), TIER_GREEN)

    def test_pilot_separates_unobservable_and_forces_red_for_lt_min_pts_for_pca(self) -> None:
        tier0, reason0 = classify_pilot(
            num_pts=0,
            density=0.0,
            pca_ratio=0.0,
            cam_visible=True,
            pilot_cfg=self.pilot_cfg,
        )
        self.assertEqual(tier0, TIER_UNOBSERVABLE)
        self.assertIn("unobservable", reason0)

        for n in (1, 2):
            tier, reason = classify_pilot(
                num_pts=n,
                density=10.0,  # even with high density on tiny object
                pca_ratio=0.9,
                cam_visible=True,
                pilot_cfg=self.pilot_cfg,
            )
            self.assertEqual(tier, TIER_RED)
            self.assertIn("lt_min_pts_for_pca", reason)

    def test_pilot_red_on_low_density(self) -> None:
        tier, reason = classify_pilot(
            num_pts=4,
            density=0.45,
            pca_ratio=0.30,
            cam_visible=True,
            pilot_cfg=self.pilot_cfg,
        )
        self.assertEqual(tier, TIER_RED)
        self.assertIn("low_density", reason)

    def test_pilot_red_on_i_shape_without_camera(self) -> None:
        tier, reason = classify_pilot(
            num_pts=12,
            density=1.8,
            pca_ratio=0.05,
            cam_visible=False,
            pilot_cfg=self.pilot_cfg,
        )
        self.assertEqual(tier, TIER_RED)
        self.assertIn("i_shape_pca", reason)
        self.assertIn("cam_not_visible", reason)

    def test_pilot_yellow_on_i_shape_with_camera(self) -> None:
        tier, reason = classify_pilot(
            num_pts=25,
            density=3.0,
            pca_ratio=0.08,
            cam_visible=True,
            pilot_cfg=self.pilot_cfg,
        )
        self.assertEqual(tier, TIER_YELLOW)
        self.assertIn("i_shape_pca", reason)

    def test_pilot_yellow_on_medium_density(self) -> None:
        tier, reason = classify_pilot(
            num_pts=12,
            density=1.5,
            pca_ratio=0.30,
            cam_visible=True,
            pilot_cfg=self.pilot_cfg,
        )
        self.assertEqual(tier, TIER_YELLOW)
        self.assertIn("medium_density", reason)

    def test_pilot_green_when_dense_l_shape_and_visible(self) -> None:
        tier, reason = classify_pilot(
            num_pts=40,
            density=4.5,
            pca_ratio=0.35,
            cam_visible=True,
            pilot_cfg=self.pilot_cfg,
        )
        self.assertEqual(tier, TIER_GREEN)
        self.assertEqual(reason, "ok_dense_l_shape")

    def test_pilot_ignores_camera_when_disabled_in_config(self) -> None:
        cfg_no_cam = dict(self.pilot_cfg, require_camera_visible=False)
        tier, reason = classify_pilot(
            num_pts=40,
            density=4.5,
            pca_ratio=0.35,
            cam_visible=False,
            pilot_cfg=cfg_no_cam,
        )
        self.assertEqual(tier, TIER_GREEN)
        self.assertNotIn("cam_not_visible", reason)

    def test_data_contract_columns_exact(self) -> None:
        expected = [
            "sample_token",
            "ann_token",
            "class",
            "dist",
            "num_pts",
            "w",
            "l",
            "h",
            "visibility",
            "density",
            "pca_ratio",
            "cam_visible",
            "tier_baseline",
            "tier_pilot",
            "reason",
        ]
        self.assertEqual(DATA_CONTRACT_COLUMNS, expected)


if __name__ == "__main__":
    unittest.main()
