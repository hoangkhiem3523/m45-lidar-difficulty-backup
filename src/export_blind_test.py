"""J1.4 (Step 2) — Clean, anti-bias 2-panel Blind Test image renderer for CVAT local.

Renders 1600x720 PNGs with ZERO metadata leakage:
- Title: ONLY `case_id` (or opaque `blind_id` when generating per-annotator CVAT packs).
- Left Panel (Camera 2D): Best camera view cropped with road context + uniform thin dashed cyan
  3D wireframe (all 12 edges identical -> zero front/back heading leak). Safe fallback if out-of-FOV.
- Right Panel (LiDAR BEV 1-sweep): Object-centered relative coordinates, fixed [-12m, +12m] window
  (equal aspect, hidden ego coords to prevent distance anchoring), faint 2m x 2m grid, uniform
  mild height-colored 1-sweep points, thin dashed cyan footprint outline (NO heading arrow).

Usage:
    # Smoke test 3 images first for visual QA & CVAT check:
    python src/export_blind_test.py --input outputs/blind_test/blind_cases_input.csv --out-dir outputs/blind_test/images_smoke --limit 3

    # Full render (master images + optional per-annotator shuffled CVAT packs):
    python src/export_blind_test.py --input outputs/blind_test/blind_cases_input.csv --out-dir outputs/blind_test/images --manifests outputs/blind_test/annotator_manifests_SECRET.csv
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image
from nuscenes.nuscenes import NuScenes
from nuscenes.utils.data_classes import Box
from nuscenes.utils.geometry_utils import BoxVisibility, view_points
from tqdm import tqdm

try:
    from src.nusc_utils import (
        load_config,
        load_gt_boxes_in_lidar,
        load_lidar_points,
        load_nuscenes,
        project_box_to_camera_detail,
        project_lidar_to_cameras,
    )
except ImportError:
    from nusc_utils import (
        load_config,
        load_gt_boxes_in_lidar,
        load_lidar_points,
        load_nuscenes,
        project_box_to_camera_detail,
        project_lidar_to_cameras,
    )

# 12 edges of a nuScenes 3D box (corners 0..3 = front face, 4..7 = back face)
# Drawn uniformly with the SAME style so front/back GT heading is never leaked.
BOX_3D_EDGES: Tuple[Tuple[int, int], ...] = (
    (0, 1), (1, 2), (2, 3), (3, 0),
    (4, 5), (5, 6), (6, 7), (7, 4),
    (0, 4), (1, 5), (2, 6), (3, 7),
)


def _compute_crop_window(
    bbox_2d: Tuple[float, float, float, float],
    img_w: int,
    img_h: int,
    min_crop_w: float = 420.0,
    min_crop_h: float = 340.0,
) -> Tuple[int, int, int, int]:
    """Compute a context-preserving crop `(cx1, cy1, cx2, cy2)` around `bbox_2d`."""
    x1, y1, x2, y2 = bbox_2d
    bw = max(x2 - x1, 1.0)
    bh = max(y2 - y1, 1.0)
    cx = 0.5 * (x1 + x2)
    cy = 0.5 * (y1 + y2)

    pad = max(150.0, 1.6 * max(bw, bh))
    crop_w = max(bw + 2.0 * pad, min_crop_w)
    crop_h = max(bh + 2.0 * pad, min_crop_h)

    # Keep near ~1.25 aspect ratio to fit left panel cleanly
    target_ar = 1.25
    if crop_w / crop_h < target_ar:
        crop_w = crop_h * target_ar
    else:
        crop_h = crop_w / target_ar

    crop_w = min(crop_w, float(img_w))
    crop_h = min(crop_h, float(img_h))

    cx1 = int(np.clip(cx - 0.5 * crop_w, 0.0, max(0.0, img_w - crop_w)))
    cy1 = int(np.clip(cy - 0.5 * crop_h, 0.0, max(0.0, img_h - crop_h)))
    cx2 = int(min(img_w, cx1 + crop_w))
    cy2 = int(min(img_h, cy1 + crop_h))
    return cx1, cy1, cx2, cy2


def _draw_camera_panel(
    ax: plt.Axes,
    nusc: NuScenes,
    sample_token: str,
    ann_token: str,
    cam_channel: Optional[str],
    bbox_2d: Optional[Tuple[float, float, float, float]],
) -> None:
    """Render cropped 2D camera context with uniform thin dashed cyan 3D wireframe."""
    ax.set_facecolor("#111827")
    ax.set_xticks([])
    ax.set_yticks([])

    if cam_channel is None or bbox_2d is None:
        ax.text(
            0.5,
            0.5,
            "Object outside 6-camera FOV",
            color="#CBD5E1",
            fontsize=14,
            ha="center",
            va="center",
            transform=ax.transAxes,
        )
        ax.set_title("Camera 2D", color="#E2E8F0", fontsize=12, pad=8)
        return

    sample = nusc.get("sample", sample_token)
    cam_token = sample["data"][cam_channel]
    img_path, boxes, cam_intrinsic = nusc.get_sample_data(
        cam_token,
        box_vis_level=BoxVisibility.ANY,
        selected_anntokens=[ann_token],
    )

    img = Image.open(img_path)
    img_w, img_h = img.size
    cx1, cy1, cx2, cy2 = _compute_crop_window(bbox_2d, img_w=img_w, img_h=img_h)
    cropped = img.crop((cx1, cy1, cx2, cy2))

    ax.imshow(cropped)
    ax.set_xlim(0, cx2 - cx1)
    ax.set_ylim(cy2 - cy1, 0)

    # Draw uniform thin dashed cyan 3D wireframe (zero heading highlight)
    if boxes:
        corners_3d = boxes[0].corners()  # (3, 8)
        valid = corners_3d[2, :] > 0.1
        corners_2d = np.full((2, 8), np.nan, dtype=np.float64)
        if np.any(valid):
            proj = view_points(corners_3d[:, valid], cam_intrinsic, normalize=True)[:2, :]
            corners_2d[:, valid] = proj

        for i, j in BOX_3D_EDGES:
            if valid[i] and valid[j]:
                ax.plot(
                    [corners_2d[0, i] - cx1, corners_2d[0, j] - cx1],
                    [corners_2d[1, i] - cy1, corners_2d[1, j] - cy1],
                    color="#00E5FF",
                    linewidth=1.5,
                    linestyle="--",
                    alpha=0.75,
                )

    ax.set_title("Camera 2D (Context Crop)", color="#E2E8F0", fontsize=12, pad=8)


def _draw_bev_panel(
    ax: plt.Axes,
    points_lidar: np.ndarray,
    box: Optional[Box],
    roi_radius_m: float = 12.0,
) -> None:
    """Render object-centered 1-sweep LiDAR BEV with anti-bias fixed [-12m, +12m] window."""
    ax.set_facecolor("#0F172A")

    if box is None:
        ax.text(
            0.5,
            0.5,
            "Missing 3D box",
            color="#CBD5E1",
            fontsize=14,
            ha="center",
            va="center",
            transform=ax.transAxes,
        )
        ax.set_title("LiDAR BEV (1-Sweep)", color="#E2E8F0", fontsize=12, pad=8)
        return

    cx, cy, cz = float(box.center[0]), float(box.center[1]), float(box.center[2])

    # Relative coordinates centered at (0, 0) -> hides ego distance (E9)
    if points_lidar.size > 0:
        rx = points_lidar[:, 0] - cx
        ry = points_lidar[:, 1] - cy
        rz = points_lidar[:, 2] - cz
        in_roi = (np.abs(rx) <= roi_radius_m) & (np.abs(ry) <= roi_radius_m)
        if np.any(in_roi):
            z_clip = np.clip(rz[in_roi], -2.0, 2.5)
            ax.scatter(
                rx[in_roi],
                ry[in_roi],
                c=z_clip,
                cmap="viridis",
                vmin=-2.0,
                vmax=2.5,
                s=8.0,
                alpha=0.88,
                linewidths=0.0,
                zorder=2,
            )

    # Thin dashed cyan footprint outline (bottom 4 corners: indices 2, 3, 7, 6 in nuScenes Box.corners)
    corners = box.corners()  # (3, 8)
    bottom_idx = [2, 3, 7, 6, 2]
    bx = corners[0, bottom_idx] - cx
    by = corners[1, bottom_idx] - cy
    ax.plot(
        bx,
        by,
        color="#00E5FF",
        linewidth=1.4,
        linestyle="--",
        alpha=0.55,
        zorder=3,
    )

    ax.set_xlim(-roi_radius_m, roi_radius_m)
    ax.set_ylim(-roi_radius_m, roi_radius_m)
    ax.set_aspect("equal", adjustable="box")

    # Faint 2m x 2m grid (pure scale reference, relative ticks only)
    ticks = np.arange(-roi_radius_m, roi_radius_m + 0.1, 2.0)
    ax.set_xticks(ticks)
    ax.set_yticks(ticks)
    ax.set_xticklabels([f"{int(t)}" if int(t) % 4 == 0 else "" for t in ticks], color="#94A3B8", fontsize=9)
    ax.set_yticklabels([f"{int(t)}" if int(t) % 4 == 0 else "" for t in ticks], color="#94A3B8", fontsize=9)
    ax.grid(True, color="#334155", linestyle=":", linewidth=0.8, alpha=0.55, zorder=1)
    ax.tick_params(colors="#64748B", length=3)
    for spine in ax.spines.values():
        spine.set_edgecolor("#334155")

    ax.set_xlabel("Relative X (m) — 2m grid", color="#94A3B8", fontsize=10)
    ax.set_ylabel("Relative Y (m)", color="#94A3B8", fontsize=10)
    ax.set_title("LiDAR BEV (1-Sweep, Relative ROI)", color="#E2E8F0", fontsize=12, pad=8)


def render_case_figure(
    nusc: NuScenes,
    sample_token: str,
    ann_token: str,
    points_lidar: np.ndarray,
    box: Optional[Box],
    cam_channel: Optional[str],
    bbox_2d: Optional[Tuple[float, float, float, float]],
    title_text: str,
    out_path: Path,
    roi_radius_m: float = 12.0,
) -> None:
    """Render and save a single 1600x720 2-panel PNG with ONLY `title_text` as header."""
    fig, (ax_cam, ax_bev) = plt.subplots(
        1,
        2,
        figsize=(16.0, 7.2),
        dpi=100,
        gridspec_kw={"width_ratios": [1.15, 1.0]},
    )
    fig.patch.set_facecolor("#0B1120")

    _draw_camera_panel(
        ax=ax_cam,
        nusc=nusc,
        sample_token=sample_token,
        ann_token=ann_token,
        cam_channel=cam_channel,
        bbox_2d=bbox_2d,
    )
    _draw_bev_panel(
        ax=ax_bev,
        points_lidar=points_lidar,
        box=box,
        roi_radius_m=roi_radius_m,
    )

    # Zero leak: ONLY the opaque ID in the top title
    fig.suptitle(title_text, color="#F8FAFC", fontsize=16, fontweight="bold", y=0.97)
    fig.tight_layout(rect=[0.01, 0.01, 0.99, 0.92])

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=100, facecolor=fig.get_facecolor())
    plt.close(fig)


def export_blind_images(
    cases_df: pd.DataFrame,
    out_dir: Path,
    cfg: Dict,
    manifests_df: Optional[pd.DataFrame] = None,
    limit: Optional[int] = None,
) -> int:
    """Render all requested blind test cases (and optional per-annotator shuffled packs)."""
    if limit is not None:
        cases_df = cases_df.head(max(0, int(limit))).copy()

    if cases_df.empty:
        return 0

    dataset_cfg = cfg["dataset"]
    cam_cfg = cfg.get("camera", {})
    min_distance = float(cfg.get("multisweep", {}).get("min_distance_m", 1.0))
    roi_radius_m = float(cfg.get("demo", {}).get("roi_radius_m", 12.0))
    img_size = (int(cam_cfg.get("img_width", 1600)), int(cam_cfg.get("img_height", 900)))

    nusc = load_nuscenes(dataset_cfg["dataroot"], dataset_cfg["version"])

    # Group by sample_token so each sample's 1-sweep LiDAR + camera cache is loaded only ONCE
    by_sample = cases_df.groupby("sample_token", sort=False)

    # Optional map: case_id -> list of (annotator, blind_id)
    pack_map: Dict[str, List[Tuple[str, str]]] = {}
    if manifests_df is not None and not manifests_df.empty:
        for rec in manifests_df.to_dict(orient="records"):
            pack_map.setdefault(str(rec["case_id"]), []).append(
                (str(rec["annotator"]), str(rec["blind_id"]))
            )

    rendered = 0
    for sample_token, grp in tqdm(by_sample, total=len(by_sample), desc="Rendering blind test"):
        pts = load_lidar_points(nusc, str(sample_token), nsweeps=1, min_distance=min_distance)
        cam_cache = project_lidar_to_cameras(nusc, str(sample_token), pts, img_size=img_size)
        boxes = load_gt_boxes_in_lidar(nusc, str(sample_token))
        boxes_by_token = {b.token: b for b in boxes}

        for rec in grp.to_dict(orient="records"):
            case_id = str(rec["case_id"])
            ann_token = str(rec["ann_token"])
            box = boxes_by_token.get(ann_token)

            cam_detail = project_box_to_camera_detail(
                nusc=nusc,
                sample_token=str(sample_token),
                ann_token=ann_token,
                img_size=img_size,
                camera_cfg=cam_cfg,
                cam_lidar_cache=cam_cache,
            )
            cam_ch = cam_detail["cam_channel"] or cam_detail["fallback_cam"]
            bbox_2d = cam_detail["bbox_2d"] or cam_detail["fallback_bbox_2d"]

            # 1) Master QA image: out_dir / CASE_001.png
            render_case_figure(
                nusc=nusc,
                sample_token=str(sample_token),
                ann_token=ann_token,
                points_lidar=pts,
                box=box,
                cam_channel=cam_ch,
                bbox_2d=bbox_2d,
                title_text=case_id,
                out_path=out_dir / f"{case_id}.png",
                roi_radius_m=roi_radius_m,
            )
            rendered += 1

            # 2) Optional per-annotator shuffled CVAT packs with opaque blind_id title (zero sentinel leak)
            for annotator, blind_id in pack_map.get(case_id, []):
                render_case_figure(
                    nusc=nusc,
                    sample_token=str(sample_token),
                    ann_token=ann_token,
                    points_lidar=pts,
                    box=box,
                    cam_channel=cam_ch,
                    bbox_2d=bbox_2d,
                    title_text=blind_id,
                    out_path=out_dir / f"annotator_{annotator}" / f"{blind_id}.png",
                    roi_radius_m=roi_radius_m,
                )

    return rendered


def main() -> None:
    parser = argparse.ArgumentParser(description="J1.4 Step 2: Export leak-free 2-panel blind test images.")
    parser.add_argument(
        "--input",
        default="outputs/blind_test/blind_cases_input.csv",
        help="Input CSV with columns: case_id, sample_token, ann_token.",
    )
    parser.add_argument(
        "--out-dir",
        default="outputs/blind_test/images",
        help="Output directory for rendered PNG images.",
    )
    parser.add_argument("--config", default="configs/thresholds.yaml", help="Path to YAML config.")
    parser.add_argument("--limit", type=int, default=None, help="Optional limit on cases to render (e.g. --limit 3).")
    parser.add_argument(
        "--manifests",
        default=None,
        help="Optional path to annotator_manifests_SECRET.csv to also render shuffled annotator_A/B/C packs.",
    )
    args = parser.parse_args()

    cfg = load_config(args.config)
    cases_df = pd.read_csv(args.input)
    manifests_df = pd.read_csv(args.manifests) if args.manifests else None

    n_rendered = export_blind_images(
        cases_df=cases_df,
        out_dir=Path(args.out_dir),
        cfg=cfg,
        manifests_df=manifests_df,
        limit=args.limit,
    )
    print(f"Rendered {n_rendered} master blind-test images -> {Path(args.out_dir)}")
    if manifests_df is not None and args.limit is None:
        print(f"Also rendered per-annotator CVAT packs ({manifests_df['annotator'].nunique()} annotators).")


if __name__ == "__main__":
    main()
