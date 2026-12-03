"""J1.4 (Step 1) — Select & shuffle 60 blind-test cases (30 Baseline Red + 30 Pilot Red).

Outputs:
    1. `outputs/blind_test/blind_cases_input.csv`  (safe to share with render script: case_id, sample_token, ann_token)
    2. `outputs/blind_test/mapping_key_SECRET.csv` (KEEP PRIVATE until J1.5 blind grading finishes!)

Usage:
    python src/select_blind_cases.py
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


def select_blind_cases(
    hard_case_csv: str | Path,
    n_per_group: int = 30,
    seed: int = 42,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Sample 30 Baseline-only Red + 30 Pilot-only Red (cam_visible=True) and shuffle."""
    df = pd.read_csv(hard_case_csv)

    base_pool = df[
        (df["tier_baseline"] == "Red")
        & (df["tier_pilot"] != "Red")
        & (df["cam_visible"] == True)  # noqa: E712
    ].copy()
    pilot_pool = df[
        (df["tier_baseline"] != "Red")
        & (df["tier_pilot"] == "Red")
        & (df["cam_visible"] == True)  # noqa: E712
    ].copy()

    if len(base_pool) < n_per_group:
        raise ValueError(f"Not enough Baseline-only Red cases: {len(base_pool)} < {n_per_group}")
    if len(pilot_pool) < n_per_group:
        raise ValueError(f"Not enough Pilot-only Red cases: {len(pilot_pool)} < {n_per_group}")

    base_sample = base_pool.sample(n=n_per_group, random_state=seed).copy()
    base_sample["source_group"] = "Baseline_Red"

    pilot_sample = pilot_pool.sample(n=n_per_group, random_state=seed).copy()
    pilot_sample["source_group"] = "Pilot_Red"

    combined = pd.concat([base_sample, pilot_sample], ignore_index=True)
    combined = combined.sample(frac=1.0, random_state=seed).reset_index(drop=True)
    combined.insert(0, "case_id", [f"case_{i:02d}" for i in range(1, len(combined) + 1)])

    public_input = combined[["case_id", "sample_token", "ann_token"]].copy()
    secret_key = combined[
        [
            "case_id",
            "source_group",
            "sample_token",
            "ann_token",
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
    ].copy()
    return public_input, secret_key


def main() -> None:
    parser = argparse.ArgumentParser(description="J1.4 Step 1: Select 60 blind-test cases.")
    parser.add_argument(
        "--input",
        default="outputs/reports/hard_case_list.csv",
        help="Path to J1.3 hard_case_list.csv.",
    )
    parser.add_argument(
        "--out-dir",
        default="outputs/blind_test",
        help="Output folder for blind_cases_input.csv and mapping_key_SECRET.csv.",
    )
    parser.add_argument("--n-per-group", type=int, default=30, help="Cases per method (default 30).")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducibility.")
    args = parser.parse_args()

    public_df, secret_df = select_blind_cases(
        hard_case_csv=args.input,
        n_per_group=args.n_per_group,
        seed=args.seed,
    )

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    pub_path = out_dir / "blind_cases_input.csv"
    sec_path = out_dir / "mapping_key_SECRET.csv"

    public_df.to_csv(pub_path, index=False)
    secret_df.to_csv(sec_path, index=False)

    print(f"Saved {len(public_df)} blind cases -> {pub_path}")
    print(f"Saved SECRET mapping key       -> {sec_path} (DO NOT share before J1.5!)")
    print("Group counts:", secret_df["source_group"].value_counts().to_dict())
    print("Unique samples:", public_df["sample_token"].nunique(), "| Unique annotations:", public_df["ann_token"].nunique())


if __name__ == "__main__":
    main()
