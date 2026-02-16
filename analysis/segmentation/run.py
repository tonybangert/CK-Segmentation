"""
Segmentation Analysis Pipeline
===============================
Deliverable 2: Segmentation Strategy & ICP Pack

Reads win/loss analysis outputs and builds segment definitions,
tiering criteria, and ICP attributes.

Usage:
    python analysis/segmentation/run.py

Outputs:
    - analysis/segmentation/outputs/ (segment definitions, scoring criteria)
"""

import sys
from pathlib import Path

import pandas as pd
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# =============================================================================
# Configuration
# =============================================================================

DATA_DIR = PROJECT_ROOT / "data" / "processed"
WIN_LOSS_DIR = PROJECT_ROOT / "analysis" / "win-loss" / "outputs"
OUTPUT_DIR = Path(__file__).parent / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)


# =============================================================================
# Data Loading
# =============================================================================

def load_win_loss_findings() -> dict:
    """Load win rate analysis outputs from D1."""
    findings = {}
    for csv_file in WIN_LOSS_DIR.glob("win_rate_by_*.csv"):
        dimension = csv_file.stem.replace("win_rate_by_", "")
        findings[dimension] = pd.read_csv(csv_file, index_col=0)
        print(f"Loaded win rate data for: {dimension}")
    return findings


def load_deals() -> pd.DataFrame:
    """Load the cleaned deals dataset."""
    filepath = DATA_DIR / "deals_clean.csv"
    return pd.read_csv(filepath, parse_dates=["created_date", "close_date"])


# =============================================================================
# Segmentation Functions
# =============================================================================

def identify_winning_attributes(findings: dict) -> dict:
    """Identify attributes with above-average win rates."""
    winning_attrs = {}
    for dimension, df in findings.items():
        if "win_rate" in df.columns and "total_deals" in df.columns:
            # Only consider segments with meaningful sample size
            qualified = df[df["total_deals"] >= 5]
            overall_win_rate = qualified["wins"].sum() / qualified["total_deals"].sum() * 100

            winners = qualified[qualified["win_rate"] > overall_win_rate]
            winning_attrs[dimension] = {
                "overall_win_rate": round(overall_win_rate, 1),
                "winning_values": winners.index.tolist(),
                "winning_rates": winners["win_rate"].to_dict(),
                "sample_sizes": winners["total_deals"].to_dict(),
            }
            print(f"\n{dimension}: Overall win rate = {overall_win_rate:.1f}%")
            print(f"  Above-average: {winners.index.tolist()}")

    return winning_attrs


def build_tiering_logic(winning_attrs: dict) -> dict:
    """
    Define tiering rules based on winning attribute combinations.

    Tier 1: Matches 3+ winning attributes AND no disqualifiers
    Tier 2: Matches 2 winning attributes OR 1 with strong signal
    Tier 3: Matches 1 winning attribute OR emerging/untested
    """
    tiering = {
        "Tier 1": {
            "description": "Highest-probability opportunities",
            "criteria": "Matches 3+ winning attributes with no disqualifiers",
            "action": "Pursue actively — prioritize for outbound and campaigns",
            "attributes": {},  # Populated from winning_attrs
        },
        "Tier 2": {
            "description": "Good fit with partial signal match",
            "criteria": "Matches 2 winning attributes OR 1 with strong win rate signal",
            "action": "Pursue selectively — include in campaigns, monitor engagement",
            "attributes": {},
        },
        "Tier 3": {
            "description": "Exploratory opportunities",
            "criteria": "Matches 1 winning attribute OR emerging segment",
            "action": "Monitor — nurture passively, revisit quarterly",
            "attributes": {},
        },
    }

    # Save tiering logic
    tier_df = pd.DataFrame([
        {"tier": tier, **details}
        for tier, details in tiering.items()
    ])
    tier_df.to_csv(OUTPUT_DIR / "tiering_logic.csv", index=False)
    print("\nTiering logic saved.")

    return tiering


def score_accounts(df: pd.DataFrame, winning_attrs: dict) -> pd.DataFrame:
    """Score accounts based on ICP fit criteria."""
    # Placeholder — scoring logic depends on actual winning attributes
    print("\nAccount scoring requires calibration against actual data.")
    print("Run after D1 analysis is complete and winning attributes are confirmed.")
    return df


# =============================================================================
# Main Pipeline
# =============================================================================

def main():
    """Run the segmentation analysis pipeline."""
    print("=" * 60)
    print("Segmentation Analysis Pipeline")
    print("=" * 60)

    # Load D1 findings
    findings = load_win_loss_findings()

    if not findings:
        print("\nNo win/loss findings found. Run D1 analysis first.")
        print(f"Expected outputs in: {WIN_LOSS_DIR}")
        return

    # Identify winning attributes
    winning_attrs = identify_winning_attributes(findings)

    # Build tiering logic
    tiering = build_tiering_logic(winning_attrs)

    print("\n" + "=" * 60)
    print(f"Segmentation analysis complete. Outputs in {OUTPUT_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    main()
