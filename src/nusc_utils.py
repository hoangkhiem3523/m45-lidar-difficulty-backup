"""Shared nuScenes & 3D geometry helpers for M45 (v2 — Master Audit P0).

Convention (see DECISIONS.md):
- All LiDAR point clouds and GT boxes are expressed in the keyframe's LIDAR_TOP frame.
- Local box coordinates have origin at box center, X along length (l), Y along width (w), Z along height (h).
- 3D -> 2D projection uses nuscenes-devkit (`get_sample_data`, `view_points`) as the single reference.
- Ground filtering uses adaptive bottom cut `z_cut = min(z_cut_max_m, z_cut_height_ratio * h)` (B4+E4).
- Camera visibility enforces min 2D bbox pixels (B1) + LiDAR depth consistency occlusion check (E6).
- Velocity handles NaN explicitly as `Unknown_Velocity` (E11).
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Tuple

import numpy as np
import yaml
from nuscenes.nuscenes import NuScenes
from nuscenes.utils.data_classes import Box, LidarPointCloud
from nuscenes.utils.geometry_utils import BoxVisibility, view_points
from pyquaternion import Quaternion

CAM_CHANNELS: Tuple[str, ...] = (
    "CAM_FRONT",
    "CAM_FRONT_LEFT",
    "CAM_FRONT_RIGHT",
    "CAM_BACK",
    "CAM_BACK_LEFT",
    "CAM_BACK_RIGHT",
)

CamLidarCache = Dict[str, Tuple[np.ndarray, np.ndarray, np.ndarray]]


def load_config(config_path: str | Path = "configs/thresholds.yaml") -> Dict[str, Any]:
    """Load centralized YAML configuration."""
    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path.resolve()}")
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def compute_config_sha256(config_path: str | Path = "configs/thresholds.yaml") -> str:
    """Return the SHA-256 hex digest of the YAML configuration file (D4)."""
    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path.resolve()}")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_nuscenes(dataroot: str | Path, version: str = "v1.0-mini") -> NuScenes:
    """Load NuScenes dataset with a clear error message if dataroot is missing."""
    root = Path(dataroot)
    if not root.exists():
        raise FileNotFoundError(
            f"nuScenes dataroot not found: {root.resolve()}\n"
            "Hay giai nen nuScenes v1.0-mini vao thu muc nay truoc khi chay."
        )
    return NuScenes(version=version, dataroot=str(root), verbose=False)


def load_lidar_points(
    nusc: NuScenes,
    sample_token: str,
    nsweeps: int = 1,
    min_distance: float = 1.0,
) -> np.ndarray:
    """Load 1..N ego-pose-compensated LiDAR sweeps in the keyframe's LIDAR_TOP frame.

    Returns:
        np.ndarray of shape (N, 3) float32 containing XYZ coordinates.
    """
    sample = nusc.get("sample", sample_token)
    pc, _times = LidarPointCloud.from_file_multisweep(
        nusc=nusc,
        sample_rec=sample,
        chan="LIDAR_TOP",
        ref_chan="LIDAR_TOP",
        nsweeps=nsweeps,
        min_distance=min_distance,
    )
    if pc.points.shape[1] == 0:
        return np.empty((0, 3), dtype=np.float32)
    return pc.points[:3, :].T.astype(np.float32)


def load_gt_boxes_in_lidar(nusc: NuScenes, sample_token: str) -> List[Box]:
    """Return all ground-truth boxes transformed into the keyframe's LIDAR_TOP frame."""
    sample = nusc.get("sample", sample_token)
    lidar_token = sample["data"]["LIDAR_TOP"]
    _data_path, boxes, _cam_intrinsic = nusc.get_sample_data(
        lidar_token, box_vis_level=BoxVisibility.NONE
    )
    return boxes


def points_in_local_box(
    points_xyz: np.ndarray,
    box: Box,
    margin: float = 0.0,
) -> np.ndarray:
    """Transform points into the box's local frame and filter those inside the cuboid.

    In nuScenes Box convention, `box.wlh` is (width_y, length_x, height_z).

    Args:
        points_xyz: (N, 3) points in the same coordinate frame as `box`.
        box: nuScenes Box instance.
        margin: Optional symmetric padding (meters) added to each half-extent.

    Returns:
        (M, 3) float32 array of points inside the box in local coordinates.
    """
    if points_xyz.size == 0:
        return np.empty((0, 3), dtype=np.float32)

    shifted = points_xyz - np.asarray(box.center, dtype=np.float64)
    rot_inv = box.orientation.inverse.rotation_matrix
    local_pts = shifted @ rot_inv.T

    w, l, h = box.wlh
    half_x = l * 0.5 + margin
    half_y = w * 0.5 + margin
    half_z = h * 0.5 + margin

    mask = (
        (np.abs(local_pts[:, 0]) <= half_x)
        & (np.abs(local_pts[:, 1]) <= half_y)
        & (np.abs(local_pts[:, 2]) <= half_z)
    )
    return local_pts[mask].astype(np.float32)


def extract_clean_local_points(
    points_xyz: np.ndarray,
    box: Box,
    z_cut_max_m: float = 0.15,
    z_cut_height_ratio: float = 0.15,
    margin: float = 0.0,
) -> np.ndarray:
    """Unified point extractor (A7 + B4 + E4): crop to local box & apply adaptive bottom ground cut.

    Computes `z_cut = min(z_cut_max_m, z_cut_height_ratio * h)` and removes points
    below `-h/2 + z_cut` so low objects (e.g. traffic_cone) are not overly truncated
    while ground/curb leakage under vehicles is stripped consistently for both
    Baseline and Pilot.
    """
    local_pts = points_in_local_box(points_xyz, box, margin=margin)
    if local_pts.shape[0] == 0:
        return local_pts

    h = float(box.wlh[2])
    if z_cut_max_m <= 0.0 or z_cut_height_ratio <= 0.0 or h <= 0.0:
        return local_pts

    z_cut = min(float(z_cut_max_m), float(z_cut_height_ratio) * h)
    z_min_keep = -0.5 * h + z_cut
    mask = local_pts[:, 2] >= z_min_keep
    return local_pts[mask].astype(np.float32)


def project_lidar_to_cameras(
    nusc: NuScenes,
    sample_token: str,
    points_lidar: np.ndarray,
    img_size: Tuple[int, int] = (1600, 900),
) -> CamLidarCache:
    """Project keyframe LIDAR_TOP points into all 6 cameras once per sample (for E6 depth occlusion).

    Returns:
        Dict mapping `cam_channel -> (u, v, depth)` float32 arrays for points in front
        of the camera and inside `[0, img_w] x [0, img_h]`.
    """
    cache: CamLidarCache = {}
    if points_lidar.size == 0:
        empty = np.empty((0,), dtype=np.float32)
        return {cam: (empty, empty, empty) for cam in CAM_CHANNELS}

    sample = nusc.get("sample", sample_token)
    lidar_sd = nusc.get("sample_data", sample["data"]["LIDAR_TOP"])
    cs_lidar = nusc.get("calibrated_sensor", lidar_sd["calibrated_sensor_token"])
    pose_lidar = nusc.get("ego_pose", lidar_sd["ego_pose_token"])

    # LIDAR_TOP -> ego_lidar -> global (3, N)
    pts = points_lidar.astype(np.float64).T
    pts = Quaternion(cs_lidar["rotation"]).rotation_matrix @ pts
    pts += np.asarray(cs_lidar["translation"], dtype=np.float64)[:, None]
    pts = Quaternion(pose_lidar["rotation"]).rotation_matrix @ pts
    pts += np.asarray(pose_lidar["translation"], dtype=np.float64)[:, None]

    img_w, img_h = img_size
    for cam in CAM_CHANNELS:
        cam_sd = nusc.get("sample_data", sample["data"][cam])
        pose_cam = nusc.get("ego_pose", cam_sd["ego_pose_token"])
        cs_cam = nusc.get("calibrated_sensor", cam_sd["calibrated_sensor_token"])

        # global -> ego_cam -> cam
        pts_cam = pts - np.asarray(pose_cam["translation"], dtype=np.float64)[:, None]
        pts_cam = Quaternion(pose_cam["rotation"]).inverse.rotation_matrix @ pts_cam
        pts_cam -= np.asarray(cs_cam["translation"], dtype=np.float64)[:, None]
        pts_cam = Quaternion(cs_cam["rotation"]).inverse.rotation_matrix @ pts_cam

        depths = pts_cam[2, :]
        in_front = depths > 0.1
        if not np.any(in_front):
            empty = np.empty((0,), dtype=np.float32)
            cache[cam] = (empty, empty, empty)
            continue

        pts_front = pts_cam[:, in_front]
        depths_front = depths[in_front]
        cam_intrinsic = np.asarray(cs_cam["camera_intrinsic"], dtype=np.float64)
        uv = view_points(pts_front, cam_intrinsic, normalize=True)[:2, :]

        in_img = (
            (uv[0, :] >= 0.0)
            & (uv[0, :] <= float(img_w))
            & (uv[1, :] >= 0.0)
            & (uv[1, :] <= float(img_h))
        )
        cache[cam] = (
            uv[0, in_img].astype(np.float32),
            uv[1, in_img].astype(np.float32),
            depths_front[in_img].astype(np.float32),
        )

    return cache


def project_box_to_camera_detail(
    nusc: NuScenes,
    sample_token: str,
    ann_token: str,
    img_size: Tuple[int, int] = (1600, 900),
    camera_cfg: Optional[Mapping[str, Any]] = None,
    cam_lidar_cache: Optional[CamLidarCache] = None,
) -> Dict[str, Any]:
    """Check 3D->2D camera visibility across all 6 cameras with B1 (min px) & E6 (LiDAR depth occlusion).

    Selects the clearest visible camera (largest non-occluded 2D bbox area).
    Also returns fallback camera info when all views fail B1/E6 (useful for visualization).
    """
    cfg = camera_cfg or {}
    img_w = int(cfg.get("img_width", img_size[0]))
    img_h = int(cfg.get("img_height", img_size[1]))
    min_bbox_w = float(cfg.get("min_bbox_w_px", 20.0))
    min_bbox_h = float(cfg.get("min_bbox_h_px", 20.0))
    depth_margin = float(cfg.get("depth_occl_margin_m", 1.5))
    depth_max_ratio = float(cfg.get("depth_occl_max_ratio", 0.55))
    depth_min_pts = int(cfg.get("depth_occl_min_pts", 5))

    sample = nusc.get("sample", sample_token)

    best_vis: Optional[Dict[str, Any]] = None
    best_vis_area = -1.0

    best_fallback: Optional[Dict[str, Any]] = None
    best_fallback_area = -1.0

    any_occluded = False
    best_occl_ratio = 0.0

    for cam in CAM_CHANNELS:
        cam_token = sample["data"][cam]
        _path, boxes, cam_intrinsic = nusc.get_sample_data(
            cam_token,
            box_vis_level=BoxVisibility.ANY,
            selected_anntokens=[ann_token],
        )
        if not boxes:
            continue

        corners_3d = boxes[0].corners()
        in_front = corners_3d[2, :] > 0.1
        if not np.any(in_front):
            continue

        corners_2d = view_points(corners_3d[:, in_front], cam_intrinsic, normalize=True)[:2, :]
        x1 = float(np.clip(np.min(corners_2d[0, :]), 0.0, float(img_w)))
        y1 = float(np.clip(np.min(corners_2d[1, :]), 0.0, float(img_h)))
        x2 = float(np.clip(np.max(corners_2d[0, :]), 0.0, float(img_w)))
        y2 = float(np.clip(np.max(corners_2d[1, :]), 0.0, float(img_h)))

        bw = x2 - x1
        bh = y2 - y1
        if bw <= 0.0 or bh <= 0.0:
            continue

        area = bw * bh
        bbox = (x1, y1, x2, y2)

        if area > best_fallback_area:
            best_fallback_area = area
            best_fallback = {"cam": cam, "bbox": bbox}

        # B1: Minimum projected 2D pixel size check
        if bw < min_bbox_w or bh < min_bbox_h:
            continue

        # E6: LiDAR Depth Consistency occlusion check
        # Use front-most visible corner depth so the object's own front bumper is never treated as an occluder.
        occl_ratio = 0.0
        is_occluded = False
        if cam_lidar_cache is not None and cam in cam_lidar_cache:
            u, v, d = cam_lidar_cache[cam]
            if u.size > 0:
                in_box = (u >= x1) & (u <= x2) & (v >= y1) & (v <= y2)
                n_in = int(np.count_nonzero(in_box))
                if n_in >= depth_min_pts:
                    obj_front_depth = float(np.min(corners_3d[2, in_front]))
                    d_in = d[in_box]
                    occl_ratio = float(np.mean(d_in < (obj_front_depth - depth_margin)))
                    is_occluded = occl_ratio > depth_max_ratio

        if is_occluded:
            any_occluded = True
            best_occl_ratio = max(best_occl_ratio, occl_ratio)
            continue

        if area > best_vis_area:
            best_vis_area = area
            best_vis = {
                "cam": cam,
                "bbox": bbox,
                "occl_ratio": round(occl_ratio, 4),
            }

    if best_vis is not None:
        return {
            "cam_visible": True,
            "cam_channel": best_vis["cam"],
            "bbox_2d": best_vis["bbox"],
            "occl_ratio": best_vis["occl_ratio"],
            "occluded_by_lidar": False,
            "fallback_cam": best_vis["cam"],
            "fallback_bbox_2d": best_vis["bbox"],
        }

    return {
        "cam_visible": False,
        "cam_channel": None,
        "bbox_2d": None,
        "occl_ratio": round(best_occl_ratio, 4),
        "occluded_by_lidar": any_occluded,
        "fallback_cam": best_fallback["cam"] if best_fallback else None,
        "fallback_bbox_2d": best_fallback["bbox"] if best_fallback else None,
    }


def project_box_to_camera(
    nusc: NuScenes,
    sample_token: str,
    ann_token: str,
    img_size: Tuple[int, int] = (1600, 900),
    camera_cfg: Optional[Mapping[str, Any]] = None,
    cam_lidar_cache: Optional[CamLidarCache] = None,
) -> Tuple[bool, Optional[str], Optional[Tuple[float, float, float, float]]]:
    """Check if an annotation is visible in any of the 6 cameras and return its best 2D bbox.

    Returns:
        (is_visible, camera_channel, (x1, y1, x2, y2))
    """
    detail = project_box_to_camera_detail(
        nusc=nusc,
        sample_token=sample_token,
        ann_token=ann_token,
        img_size=img_size,
        camera_cfg=camera_cfg,
        cam_lidar_cache=cam_lidar_cache,
    )
    return detail["cam_visible"], detail["cam_channel"], detail["bbox_2d"]


def get_safe_velocity(
    nusc: NuScenes,
    ann_token: str,
    moving_speed_mps: float = 0.5,
) -> Tuple[float, str]:
    """Return `(speed_mps, motion_state)` without ever coercing NaN to 0 (E11).

    `motion_state` is one of: `"Moving"`, `"Static"`, `"Unknown_Velocity"`.
    """
    vel = nusc.box_velocity(ann_token)
    vx, vy = float(vel[0]), float(vel[1])
    if np.isnan(vx) or np.isnan(vy):
        return float("nan"), "Unknown_Velocity"
    speed = float(np.hypot(vx, vy))
    state = "Moving" if speed > float(moving_speed_mps) else "Static"
    return round(speed, 4), state
