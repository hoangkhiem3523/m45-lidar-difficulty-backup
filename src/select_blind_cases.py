"""J1.4 (Step 1, v2) — Stratified, leak-free blind-test case selector (A1 + A4 + A5 + E9).

Audit P0 invariants enforced:
- A5: Excludes `Unobservable` (num_pts == 0) before pool construction.
- A1: Enforces max 1 sample per `instance_token` across all unique cases (Baseline_Red, Pilot_Red, Control, Warmup).
- A4: Stratifies sampling by `class_group x dist_bin` and includes a Control group (`Pilot != Red`) to measure Miss Rate.
- E9: Adds Warm-up cases (excluded from main metrics) + Sentinel duplicate cases (intra-annotator consistency)
      and generates independent shuffled per-annotator manifests for CVAT local.

Outputs:
    1. `outputs/blind_test/blind_cases_input.csv`         (PUBLIC/safe for rendering: case_id, sample_token, ann_token)
    2. `outputs/blind_test/mapping_key_SECRET.csv`        (PRIVATE: ground-truth group & metrics — DO NOT OPEN before J1.5!)
    3. `outputs/blind_test/annotator_manifests_SECRET.csv`(PRIVATE: per-annotator shuffled order + warmup/sentinel flags)

Usage:
    python src/select_blind_cases.py
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Set, Tuple

import numpy as np
import pandas as pd

try:
    from src.nusc_utils import load_config
except ImportError:
    from nusc_utils import load_config


def _coarse_class(class_name: str) -> str:
    if class_name.startswith("vehicle."):
        return "vehicle"
    if class_name.startswith("human."):
        return "human"
    return "movable_other"


def _assign_strata(df: pd.DataFrame, dist_bins: Sequence[float]) -> pd.Series:
    c_grp = df["class"].astype(str).map(_coarse_class)
    labels = [f"{int(dist_bins[i])}-{int(dist_bins[i+1])}m" for i in range(len(dist_bins) - 1)]
    d_bin = pd.cut(df["dist"].astype(float), bins=list(dist_bins), labels=labels, include_lowest=True).astype(str)
    return c_grp + "_" + d_bin


def _stratified_sample_unique_instances(
    pool: pd.DataFrame,
    n_target: int,
    used_instances: Set[str],
    dist_bins: Sequence[float],
    rng: np.random.Generator,
    group_name: str,
) -> pd.DataFrame:
    """Sample `n_target` rows with strictly unique `instance_token`s, stratified by class_group x dist_bin."""
    if n_target <= 0:
        return pool.iloc[0:0].copy()

    avail = pool[~pool["instance_token"].isin(used_instances)].copy()
    if avail.empty:
        raise ValueError(f"Pool '{group_name}' is empty after excluding already-used instances.")

    # Shuffle deterministically, then pick 1 representative row per instance_token (A1)
    perm = rng.permutation(len(avail))
    avail = avail.iloc[perm].drop_duplicates(subset=["instance_token"], keep="first").reset_index(drop=True)

    if len(avail) < n_target:
        raise ValueError(
            f"Not enough unique instances in '{group_name}': {len(avail)} < {n_target}. "
            "Reduce n or relax filters."
        )

    avail["_stratum"] = _assign_strata(avail, dist_bins)
    counts = avail["_stratum"].value_counts()

    # Proportional allocation with largest-remainder rounding
    raw_alloc = (counts / counts.sum()) * n_target
    alloc = np.floor(raw_alloc).astype(int)
    # Cap at available stratum size
    alloc = np.minimum(alloc, counts)
    remainder = n_target - int(alloc.sum())

    if remainder > 0:
        frac = (raw_alloc - alloc).sort_values(ascending=False)
        for stratum in frac.index:
            if remainder <= 0:
                break
            if alloc[stratum] < counts[stratum]:
                alloc[stratum] += 1
                remainder -= 1

    # Fallback fill if any rounding left remainder > 0
    if remainder > 0:
        for stratum in counts.index:
            while remainder > 0 and alloc[stratum] < counts[stratum]:
                alloc[stratum] += 1
                remainder -= 1

    picked_parts: List[pd.DataFrame] = []
    for stratum, k in alloc.items():
        if k <= 0:
            continue
        sub = avail[avail["_stratum"] == stratum]
        idx = rng.choice(len(sub), size=int(k), replace=False)
        picked_parts.append(sub.iloc[idx])

    picked = pd.concat(picked_parts, ignore_index=True).drop(columns=["_stratum"])
    used_instances.update(picked["instance_token"].tolist())
    return picked


def select_blind_cases(
    hard_case_csv: str | Path,
    n_baseline_red: int = 30,
    n_pilot_red: int = 30,
    n_control: int = 20,
    n_warmup: int = 5,
    n_sentinel: int = 5,
    seed: int = 42,
    dist_bins: Sequence[float] = (0, 20, 40, 1000),
    annotators: Sequence[str] = ("A", "B", "C"),
    require_cam_visible: bool = False,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Select stratified, instance-unique blind test cases + per-annotator shuffled manifests."""
    df = pd.read_csv(hard_case_csv)
    if "instance_token" not in df.columns:
        raise ValueError(
            "Input CSV is missing 'instance_token' column (required for A1 deduplication). "
            "Run src/scoring.py v2 first."
        )

    # A5: Exclude Unobservable (0-point) objects before pooling
    obs_df = df[
        (df["num_pts"] > 0)
        & (df["tier_baseline"] != "Unobservable")
        & (df["tier_pilot"] != "Unobservable")
    ].copy()

    if require_cam_visible:
        obs_df = obs_df[obs_df["cam_visible"] == True].copy()  # noqa: E712

    rng = np.random.default_rng(int(seed))
    used_instances: Set[str] = set()

    # Pools
    base_pool = obs_df[(obs_df["tier_baseline"] == "Red") & (obs_df["tier_pilot"] != "Red")].copy()
    pilot_pool = obs_df[(obs_df["tier_baseline"] != "Red") & (obs_df["tier_pilot"] == "Red")].copy()
    control_pool = obs_df[obs_df["tier_pilot"] != "Red"].copy()

    base_sample = _stratified_sample_unique_instances(
        base_pool, n_baseline_red, used_instances, dist_bins, rng, "Baseline_Red"
    )
    base_sample["source_group"] = "Baseline_Red"
    base_sample["is_warmup"] = False

    pilot_sample = _stratified_sample_unique_instances(
        pilot_pool, n_pilot_red, used_instances, dist_bins, rng, "Pilot_Red"
    )
    pilot_sample["source_group"] = "Pilot_Red"
    pilot_sample["is_warmup"] = False

    control_sample = _stratified_sample_unique_instances(
        control_pool, n_control, used_instances, dist_bins, rng, "Control"
    )
    control_sample["source_group"] = "Control"
    control_sample["is_warmup"] = False

    # Warm-up cases from remaining unused observable pool (E9)
    warmup_sample = _stratified_sample_unique_instances(
        obs_df, n_warmup, used_instances, dist_bins, rng, "Warmup"
    )
    warmup_sample["source_group"] = "Warmup"
    warmup_sample["is_warmup"] = True

    combined = pd.concat([base_sample, pilot_sample, control_sample, warmup_sample], ignore_index=True)
    # Shuffle master list so case_id reveals nothing about source_group
    master_perm = rng.permutation(len(combined))
    combined = combined.iloc[master_perm].reset_index(drop=True)
    combined.insert(0, "case_id", [f"CASE_{i:03d}" for i in range(1, len(combined) + 1)])

    # Verify A1 invariant strictly
    assert combined["instance_token"].nunique() == len(combined), "A1 violation: duplicate instance_token!"

    public_input = combined[["case_id", "sample_token", "ann_token"]].copy()

    secret_cols = [
        "case_id",
        "source_group",
        "is_warmup",
        "sample_token",
        "ann_token",
        "instance_token",
        "class",
        "dist",
        "num_pts",
        "density",
        "pca_ratio",
        "cam_visible",
        "tier_baseline",
        "tier_pilot",
        "reason",
    ]
    for opt_col in ("span_x", "span_y", "bev_grid_occ", "z_span_ratio", "risk_score", "motion_state"):
        if opt_col in combined.columns:
            secret_cols.append(opt_col)
    secret_key = combined[secret_cols].copy()

    # E9: Per-annotator shuffled manifests (Warmup first, then shuffled Main + Sentinel duplicates)
    main_cases = combined[~combined["is_warmup"]].copy()
    warmup_cases = combined[combined["is_warmup"]].copy()

    sentinel_k = min(int(n_sentinel), len(main_cases))
    sentinel_idx = rng.choice(len(main_cases), size=sentinel_k, replace=False) if sentinel_k > 0 else []
    sentinel_cases = main_cases.iloc[sentinel_idx].copy()

    manifest_rows: List[Dict[str, Any]] = []
    for a_idx, annotator in enumerate(annotators):
        a_rng = np.random.default_rng(int(seed) + 1000 + a_idx)

        # Warm-up block first (shuffled per annotator)
        w_order = warmup_cases.iloc[a_rng.permutation(len(warmup_cases))] if not warmup_cases.empty else warmup_cases
        seq = 1
        for _, row in w_order.iterrows():
            manifest_rows.append(
                {
                    "annotator": annotator,
                    "blind_id": f"{annotator}_{seq:03d}",
                    "case_id": row["case_id"],
                    "is_warmup": True,
                    "is_sentinel": False,
                }
            )
            seq += 1

        # Main + Sentinel block shuffled together
        body_items: List[Tuple[str, bool]] = [(cid, False) for cid in main_cases["case_id"].tolist()]
        body_items.extend([(cid, True) for cid in sentinel_cases["case_id"].tolist()])
        b_perm = a_rng.permutation(len(body_items))
        for idx in b_perm:
            cid, is_sent = body_items[int(idx)]
            manifest_rows.append(
                {
                    "annotator": annotator,
                    "blind_id": f"{annotator}_{seq:03d}",
                    "case_id": cid,
                    "is_warmup": False,
                    "is_sentinel": is_sent,
                }
            )
            seq += 1

    manifests_df = pd.DataFrame(manifest_rows)
    return public_input, secret_key, manifests_df


def main() -> None:
    parser = argparse.ArgumentParser(description="J1.4 Step 1 (v2): Stratified blind-test selector.")
    parser.add_argument("--config", default="configs/thresholds.yaml", help="Path to YAML config.")
    parser.add_argument(
        "--input",
        default="outputs/reports/hard_case_list.csv",
        help="Path to J1.3 v2 hard_case_list.csv.",
    )
    parser.add_argument(
        "--out-dir",
        default="outputs/blind_test",
        help="Output folder for blind_cases_input.csv and SECRET keys.",
    )
    parser.add_argument("--n-baseline-red", type=int, default=None)
    parser.add_argument("--n-pilot-red", type=int, default=None)
    parser.add_argument("--n-control", type=int, default=None)
    parser.add_argument("--n-warmup", type=int, default=None)
    parser.add_argument("--n-sentinel", type=int, default=None)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument(
        "--require-cam-visible",
        action="store_true",
        help="If set, restrict pools to cam_visible==True only.",
    )
    args = parser.parse_args()

    cfg = load_config(args.config)
    bt_cfg: Mapping[str, Any] = cfg.get("blind_test", {})

    n_base = args.n_baseline_red if args.n_baseline_red is not None else int(bt_cfg.get("n_baseline_red", 30))
    n_pilot = args.n_pilot_red if args.n_pilot_red is not None else int(bt_cfg.get("n_pilot_red", 30))
    n_ctrl = args.n_control if args.n_control is not None else int(bt_cfg.get("n_control", 20))
    n_warm = args.n_warmup if args.n_warmup is not None else int(bt_cfg.get("n_warmup", 5))
    n_sent = args.n_sentinel if args.n_sentinel is not None else int(bt_cfg.get("n_sentinel", 5))
    seed = args.seed if args.seed is not None else int(bt_cfg.get("random_seed", 42))
    dist_bins = bt_cfg.get("dist_bins_m", [0, 20, 40, 1000])
    annotators = bt_cfg.get("annotators", ["A", "B", "C"])

    public_df, secret_df, manifests_df = select_blind_cases(
        hard_case_csv=args.input,
        n_baseline_red=n_base,
        n_pilot_red=n_pilot,
        n_control=n_ctrl,
        n_warmup=n_warm,
        n_sentinel=n_sent,
        seed=seed,
        dist_bins=dist_bins,
        annotators=annotators,
        require_cam_visible=args.require_cam_visible,
    )

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    pub_path = out_dir / "blind_cases_input.csv"
    sec_path = out_dir / "mapping_key_SECRET.csv"
    man_path = out_dir / "annotator_manifests_SECRET.csv"

    public_df.to_csv(pub_path, index=False)
    secret_df.to_csv(sec_path, index=False)
    manifests_df.to_csv(man_path, index=False)

    print(f"Saved {len(public_df)} unique blind cases -> {pub_path}")
    print(f"Saved SECRET mapping key            -> {sec_path} (DO NOT open before J1.5!)")
    print(f"Saved SECRET annotator manifests    -> {man_path} ({len(manifests_df)} total rows)")
    print("Group counts:    ", secret_df["source_group"].value_counts().to_dict())
    print(
        "Uniqueness check:",
        f"instances={secret_df['instance_token'].nunique()}/{len(secret_df)} |",
        f"samples={public_df['sample_token'].nunique()} |",
        f"anns={public_df['ann_token'].nunique()}",
    )


if __name__ == "__main__":
    main()
