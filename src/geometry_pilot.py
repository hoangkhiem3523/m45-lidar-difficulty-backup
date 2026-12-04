"""J1.2 (v2) — Local 3D geometric features for Pilot difficulty scoring.

Computes aspect-ratio-fair, outlier-resistant geometric features in the box's local frame
(X along length `l`, Y along width `w`, Z along height `h`):
1. `density`      : num_pts / (w * l)  (points per m^2 of footprint)
2. `pca_ratio`    : lambda2 / lambda1 on normalized local BEV coords `(x_local/l, y_local/w)` (B2)
3. `span_x/y`     : robust normalized extent along length & width using P95-P05 when n>=10 (B2+E4)
4. `bev_grid_occ` : occupied cell ratio on a 4x2 local BEV grid to block clumped false-easy (E5)
5. `z_span_ratio` : robust vertical extent / h (B5-lite)

Run directly to verify on 10 real objects from nuScenes v1.0-mini:
    python src/geometry_pilot.py
"""

from __future__ import annotations

from typing import Any, Dict, Mapping, Optional, Tuple

import numpy as np
import pandas as pd

try:
    from src.nusc_utils import (
        extract_clean_local_points,
        load_config,
        load_gt_boxes_in_lidar,
        load_lidar_points,
        load_nuscenes,
        project_box_to_camera,
        project_lidar_to_cameras,
    )
except ImportError:
    from nusc_utils import (
        extract_clean_local_points,
        load_config,
        load_gt_boxes_in_lidar,
        load_lidar_points,
        load_nuscenes,
        project_box_to_camera,
        project_lidar_to_cameras,
    )


def compute_pca_spread_ratio(local_pts_xy: np.ndarray, min_pts: int = 3) -> float:
    """Return lambda2 / lambda1 in [0, 1] for 2D BEV points. Returns 0.0 if < min_pts."""
    if local_pts_xy.shape[0] < min_pts:
        return 0.0
    centered = local_pts_xy.astype(np.float64) - local_pts_xy.astype(np.float64).mean(axis=0, keepdims=True)
    cov = np.cov(centered, rowvar=False)
    eigvals = np.linalg.eigvalsh(cov)  # ascending: [lambda2, lambda1]
    l2, l1 = float(max(eigvals[0], 0.0)), float(max(eigvals[1], 0.0))
    if l1 <= 1e-9:
        return 0.0
    return round(l2 / l1, 4)


def compute_normalized_pca_ratio(
    local_pts_xy: np.ndarray,
    w: float,
    l: float,
    min_pts: int = 3,
) -> float:
    """Compute aspect-ratio-fair PCA ratio on `(x_local / l, y_local / w)` (B2).

    Prevents long vehicles (bus/truck with l=12m, w=3m) from being unfairly penalized
    even when both L-shape edges are cleanly observed.
    """
    if local_pts_xy.shape[0] < min_pts:
        return 0.0
    l_safe = max(float(l), 1e-6)
    w_safe = max(float(w), 1e-6)
    norm_xy = np.column_stack(
        [
            local_pts_xy[:, 0].astype(np.float64) / l_safe,
            local_pts_xy[:, 1].astype(np.float64) / w_safe,
        ]
    )
    return compute_pca_spread_ratio(norm_xy, min_pts=min_pts)


def compute_robust_spans(
    local_pts: np.ndarray,
    w: float,
    l: float,
    h: float,
    quantile_min_pts: int = 10,
    q_low: float = 0.05,
    q_high: float = 0.95,
) -> Tuple[float, float, float]:
    """Compute robust normalized spans `(span_x, span_y, z_span_ratio)` in [0, 1] (B2+E4+B5-lite).

    Uses `(P95 - P05)` when `n >= quantile_min_pts` to prevent a single noise outlier
    from inflating span, and falls back to `(max - min)` for smaller point sets.
    """
    n = local_pts.shape[0]
    if n < 2:
        return 0.0, 0.0, 0.0

    pts64 = local_pts.astype(np.float64)
    if n >= int(quantile_min_pts):
        hi = np.quantile(pts64, float(q_high), axis=0)
        lo = np.quantile(pts64, float(q_low), axis=0)
        ext = hi - lo
    else:
        ext = np.max(pts64, axis=0) - np.min(pts64, axis=0)

    l_safe = max(float(l), 1e-6)
    w_safe = max(float(w), 1e-6)
    h_safe = max(float(h), 1e-6)

    span_x = float(np.clip(ext[0] / l_safe, 0.0, 1.0))
    span_y = float(np.clip(ext[1] / w_safe, 0.0, 1.0))
    z_span_ratio = float(np.clip(ext[2] / h_safe, 0.0, 1.0))
    return round(span_x, 4), round(span_y, 4), round(z_span_ratio, 4)


def compute_bev_grid_occupancy(
    local_pts_xy: np.ndarray,
    w: float,
    l: float,
    nx: int = 4,
    ny: int = 2,
) -> float:
    """Compute occupied cell fraction on an `nx x ny` local BEV grid over `[-l/2, l/2] x [-w/2, w/2]` (E5).

    Detects clumped-point false-easy cases where points concentrate in one corner or roof patch.
    """
    n = local_pts_xy.shape[0]
    if n == 0 or nx <= 0 or ny <= 0:
        return 0.0

    l_safe = max(float(l), 1e-6)
    w_safe = max(float(w), 1e-6)

    ix = np.floor(((local_pts_xy[:, 0].astype(np.float64) + 0.5 * l_safe) / l_safe) * nx).astype(np.int32)
    iy = np.floor(((local_pts_xy[:, 1].astype(np.float64) + 0.5 * w_safe) / w_safe) * ny).astype(np.int32)
    ix = np.clip(ix, 0, nx - 1)
    iy = np.clip(iy, 0, ny - 1)

    cell_ids = ix * ny + iy
    n_occ = int(np.unique(cell_ids).size)
    return round(n_occ / float(nx * ny), 4)


def compute_pilot_features(
    local_pts: np.ndarray,
    w: float,
    l: float,
    h: float = 1.5,
    min_pts_for_pca: int = 3,
    pilot_cfg: Optional[Mapping[str, Any]] = None,
) -> Dict[str, float]:
    """Compute unified Pilot geometric features for a single object's local point cloud."""
    cfg = pilot_cfg or {}
    q_min_pts = int(cfg.get("span_quantile_min_pts", 10))
    q_low = float(cfg.get("span_q_low", 0.05))
    q_high = float(cfg.get("span_q_high", 0.95))
    nx = int(cfg.get("bev_grid_nx", 4))
    ny = int(cfg.get("bev_grid_ny", 2))

    n_pts = int(local_pts.shape[0])
    footprint = max(float(w) * float(l), 1e-6)
    density = round(n_pts / footprint, 4)

    xy = local_pts[:, :2] if n_pts > 0 else np.empty((0, 2), dtype=np.float32)
    pca_ratio_raw = compute_pca_spread_ratio(xy, min_pts=min_pts_for_pca)
    pca_ratio_norm = compute_normalized_pca_ratio(xy, w=w, l=l, min_pts=min_pts_for_pca)
    span_x, span_y, z_span_ratio = compute_robust_spans(
        local_pts=local_pts,
        w=w,
        l=l,
        h=h,
        quantile_min_pts=q_min_pts,
        q_low=q_low,
        q_high=q_high,
    )
    bev_grid_occ = compute_bev_grid_occupancy(xy, w=w, l=l, nx=nx, ny=ny)

    return {
        "num_pts_box": n_pts,
        "density": density,
        "pca_ratio": pca_ratio_norm,
        "pca_ratio_raw": pca_ratio_raw,
        "span_x": span_x,
        "span_y": span_y,
        "bev_grid_occ": bev_grid_occ,
        "z_span_ratio": z_span_ratio,
    }


def run_prototype_demo(config_path: str = "configs/thresholds.yaml", n_objects: int = 10) -> pd.DataFrame:
    """Verify Pilot v2 geometry + B1/E6 camera projection on diverse real vehicles from v1.0-mini."""
    cfg = load_config(config_path)
    nusc = load_nuscenes(cfg["dataset"]["dataroot"], cfg["dataset"]["version"])
    pilot_cfg = cfg["pilot"]
    gf_cfg = cfg.get("ground_filter", {})
    cam_cfg = cfg.get("camera", {})
    min_pts_pca = int(pilot_cfg["min_pts_for_pca"])
    z_cut_max = float(gf_cfg.get("z_cut_max_m", 0.15))
    z_cut_ratio = float(gf_cfg.get("z_cut_height_ratio", 0.15))
    img_size = (int(cam_cfg.get("img_width", 1600)), int(cam_cfg.get("img_height", 900)))

    rows = []
    for sample in nusc.sample[:3]:
        sample_token = sample["token"]
        pts = load_lidar_points(nusc, sample_token, nsweeps=1)
        cam_cache = project_lidar_to_cameras(nusc, sample_token, pts, img_size=img_size)
        boxes = load_gt_boxes_in_lidar(nusc, sample_token)

        for box in boxes:
            if not box.name.startswith("vehicle."):
                continue
            local_pts = extract_clean_local_points(
                pts, box, z_cut_max_m=z_cut_max, z_cut_height_ratio=z_cut_ratio
            )
            w, l, h = box.wlh
            feats = compute_pilot_features(
                local_pts, w=w, l=l, h=h, min_pts_for_pca=min_pts_pca, pilot_cfg=pilot_cfg
            )
            cam_vis, cam_name, bbox_2d = project_box_to_camera(
                nusc,
                sample_token,
                box.token,
                img_size=img_size,
                camera_cfg=cam_cfg,
                cam_lidar_cache=cam_cache,
            )
            dist = float(np.hypot(box.center[0], box.center[1]))

            rows.append(
                {
                    "sample": sample_token[:8],
                    "ann": box.token[:8],
                    "class": box.name.split(".")[-1],
                    "dist_m": round(dist, 1),
                    "pts": feats["num_pts_box"],
                    "density": feats["density"],
                    "pca_norm": feats["pca_ratio"],
                    "span_x": feats["span_x"],
                    "span_y": feats["span_y"],
                    "grid_occ": feats["bev_grid_occ"],
                    "z_span": feats["z_span_ratio"],
                    "cam_vis": cam_vis,
                    "cam": cam_name or "-",
                    "bbox_2d": f"{int(bbox_2d[2]-bbox_2d[0])}x{int(bbox_2d[3]-bbox_2d[1])}" if bbox_2d else "-",
                }
            )

    df = pd.DataFrame(rows)
    if df.empty:
        return df

    df = df.sort_values("pts").reset_index(drop=True)
    idx = np.linspace(0, len(df) - 1, min(n_objects, len(df)), dtype=int)
    return df.iloc[idx].reset_index(drop=True)


if __name__ == "__main__":
    result = run_prototype_demo()
    print("=== J1.2 v2 Prototype Verification (10 real vehicles from nuScenes v1.0-mini) ===")
    print(result.to_string(index=False))
