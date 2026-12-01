"""J0.2 — Extract object-level metadata from nuScenes-mini into data/objects.csv.

Data Contract columns:
    sample_token, ann_token, class, dist, num_pts, w, l, h, visibility

Usage:
    python src/extract.py
    python src/extract.py --dataroot data/v1.0-mini --output data/objects.csv
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import List

import numpy as np
import pandas as pd
from tqdm import tqdm

try:
    from src.nusc_utils import load_config, load_gt_boxes_in_lidar, load_nuscenes
except ImportError:
    from nusc_utils import load_config, load_gt_boxes_in_lidar, load_nuscenes


def extract_objects(dataroot: str | Path, version: str = "v1.0-mini") -> pd.DataFrame:
    """Scan all samples in nuScenes and build the standardized objects DataFrame."""
    nusc = load_nuscenes(dataroot=dataroot, version=version)
    rows: List[dict] = []

    for sample in tqdm(nusc.sample, desc=f"Extracting {version}"):
        sample_token = sample["token"]
        boxes = load_gt_boxes_in_lidar(nusc, sample_token)

        for box in boxes:
            ann = nusc.get("sample_annotation", box.token)
            cx, cy, _cz = box.center
            dist = float(np.hypot(cx, cy))
            w, l, h = box.wlh

            rows.append(
                {
                    "sample_token": sample_token,
                    "ann_token": box.token,
                    "class": box.name,
                    "dist": round(dist, 3),
                    "num_pts": int(ann["num_lidar_pts"]),
                    "w": round(float(w), 3),
                    "l": round(float(l), 3),
                    "h": round(float(h), 3),
                    "visibility": int(ann["visibility_token"]),
                }
            )

    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract nuScenes objects to CSV (J0.2).")
    parser.add_argument("--config", default="configs/thresholds.yaml", help="Path to YAML config.")
    parser.add_argument("--dataroot", default=None, help="Override nuScenes dataroot path.")
    parser.add_argument("--version", default=None, help="Override nuScenes version.")
    parser.add_argument("--output", default="data/objects.csv", help="Output CSV path.")
    args = parser.parse_args()

    cfg = load_config(args.config)
    dataroot = args.dataroot or cfg["dataset"]["dataroot"]
    version = args.version or cfg["dataset"]["version"]

    df = extract_objects(dataroot=dataroot, version=version)

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False)

    n_samples = df["sample_token"].nunique() if not df.empty else 0
    n_zero = int((df["num_pts"] == 0).sum()) if not df.empty else 0
    print(f"Saved {len(df)} objects across {n_samples} samples -> {out_path}")
    print(f"Zero-point objects: {n_zero} ({(n_zero / max(len(df), 1)) * 100:.1f}%)")
    if not df.empty:
        print("Top 5 classes:")
        print(df["class"].value_counts().head(5).to_string())


if __name__ == "__main__":
    main()
