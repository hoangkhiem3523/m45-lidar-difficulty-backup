"""J1.3 — Baseline vs Pilot difficulty scoring pipeline (M45).

Data Contract output (`outputs/reports/hard_case_list.csv`):
    sample_token, ann_token, class, dist, num_pts, w, l, h, visibility,
    density, pca_ratio, cam_visible, tier_baseline, tier_pilot, reason

All thresholds are read from `configs/thresholds.yaml` (no hardcoded values).
Core functions `classify_baseline` and `classify_pilot` are designed to be
imported directly by J3.2 (`multisweep_rescue`) so metrics stay 100% consistent.

Usage:
    python src/scoring.py
    python src/scoring.py --limit-samples 5 --output outputs/reports/_smoke.csv
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Tuple

import pandas as pd
from tqdm import tqdm

try:
    from src.geometry_pilot import compute_pilot_features
    from src.nusc_utils import (
        load_config,
        load_gt_boxes_in_lidar,
        load_lidar_points,
        load_nuscenes,
        points_in_local_box,
        project_box_to_camera,
    )
except ImportError:
    from geometry_pilot import compute_pilot_features
    from nusc_utils import (
        load_config,
        load_gt_boxes_in_lidar,
        load_lidar_points,
        load_nuscenes,
        points_in_local_box,
        project_box_to_camera,
    )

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


def classify_baseline(num_pts: int, baseline_cfg: Mapping[str, Any]) -> str:
    """Classify difficulty using point count only (Baseline)."""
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
) -> Tuple[str, str]:
    """Classify difficulty using footprint density, 2D BEV PCA spread, and 2D camera check.

    Returns:
        (tier, reason) where tier is one of {"Red", "Yellow", "Green"}.
    """
    min_pts_pca = int(pilot_cfg["min_pts_for_pca"])
    red_max_density = float(pilot_cfg["red_max_density"])
    yellow_max_density = float(pilot_cfg["yellow_max_density"])
    min_pca_ratio = float(pilot_cfg["min_pca_spread_ratio"])
    require_cam = bool(pilot_cfg["require_camera_visible"])

    # Mandatory guardrail: 0..2 points cannot run stable PCA -> force Red
    if num_pts < min_pts_pca:
        reasons = [f"lt_min_pts_for_pca({num_pts}<{min_pts_pca})"]
        if require_cam and not cam_visible:
            reasons.append("cam_not_visible")
        return TIER_RED, ";".join(reasons)

    low_pca = pca_ratio < min_pca_ratio
    cam_missing = require_cam and (not cam_visible)

    # Red conditions
    red_reasons: List[str] = []
    if density <= red_max_density:
        red_reasons.append(f"low_density({density:.3f}<={red_max_density})")
    if low_pca and cam_missing:
        red_reasons.append(f"i_shape_pca({pca_ratio:.3f}<{min_pca_ratio})")
        red_reasons.append("cam_not_visible")

    if red_reasons:
        return TIER_RED, ";".join(red_reasons)

    # Yellow conditions
    yellow_reasons: List[str] = []
    if density <= yellow_max_density:
        yellow_reasons.append(f"medium_density({density:.3f}<={yellow_max_density})")
    if low_pca:
        yellow_reasons.append(f"i_shape_pca({pca_ratio:.3f}<{min_pca_ratio})")
    if cam_missing:
        yellow_reasons.append("cam_not_visible")

    if yellow_reasons:
        return TIER_YELLOW, ";".join(yellow_reasons)

    return TIER_GREEN, "ok_dense_l_shape"


def score_dataset(
    objects_df: pd.DataFrame,
    cfg: Mapping[str, Any],
    limit_samples: Optional[int] = None,
) -> pd.DataFrame:
    """Compute Baseline and Pilot difficulty tiers for all objects in `objects_df`."""
    if objects_df.empty:
        return pd.DataFrame(columns=DATA_CONTRACT_COLUMNS)

    dataset_cfg = cfg["dataset"]
    baseline_cfg = cfg["baseline"]
    pilot_cfg = cfg["pilot"]
    min_pts_pca = int(pilot_cfg["min_pts_for_pca"])
    min_distance = float(cfg.get("multisweep", {}).get("min_distance_m", 1.0))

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
    for sample_token in tqdm(sample_tokens, desc="Scoring samples"):
        pts = load_lidar_points(
            nusc=nusc,
            sample_token=sample_token,
            nsweeps=1,
            min_distance=min_distance,
        )
        boxes = load_gt_boxes_in_lidar(nusc, sample_token)
        boxes_by_token = {b.token: b for b in boxes}

        sample_rows = grouped.get_group(sample_token)
        for rec in sample_rows.to_dict(orient="records"):
            ann_token = str(rec["ann_token"])
            num_pts_meta = int(rec["num_pts"])
            w = float(rec["w"])
            l = float(rec["l"])
            tier_base = classify_baseline(num_pts_meta, baseline_cfg)

            box = boxes_by_token.get(ann_token)
            if box is None:
                density = 0.0
                pca_ratio = 0.0
                cam_visible = False
                tier_pilot = TIER_RED
                reason = "missing_gt_box"
            else:
                local_pts = points_in_local_box(pts, box)
                feats = compute_pilot_features(
                    local_pts=local_pts,
                    w=w,
                    l=l,
                    min_pts_for_pca=min_pts_pca,
                )
                density = float(feats["density"])
                pca_ratio = float(feats["pca_ratio"])
                cam_visible, _cam_name, _bbox_2d = project_box_to_camera(
                    nusc=nusc,
                    sample_token=sample_token,
                    ann_token=ann_token,
                )
                tier_pilot, reason = classify_pilot(
                    num_pts=int(feats["num_pts_box"]),
                    density=density,
                    pca_ratio=pca_ratio,
                    cam_visible=cam_visible,
                    pilot_cfg=pilot_cfg,
                )

            out_rows.append(
                {
                    "sample_token": sample_token,
                    "ann_token": ann_token,
                    "class": str(rec["class"]),
                    "dist": float(rec["dist"]),
                    "num_pts": num_pts_meta,
                    "w": w,
                    "l": l,
                    "h": float(rec["h"]),
                    "visibility": int(rec["visibility"]),
                    "density": density,
                    "pca_ratio": pca_ratio,
                    "cam_visible": bool(cam_visible),
                    "tier_baseline": tier_base,
                    "tier_pilot": tier_pilot,
                    "reason": reason,
                }
            )

    result_df = pd.DataFrame(out_rows, columns=DATA_CONTRACT_COLUMNS)
    return result_df


def main() -> None:
    parser = argparse.ArgumentParser(description="J1.3 Baseline vs Pilot scoring pipeline.")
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
    objects_path = Path(args.objects)
    if not objects_path.exists():
        raise FileNotFoundError(f"Objects CSV not found: {objects_path.resolve()}")

    objects_df = pd.read_csv(objects_path)
    scored_df = score_dataset(objects_df=objects_df, cfg=cfg, limit_samples=args.limit_samples)

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    scored_df.to_csv(out_path, index=False)

    print(f"Saved {len(scored_df)} scored objects -> {out_path}")
    if not scored_df.empty:
        print("Baseline distribution:", scored_df["tier_baseline"].value_counts().to_dict())
        print("Pilot distribution:   ", scored_df["tier_pilot"].value_counts().to_dict())


if __name__ == "__main__":
    main()
