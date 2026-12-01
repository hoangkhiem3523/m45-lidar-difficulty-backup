"""J1.2 — Prototype PCA L-shape spread & 3D->2D camera visibility for Pilot scoring.

Computes 3 geometric features for a single object in its local box frame:
1. `density`   : num_pts / (w * l)  (points per m^2 of footprint)
2. `pca_ratio` : lambda2 / lambda1  of 2D BEV (X, Y) covariance eigenvalues
                 -> small ratio (< 0.15) means points collapse onto 1 edge (I-shape, hard yaw)
                 -> larger ratio means points cover 2 orthogonal edges (L-shape, easy yaw)
3. `cam_visible`: whether the 3D box projects into any of the 6 cameras via nuscenes-devkit.

Run directly to verify on 10 real objects from nuScenes v1.0-mini:
    python src/geometry_pilot.py
"""

from __future__ import annotations

from typing import Dict, Tuple

import numpy as np
import pandas as pd

try:
    from src.nusc_utils import (
        load_config,
        load_gt_boxes_in_lidar,
        load_lidar_points,
        load_nuscenes,
        points_in_local_box,
        project_box_to_camera,
    )
except ImportError:
    from nusc_utils import (
        load_config,
        load_gt_boxes_in_lidar,
        load_lidar_points,
        load_nuscenes,
        points_in_local_box,
        project_box_to_camera,
    )


def compute_pca_spread_ratio(local_pts_xy: np.ndarray, min_pts: int = 3) -> float:
    """Return lambda2 / lambda1 in [0, 1] for 2D BEV points. Returns 0.0 if < min_pts."""
    if local_pts_xy.shape[0] < min_pts:
        return 0.0
    centered = local_pts_xy - local_pts_xy.mean(axis=0, keepdims=True)
    cov = np.cov(centered, rowvar=False)
    eigvals = np.linalg.eigvalsh(cov)  # ascending: [lambda2, lambda1]
    l2, l1 = float(max(eigvals[0], 0.0)), float(max(eigvals[1], 0.0))
    if l1 <= 1e-9:
        return 0.0
    return round(l2 / l1, 4)


def compute_pilot_features(
    local_pts: np.ndarray,
    w: float,
    l: float,
    min_pts_for_pca: int = 3,
) -> Dict[str, float]:
    """Compute point count, footprint density, and 2D BEV PCA spread ratio."""
    n_pts = int(local_pts.shape[0])
    footprint = max(float(w) * float(l), 1e-6)
    density = round(n_pts / footprint, 4)
    pca_ratio = compute_pca_spread_ratio(local_pts[:, :2], min_pts=min_pts_for_pca)
    return {
        "num_pts_box": n_pts,
        "density": density,
        "pca_ratio": pca_ratio,
    }


def run_prototype_demo(config_path: str = "configs/thresholds.yaml", n_objects: int = 10) -> pd.DataFrame:
    """Verify Pilot geometry + 3D->2D projection on diverse real objects from v1.0-mini."""
    cfg = load_config(config_path)
    nusc = load_nuscenes(cfg["dataset"]["dataroot"], cfg["dataset"]["version"])
    min_pts_pca = int(cfg["pilot"]["min_pts_for_pca"])

    # Pick diverse cars from the first 3 samples (near/dense, medium, far/sparse)
    rows = []
    for sample in nusc.sample[:3]:
        sample_token = sample["token"]
        pts = load_lidar_points(nusc, sample_token, nsweeps=1)
        boxes = load_gt_boxes_in_lidar(nusc, sample_token)

        for box in boxes:
            if not box.name.startswith("vehicle."):
                continue
            local_pts = points_in_local_box(pts, box)
            w, l, _h = box.wlh
            feats = compute_pilot_features(local_pts, w=w, l=l, min_pts_for_pca=min_pts_pca)
            cam_vis, cam_name, bbox_2d = project_box_to_camera(nusc, sample_token, box.token)
            dist = float(np.hypot(box.center[0], box.center[1]))

            rows.append(
                {
                    "sample": sample_token[:8],
                    "ann": box.token[:8],
                    "class": box.name.split(".")[-1],
                    "dist_m": round(dist, 1),
                    "pts": feats["num_pts_box"],
                    "density": feats["density"],
                    "pca_ratio": feats["pca_ratio"],
                    "cam_vis": cam_vis,
                    "cam": cam_name or "-",
                    "bbox_2d": f"{int(bbox_2d[2]-bbox_2d[0])}x{int(bbox_2d[3]-bbox_2d[1])}" if bbox_2d else "-",
                }
            )

    df = pd.DataFrame(rows)
    if df.empty:
        return df

    # Sample evenly across point-count quantiles so we inspect sparse, medium, and dense cases
    df = df.sort_values("pts").reset_index(drop=True)
    idx = np.linspace(0, len(df) - 1, min(n_objects, len(df)), dtype=int)
    return df.iloc[idx].reset_index(drop=True)


if __name__ == "__main__":
    result = run_prototype_demo()
    print("=== J1.2 Prototype Verification (10 real vehicles from nuScenes v1.0-mini) ===")
    print(result.to_string(index=False))
