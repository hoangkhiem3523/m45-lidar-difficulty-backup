"""Shared nuScenes & 3D geometry helpers for M45.

Convention (see DECISIONS.md):
- All LiDAR point clouds and GT boxes are expressed in the keyframe's LIDAR_TOP frame.
- Local box coordinates have origin at box center, X along length (l), Y along width (w), Z along height (h).
- 3D -> 2D projection uses nuscenes-devkit (`get_sample_data`, `view_points`) as the single reference.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import yaml
from nuscenes.nuscenes import NuScenes
from nuscenes.utils.data_classes import Box, LidarPointCloud
from nuscenes.utils.geometry_utils import BoxVisibility, view_points

CAM_CHANNELS: Tuple[str, ...] = (
    "CAM_FRONT",
    "CAM_FRONT_LEFT",
    "CAM_FRONT_RIGHT",
    "CAM_BACK",
    "CAM_BACK_LEFT",
    "CAM_BACK_RIGHT",
)


def load_config(config_path: str | Path = "configs/thresholds.yaml") -> Dict:
    """Load centralized YAML configuration."""
    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path.resolve()}")
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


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


def project_box_to_camera(
    nusc: NuScenes,
    sample_token: str,
    ann_token: str,
    img_size: Tuple[int, int] = (1600, 900),
) -> Tuple[bool, Optional[str], Optional[Tuple[float, float, float, float]]]:
    """Check if an annotation is visible in any of the 6 cameras and return its 2D bbox.

    Returns:
        (is_visible, camera_channel, (x1, y1, x2, y2))
    """
    sample = nusc.get("sample", sample_token)
    img_w, img_h = img_size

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
        # Keep only corners in front of camera (z > 0)
        in_front = corners_3d[2, :] > 0.1
        if not np.any(in_front):
            continue

        corners_2d = view_points(corners_3d[:, in_front], cam_intrinsic, normalize=True)[:2, :]
        x1 = float(np.clip(np.min(corners_2d[0, :]), 0, img_w))
        y1 = float(np.clip(np.min(corners_2d[1, :]), 0, img_h))
        x2 = float(np.clip(np.max(corners_2d[0, :]), 0, img_w))
        y2 = float(np.clip(np.max(corners_2d[1, :]), 0, img_h))

        if x2 > x1 and y2 > y1:
            return True, cam, (x1, y1, x2, y2)

    return False, None, None
