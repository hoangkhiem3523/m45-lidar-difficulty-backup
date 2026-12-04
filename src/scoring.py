"""J1.3 (v2) — Baseline vs Pilot difficulty scoring pipeline (M45 — Master Audit P0).

Additive Data Contract output (`outputs/reports/hard_case_list.csv`):
- First 15 columns (`DATA_CONTRACT_COLUMNS`, preserved identically):
    sample_token, ann_token, class, dist, num_pts, w, l, h, visibility,
    density, pca_ratio, cam_visible, tier_baseline, tier_pilot, reason
- Appended v2 columns (`EXTENDED_COLUMNS`):
    instance_token, num_pts_raw_meta, is_unobservable, pca_ratio_raw,
    span_x, span_y, bev_grid_occ, z_span_ratio, cam_channel, cam_occl_ratio,
    velocity_mps, motion_state, risk_score, track_max_pts, config_sha256

Audit P0 invariants enforced:
- A5: `num_pts == 0` -> `Unobservable` tier (separated before density/PCA/baseline).
- A6: `visibility` (GT) is NEVER used as an input feature in scoring (validation only).
- A7: Both `classify_baseline` and `classify_pilot` consume the exact same clean point count.
- B1+E6: Camera visibility uses min 2D bbox pixels + LiDAR depth consistency occlusion.
- B2+E4+E5: Vehicle L-shape check combines normalized PCA, robust span_x/y, and 4x2 BEV grid.
- D1/D2/D4: Computes `track_max_pts`, continuous `risk_score`, and `config_sha256`.
- E11: Velocity NaN -> `Unknown_Velocity` (never coerced to 0).

Usage:
    python src/scoring.py
    python src/scoring.py --limit-samples 5 --output outputs/reports/_smoke.csv
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Tuple

import numpy as np
import pandas as pd
from tqdm import tqdm

try:
    from src.geometry_pilot import compute_pilot_features
    from src.nusc_utils import (
        compute_config_sha256,
        extract_clean_local_points,
        get_safe_velocity,
        load_config,
        load_gt_boxes_in_lidar,
        load_lidar_points,
        load_nuscenes,
        project_box_to_camera_detail,
        project_lidar_to_cameras,
    )
except ImportError:
    from geometry_pilot import compute_pilot_features
    from nusc_utils import (
        compute_config_sha256,
        extract_clean_local_points,
        get_safe_velocity,
        load_config,
        load_gt_boxes_in_lidar,
        load_lidar_points,
        load_nuscenes,
        project_box_to_camera_detail,
        project_lidar_to_cameras,
    )

TIER_UNOBSERVABLE = "Unobservable"
TIER_RED = "Red"
TIER_YELLOW = "Yellow"
TIER_GREEN = "Green"

DATA_CONTRACT_COLUMNS: List[str] = [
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

EXTENDED_COLUMNS: List[str] = [
    "instance_token",
    "num_pts_raw_meta",
    "is_unobservable",
    "pca_ratio_raw",
    "span_x",
    "span_y",
    "bev_grid_occ",
    "z_span_ratio",
    "cam_channel",
    "cam_occl_ratio",
    "velocity_mps",
    "motion_state",
    "risk_score",
    "track_max_pts",
    "config_sha256",
]

ALL_OUTPUT_COLUMNS: List[str] = DATA_CONTRACT_COLUMNS + EXTENDED_COLUMNS


def _is_l_shape_class(class_name: Optional[str], pilot_cfg: Mapping[str, Any]) -> bool:
    """Return True if the object class should undergo vehicle L-shape geometry checks."""
    if class_name is None:
        return True
    prefixes = tuple(pilot_cfg.get("l_shape_class_prefixes", ["vehicle."]))
    return any(str(class_name).startswith(p) for p in prefixes)


def classify_baseline(num_pts: int, baseline_cfg: Mapping[str, Any]) -> str:
    """Classify difficulty using unified clean point count only (Baseline).

    Separates `num_pts <= 0` into `Unobservable` (A5).
    """
    if num_pts <= 0:
        return TIER_UNOBSERVABLE
    red_max = int(baseline_cfg["red_max_pts"])
    yellow_max = int(baseline_cfg["yellow_max_pts"])
    if num_pts <= red_max:
        return TIER_RED
    if num_pts <= yellow_max:
        return TIER_YELLOW
    return TIER_GREEN


def classify_pilot(
    num_pts: int,
    density: float,
    pca_ratio: float,
    cam_visible: bool,
    pilot_cfg: Mapping[str, Any],
    class_name: Optional[str] = None,
    span_x: Optional[float] = None,
    span_y: Optional[float] = None,
    bev_grid_occ: Optional[float] = None,
    z_span_ratio: Optional[float] = None,
) -> Tuple[str, str]:
    """Classify difficulty using footprint density, normalized L-shape geometry, and 2D camera check.

    Note (A6): Ground-truth `visibility` is strictly forbidden here.

    Returns:
        (tier, reason) where tier is one of {"Unobservable", "Red", "Yellow", "Green"}.
    """
    if num_pts <= 0:
        return TIER_UNOBSERVABLE, "unobservable_zero_pts"

    min_pts_pca = int(pilot_cfg["min_pts_for_pca"])
    red_max_density = float(pilot_cfg["red_max_density"])
    yellow_max_density = float(pilot_cfg["yellow_max_density"])
    min_pca_ratio = float(pilot_cfg["min_pca_spread_ratio"])
    min_span_x = float(pilot_cfg.get("min_span_x", 0.35))
    min_span_y = float(pilot_cfg.get("min_span_y", 0.35))
    min_bev_grid_occ = float(pilot_cfg.get("min_bev_grid_occ", 0.375))
    require_cam = bool(pilot_cfg["require_camera_visible"])

    cam_missing = require_cam and (not cam_visible)

    # Mandatory guardrail: 1..2 points cannot run stable PCA -> force Red
    if num_pts < min_pts_pca:
        reasons = [f"lt_min_pts_for_pca({num_pts}<{min_pts_pca})"]
        if cam_missing:
            reasons.append("cam_not_visible")
        return TIER_RED, ";".join(reasons)

    check_l_shape = _is_l_shape_class(class_name, pilot_cfg)

    geom_reasons: List[str] = []
    if check_l_shape:
        if pca_ratio < min_pca_ratio:
            geom_reasons.append(f"i_shape_pca({pca_ratio:.3f}<{min_pca_ratio})")
        if (span_x is not None and span_x < min_span_x) or (
            span_y is not None and span_y < min_span_y
        ):
            sx_str = f"{span_x:.2f}" if span_x is not None else "na"
            sy_str = f"{span_y:.2f}" if span_y is not None else "na"
            geom_reasons.append(f"low_span(x={sx_str},y={sy_str})")
        if bev_grid_occ is not None and bev_grid_occ < min_bev_grid_occ:
            geom_reasons.append(f"clumped_bev_grid({bev_grid_occ:.3f}<{min_bev_grid_occ})")

    weak_geom = len(geom_reasons) > 0

    # Red conditions
    red_reasons: List[str] = []
    if density <= red_max_density:
        red_reasons.append(f"low_density({density:.3f}<={red_max_density})")
    if weak_geom and cam_missing:
        red_reasons.extend(geom_reasons)
        red_reasons.append("cam_not_visible")

    if red_reasons:
        return TIER_RED, ";".join(red_reasons)

    # Yellow conditions
    yellow_reasons: List[str] = []
    if density <= yellow_max_density:
        yellow_reasons.append(f"medium_density({density:.3f}<={yellow_max_density})")
    if weak_geom:
        yellow_reasons.extend(geom_reasons)
    if cam_missing:
        yellow_reasons.append("cam_not_visible")

    if yellow_reasons:
        return TIER_YELLOW, ";".join(yellow_reasons)

    ok_tag = "ok_dense_l_shape" if check_l_shape else "ok_dense_non_vehicle"
    return TIER_GREEN, ok_tag


def compute_risk_score(
    num_pts: int,
    density: float,
    pca_ratio: float,
    span_x: float,
    span_y: float,
    bev_grid_occ: float,
    z_span_ratio: float,
    cam_visible: bool,
    pilot_cfg: Mapping[str, Any],
    class_name: Optional[str] = None,
) -> float:
    """Compute continuous annotation risk score in [0.0, 1.0] (higher = harder, D2-lite)."""
    if num_pts <= 0:
        return 1.0

    weights = pilot_cfg.get("risk_weights", {})
    w_dens = float(weights.get("density", 0.45))
    w_geom = float(weights.get("geometry", 0.35))
    w_cam = float(weights.get("camera", 0.20))
    w_sum = max(w_dens + w_geom + w_cam, 1e-6)

    min_pts_pca = int(pilot_cfg["min_pts_for_pca"])
    yellow_max_density = max(float(pilot_cfg["yellow_max_density"]), 1e-6)
    min_pca_ratio = max(float(pilot_cfg["min_pca_spread_ratio"]), 1e-6)
    min_span_x = max(float(pilot_cfg.get("min_span_x", 0.35)), 1e-6)
    min_span_y = max(float(pilot_cfg.get("min_span_y", 0.35)), 1e-6)
    min_grid = max(float(pilot_cfg.get("min_bev_grid_occ", 0.375)), 1e-6)
    min_z = max(float(pilot_cfg.get("min_z_span_ratio", 0.25)), 1e-6)
    require_cam = bool(pilot_cfg.get("require_camera_visible", True))

    density_risk = float(np.clip(1.0 - (density / yellow_max_density), 0.0, 1.0))

    if num_pts < min_pts_pca:
        geom_risk = 1.0
    elif _is_l_shape_class(class_name, pilot_cfg):
        r_pca = float(np.clip(1.0 - (pca_ratio / min_pca_ratio), 0.0, 1.0))
        r_span = float(np.clip(1.0 - min(span_x / min_span_x, span_y / min_span_y), 0.0, 1.0))
        r_grid = float(np.clip(1.0 - (bev_grid_occ / min_grid), 0.0, 1.0))
        geom_risk = (r_pca + r_span + r_grid) / 3.0
    else:
        geom_risk = float(np.clip(1.0 - (z_span_ratio / min_z), 0.0, 1.0))

    cam_risk = 0.0 if (not require_cam or cam_visible) else 1.0

    score = (w_dens * density_risk + w_geom * geom_risk + w_cam * cam_risk) / w_sum
    return round(float(np.clip(score, 0.0, 1.0)), 4)


def score_dataset(
    objects_df: pd.DataFrame,
    cfg: Mapping[str, Any],
    limit_samples: Optional[int] = None,
    config_sha256: str = "",
) -> pd.DataFrame:
    """Compute Baseline and Pilot v2 difficulty tiers for all objects in `objects_df`."""
    if objects_df.empty:
        return pd.DataFrame(columns=ALL_OUTPUT_COLUMNS)

    dataset_cfg = cfg["dataset"]
    baseline_cfg = cfg["baseline"]
    pilot_cfg = cfg["pilot"]
    gf_cfg = cfg.get("ground_filter", {})
    cam_cfg = cfg.get("camera", {})
    motion_cfg = cfg.get("motion", {})

    min_pts_pca = int(pilot_cfg["min_pts_for_pca"])
    min_distance = float(cfg.get("multisweep", {}).get("min_distance_m", 1.0))
    z_cut_max = float(gf_cfg.get("z_cut_max_m", 0.15))
    z_cut_ratio = float(gf_cfg.get("z_cut_height_ratio", 0.15))
    img_size = (int(cam_cfg.get("img_width", 1600)), int(cam_cfg.get("img_height", 900)))
    moving_speed_mps = float(motion_cfg.get("moving_speed_mps", 0.5))

    nusc = load_nuscenes(
        dataroot=dataset_cfg["dataroot"],
        version=dataset_cfg["version"],
    )

    sample_tokens = list(dict.fromkeys(objects_df["sample_token"].tolist()))
    if limit_samples is not None:
        sample_tokens = sample_tokens[: max(0, int(limit_samples))]

    target_df = objects_df[objects_df["sample_token"].isin(sample_tokens)].copy()
    grouped = target_df.groupby("sample_token", sort=False)

    out_rows: List[Dict[str, Any]] = []
    for sample_token in tqdm(sample_tokens, desc="Scoring samples (v2)"):
        pts = load_lidar_points(
            nusc=nusc,
            sample_token=sample_token,
            nsweeps=1,
            min_distance=min_distance,
        )
        cam_lidar_cache = project_lidar_to_cameras(
            nusc=nusc,
            sample_token=sample_token,
            points_lidar=pts,
            img_size=img_size,
        )
        boxes = load_gt_boxes_in_lidar(nusc, sample_token)
        boxes_by_token = {b.token: b for b in boxes}

        sample_rows = grouped.get_group(sample_token)
        for rec in sample_rows.to_dict(orient="records"):
            ann_token = str(rec["ann_token"])
            class_name = str(rec["class"])
            num_pts_raw_meta = int(rec["num_pts"])
            w = float(rec["w"])
            l = float(rec["l"])
            h = float(rec["h"])

            ann_rec = nusc.get("sample_annotation", ann_token)
            instance_token = str(ann_rec["instance_token"])
            vel_mps, motion_state = get_safe_velocity(
                nusc=nusc,
                ann_token=ann_token,
                moving_speed_mps=moving_speed_mps,
            )

            box = boxes_by_token.get(ann_token)
            if box is None:
                num_pts_clean = 0
                density = 0.0
                pca_ratio = 0.0
                pca_ratio_raw = 0.0
                span_x = 0.0
                span_y = 0.0
                bev_grid_occ = 0.0
                z_span_ratio = 0.0
                cam_visible = False
                cam_channel = ""
                cam_occl_ratio = 0.0
                tier_base = TIER_UNOBSERVABLE
                tier_pilot = TIER_UNOBSERVABLE
                reason = "missing_gt_box"
                risk_score = 1.0
            else:
                # A7 + B4 + E4: Unified clean local point count for both Baseline and Pilot
                local_pts = extract_clean_local_points(
                    points_xyz=pts,
                    box=box,
                    z_cut_max_m=z_cut_max,
                    z_cut_height_ratio=z_cut_ratio,
                )
                feats = compute_pilot_features(
                    local_pts=local_pts,
                    w=w,
                    l=l,
                    h=h,
                    min_pts_for_pca=min_pts_pca,
                    pilot_cfg=pilot_cfg,
                )
                num_pts_clean = int(feats["num_pts_box"])
                density = float(feats["density"])
                pca_ratio = float(feats["pca_ratio"])
                pca_ratio_raw = float(feats["pca_ratio_raw"])
                span_x = float(feats["span_x"])
                span_y = float(feats["span_y"])
                bev_grid_occ = float(feats["bev_grid_occ"])
                z_span_ratio = float(feats["z_span_ratio"])

                cam_detail = project_box_to_camera_detail(
                    nusc=nusc,
                    sample_token=sample_token,
                    ann_token=ann_token,
                    img_size=img_size,
                    camera_cfg=cam_cfg,
                    cam_lidar_cache=cam_lidar_cache,
                )
                cam_visible = bool(cam_detail["cam_visible"])
                cam_channel = str(cam_detail["cam_channel"] or "")
                cam_occl_ratio = float(cam_detail["occl_ratio"])

                tier_base = classify_baseline(num_pts_clean, baseline_cfg)
                tier_pilot, reason = classify_pilot(
                    num_pts=num_pts_clean,
                    density=density,
                    pca_ratio=pca_ratio,
                    cam_visible=cam_visible,
                    pilot_cfg=pilot_cfg,
                    class_name=class_name,
                    span_x=span_x,
                    span_y=span_y,
                    bev_grid_occ=bev_grid_occ,
                    z_span_ratio=z_span_ratio,
                )
                risk_score = compute_risk_score(
                    num_pts=num_pts_clean,
                    density=density,
                    pca_ratio=pca_ratio,
                    span_x=span_x,
                    span_y=span_y,
                    bev_grid_occ=bev_grid_occ,
                    z_span_ratio=z_span_ratio,
                    cam_visible=cam_visible,
                    pilot_cfg=pilot_cfg,
                    class_name=class_name,
                )

            out_rows.append(
                {
                    # 15 original DATA_CONTRACT_COLUMNS
                    "sample_token": sample_token,
                    "ann_token": ann_token,
                    "class": class_name,
                    "dist": float(rec["dist"]),
                    "num_pts": num_pts_clean,
                    "w": w,
                    "l": l,
                    "h": h,
                    "visibility": int(rec["visibility"]),  # A6: preserved for EDA/validation only
                    "density": density,
                    "pca_ratio": pca_ratio,
                    "cam_visible": bool(cam_visible),
                    "tier_baseline": tier_base,
                    "tier_pilot": tier_pilot,
                    "reason": reason,
                    # Extended v2 columns
                    "instance_token": instance_token,
                    "num_pts_raw_meta": num_pts_raw_meta,
                    "is_unobservable": bool(num_pts_clean <= 0),
                    "pca_ratio_raw": pca_ratio_raw,
                    "span_x": span_x,
                    "span_y": span_y,
                    "bev_grid_occ": bev_grid_occ,
                    "z_span_ratio": z_span_ratio,
                    "cam_channel": cam_channel,
                    "cam_occl_ratio": cam_occl_ratio,
                    "velocity_mps": vel_mps,
                    "motion_state": motion_state,
                    "risk_score": risk_score,
                    "track_max_pts": num_pts_clean,  # filled via groupby below
                    "config_sha256": config_sha256,
                }
            )

    result_df = pd.DataFrame(out_rows, columns=ALL_OUTPUT_COLUMNS)
    # D1: Track-level maximum points per instance_token across scored frames
    if not result_df.empty:
        result_df["track_max_pts"] = (
            result_df.groupby("instance_token")["num_pts"].transform("max").astype(int)
        )
    return result_df


def main() -> None:
    parser = argparse.ArgumentParser(description="J1.3 (v2) Baseline vs Pilot scoring pipeline.")
    parser.add_argument("--config", default="configs/thresholds.yaml", help="Path to YAML config.")
    parser.add_argument("--objects", default="data/objects.csv", help="Input objects CSV path.")
    parser.add_argument(
        "--output",
        default="outputs/reports/hard_case_list.csv",
        help="Output hard_case_list CSV path.",
    )
    parser.add_argument(
        "--limit-samples",
        type=int,
        default=None,
        help="Optional limit on number of samples for quick verification.",
    )
    args = parser.parse_args()

    cfg = load_config(args.config)
    cfg_sha = compute_config_sha256(args.config)
    objects_path = Path(args.objects)
    if not objects_path.exists():
        raise FileNotFoundError(f"Objects CSV not found: {objects_path.resolve()}")

    objects_df = pd.read_csv(objects_path)
    scored_df = score_dataset(
        objects_df=objects_df,
        cfg=cfg,
        limit_samples=args.limit_samples,
        config_sha256=cfg_sha,
    )

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    scored_df.to_csv(out_path, index=False)

    print(f"Saved {len(scored_df)} scored objects -> {out_path} (config_sha256={cfg_sha[:12]}...)")
    if not scored_df.empty:
        print("Baseline distribution:", scored_df["tier_baseline"].value_counts().to_dict())
        print("Pilot distribution:   ", scored_df["tier_pilot"].value_counts().to_dict())
        vis_rate = 100.0 * float(scored_df["cam_visible"].mean())
        print(f"cam_visible=True rate: {vis_rate:.2f}% ({int(scored_df['cam_visible'].sum())}/{len(scored_df)})")
        print("Motion states:        ", scored_df["motion_state"].value_counts().to_dict())


if __name__ == "__main__":
    main()
