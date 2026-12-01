"""J3.1 — Multi-sweep LiDAR aggregation (1 / 3 / 5 sweeps, ego-pose compensated).

Provides reusable core functions for:
- J3.2 (multisweep rescue rate evaluation)
- J3.3 (human timing experiment on 1-sweep vs 5-sweep)
- J4.2 (lightweight pre-extracted ROI cases for Streamlit demo)

Usage:
    # Verify on first N samples (default 5) and print 1s/3s/5s stats
    python src/multisweep.py --verify-samples 5

    # Export a lightweight 1-sweep vs 5-sweep bundle (.npz + BEV comparison PNG) for a specific object
    python src/multisweep.py --export-ann <ann_token> --out-dir app/demo_cases
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from nuscenes.nuscenes import NuScenes
from nuscenes.utils.data_classes import Box

try:
    from src.geometry_pilot import compute_pilot_features
    from src.nusc_utils import (
        load_config,
        load_gt_boxes_in_lidar,
        load_lidar_points,
        load_nuscenes,
        points_in_local_box,
    )
except ImportError:
    from geometry_pilot import compute_pilot_features
    from nusc_utils import (
        load_config,
        load_gt_boxes_in_lidar,
        load_lidar_points,
        load_nuscenes,
        points_in_local_box,
    )


def extract_sample_multisweep_features(
    nusc: NuScenes,
    sample_token: str,
    sweeps: Sequence[int] = (1, 3, 5),
    min_distance: float = 1.0,
    min_pts_for_pca: int = 3,
) -> List[Dict]:
    """Compute per-object point count, footprint density, and PCA spread for each sweep count.

    Loads each sweep point cloud once per sample (ego-pose compensated into LIDAR_TOP),
    then crops points in each box's local frame for exact consistency with J1.2 / J1.3.
    """
    boxes = load_gt_boxes_in_lidar(nusc, sample_token)
    if not boxes:
        return []

    sweep_clouds: Dict[int, np.ndarray] = {
        int(k): load_lidar_points(
            nusc=nusc,
            sample_token=sample_token,
            nsweeps=int(k),
            min_distance=min_distance,
        )
        for k in sweeps
    }

    rows: List[Dict] = []
    for box in boxes:
        w, l, h = box.wlh
        dist = float(np.hypot(box.center[0], box.center[1]))
        row: Dict = {
            "sample_token": sample_token,
            "ann_token": box.token,
            "class": box.name,
            "dist": round(dist, 3),
            "w": round(float(w), 3),
            "l": round(float(l), 3),
            "h": round(float(h), 3),
        }

        for k in sweeps:
            k_int = int(k)
            local_pts = points_in_local_box(sweep_clouds[k_int], box)
            feats = compute_pilot_features(
                local_pts, w=w, l=l, min_pts_for_pca=min_pts_for_pca
            )
            row[f"pts_{k_int}s"] = feats["num_pts_box"]
            row[f"density_{k_int}s"] = feats["density"]
            row[f"pca_{k_int}s"] = feats["pca_ratio"]

        rows.append(row)

    return rows


def crop_roi_around_box(
    points_xyz: np.ndarray,
    box: Box,
    roi_radius: float = 12.0,
) -> np.ndarray:
    """Return points within `roi_radius` meters (XY) of `box.center` in LIDAR_TOP frame."""
    if points_xyz.size == 0:
        return np.empty((0, 3), dtype=np.float32)
    dx = points_xyz[:, 0] - box.center[0]
    dy = points_xyz[:, 1] - box.center[1]
    mask = (dx * dx + dy * dy) <= (roi_radius * roi_radius)
    return points_xyz[mask].astype(np.float32)


def export_case_bundle(
    nusc: NuScenes,
    ann_token: str,
    out_dir: str | Path,
    sweeps: Tuple[int, int] = (1, 5),
    roi_radius: float = 12.0,
    min_distance: float = 1.0,
) -> Tuple[Path, Path]:
    """Export lightweight .npz (ROI clouds + box params) and side-by-side BEV PNG for QA/Demo."""
    ann = nusc.get("sample_annotation", ann_token)
    sample_token = ann["sample_token"]
    boxes = load_gt_boxes_in_lidar(nusc, sample_token)
    target_box = next((b for b in boxes if b.token == ann_token), None)
    if target_box is None:
        raise ValueError(f"Annotation {ann_token} not found in sample {sample_token}")

    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    stem = f"{sample_token[:8]}_{ann_token[:8]}"

    s_low, s_high = sweeps
    pts_low = load_lidar_points(nusc, sample_token, nsweeps=s_low, min_distance=min_distance)
    pts_high = load_lidar_points(nusc, sample_token, nsweeps=s_high, min_distance=min_distance)

    roi_low = crop_roi_around_box(pts_low, target_box, roi_radius=roi_radius)
    roi_high = crop_roi_around_box(pts_high, target_box, roi_radius=roi_radius)
    local_low = points_in_local_box(pts_low, target_box)
    local_high = points_in_local_box(pts_high, target_box)

    npz_path = out_path / f"{stem}.npz"
    np.savez_compressed(
        npz_path,
        roi_1s=roi_low,
        roi_5s=roi_high,
        local_1s=local_low,
        local_5s=local_high,
        box_center=np.asarray(target_box.center, dtype=np.float32),
        box_wlh=np.asarray(target_box.wlh, dtype=np.float32),
        box_quat=np.asarray(target_box.orientation.elements, dtype=np.float32),
        box_corners=target_box.corners().astype(np.float32),
    )

    # Side-by-side BEV plot in local box frame to visually verify ego-pose alignment
    w, l, _h = target_box.wlh
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.2), dpi=150)
    for ax, loc_pts, label in (
        (axes[0], local_low, f"{s_low}-sweep ({len(local_low)} pts)"),
        (axes[1], local_high, f"{s_high}-sweep ({len(local_high)} pts)"),
    ):
        # Draw GT box outline in local frame: X in [-l/2, l/2], Y in [-w/2, w/2]
        rect_x = [-l / 2, l / 2, l / 2, -l / 2, -l / 2]
        rect_y = [-w / 2, -w / 2, w / 2, w / 2, -w / 2]
        ax.plot(rect_x, rect_y, color="#dc2626", linewidth=1.8, label="GT Box")
        ax.annotate("", xy=(l * 0.55, 0), xytext=(0, 0),
                    arrowprops=dict(arrowstyle="->", color="#ca8a04", lw=2))
        if len(loc_pts) > 0:
            ax.scatter(loc_pts[:, 0], loc_pts[:, 1], s=14, color="#2563eb", alpha=0.85)
        pad = max(l, w) * 0.75 + 0.5
        ax.set_xlim(-pad, pad)
        ax.set_ylim(-pad, pad)
        ax.set_aspect("equal", adjustable="box")
        ax.grid(True, linestyle="--", alpha=0.35)
        ax.set_title(label, fontsize=10.5, fontweight="bold")
        ax.set_xlabel("Local X — length (m)")
        ax.set_ylabel("Local Y — width (m)")

    fig.suptitle(f"BEV Local Box: {target_box.name} ({stem})", fontsize=11, fontweight="bold")
    fig.tight_layout()
    png_path = out_path / f"{stem}_bev.png"
    fig.savefig(png_path, bbox_inches="tight")
    plt.close(fig)

    return npz_path, png_path


def verify_multisweep(
    config_path: str = "configs/thresholds.yaml",
    n_samples: int = 5,
) -> pd.DataFrame:
    """Run ego-pose multisweep verification on `n_samples` real keyframes."""
    cfg = load_config(config_path)
    nusc = load_nuscenes(cfg["dataset"]["dataroot"], cfg["dataset"]["version"])
    sweeps = tuple(cfg["multisweep"]["sweeps"])
    min_dist = float(cfg["multisweep"]["min_distance_m"])
    min_pts_pca = int(cfg["pilot"]["min_pts_for_pca"])

    all_rows: List[Dict] = []
    # Include sample 0 (edge case: start of scene with 0 prior sweeps) + later samples (full 5 sweeps)
    sample_indices = sorted(set([0] + list(np.linspace(5, min(40, len(nusc.sample) - 1), max(1, n_samples - 1), dtype=int))))
    for idx in sample_indices:
        stoken = nusc.sample[idx]["token"]
        all_rows.extend(
            extract_sample_multisweep_features(
                nusc=nusc,
                sample_token=stoken,
                sweeps=sweeps,
                min_distance=min_dist,
                min_pts_for_pca=min_pts_pca,
            )
        )

    df = pd.DataFrame(all_rows)
    if df.empty:
        return df

    print(f"=== J3.1 Multi-sweep Verification ({len(sample_indices)} samples, {len(df)} objects) ===")
    for k in sweeps:
        col = f"pts_{k}s"
        zero_pct = (df[col] == 0).mean() * 100
        med = df[col].median()
        mean_v = df[col].mean()
        print(f"  {k}-sweep | zero-pts: {zero_pct:5.1f}% | median pts: {med:5.1f} | mean pts: {mean_v:6.1f}")

    # Show 5 rescued-looking sparse vehicles (1..10 pts in 1-sweep that gained points in 5-sweep)
    sparse = df[(df["class"].str.startswith("vehicle.")) & (df["pts_1s"].between(1, 10)) & (df["pts_5s"] > df["pts_1s"])]
    if not sparse.empty:
        print("\nTop 5 sparse vehicles boosted by 5-sweep:")
        cols = ["ann_token", "class", "dist", "pts_1s", "pts_3s", "pts_5s", "pca_1s", "pca_5s"]
        show = sparse.sort_values("pts_5s", ascending=False).head(5)[cols].copy()
        show["ann_token"] = show["ann_token"].str[:8]
        print(show.to_string(index=False))

    return df


def main() -> None:
    parser = argparse.ArgumentParser(description="J3.1 Multi-sweep LiDAR aggregation & export.")
    parser.add_argument("--config", default="configs/thresholds.yaml", help="Path to YAML config.")
    parser.add_argument("--verify-samples", type=int, default=5, help="Number of samples for quick verification.")
    parser.add_argument("--export-ann", default=None, help="Export lightweight .npz + BEV PNG for one ann_token.")
    parser.add_argument("--out-dir", default="outputs/figures/multisweep_cases", help="Output folder for --export-ann.")
    args = parser.parse_args()

    cfg = load_config(args.config)
    if args.export_ann:
        nusc = load_nuscenes(cfg["dataset"]["dataroot"], cfg["dataset"]["version"])
        npz_p, png_p = export_case_bundle(
            nusc=nusc,
            ann_token=args.export_ann,
            out_dir=args.out_dir,
            roi_radius=float(cfg["demo"]["roi_radius_m"]),
            min_distance=float(cfg["multisweep"]["min_distance_m"]),
        )
        print(f"Exported bundle:\n  NPZ: {npz_p}\n  BEV: {png_p}")
    else:
        verify_multisweep(config_path=args.config, n_samples=args.verify_samples)


if __name__ == "__main__":
    main()
