"""
Win/Loss Analysis Pipeline
==========================
Deliverable 1: Revenue Insights Report

Reads cleaned HubSpot data and produces win/loss analysis outputs
including charts, summary statistics, and pattern identification.

Usage:
    python analysis/win-loss/run.py

Outputs:
    - analysis/win-loss/outputs/ (charts and summary data)
"""

import sys
from pathlib import Path

import pandas as pd

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from templates.chart_config import (
    COLORS,
    CATEGORICAL_PALETTE,
    format_chart,
    save_chart,
)

# =============================================================================
# Configuration
# =============================================================================

DATA_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_DIR = Path(__file__).parent / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)


# =============================================================================
# Data Loading
# =============================================================================

def load_deals() -> pd.DataFrame:
    """Load the cleaned deals dataset."""
    filepath = DATA_DIR / "deals_clean.csv"
    if not filepath.exists():
        raise FileNotFoundError(
            f"Cleaned deals file not found at {filepath}. "
            "Run the data cleaning pipeline first."
        )
    df = pd.read_csv(filepath, parse_dates=["created_date", "close_date"])
    print(f"Loaded {len(df)} deals")
    return df


# =============================================================================
# Analysis Functions
# =============================================================================

def win_loss_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate overall win/loss counts and values."""
    summary = df.groupby("deal_stage").agg(
        count=("deal_amount", "size"),
        total_value=("deal_amount", "sum"),
        avg_value=("deal_amount", "mean"),
        median_value=("deal_amount", "median"),
    ).round(2)
    print("\n=== Win/Loss Summary ===")
    print(summary)
    summary.to_csv(OUTPUT_DIR / "win_loss_summary.csv")
    return summary


def win_rate_by_dimension(df: pd.DataFrame, dimension: str) -> pd.DataFrame:
    """Calculate win rate segmented by a given dimension."""
    closed = df[df["deal_stage"].isin(["Closed Won", "Closed Lost"])].copy()
    closed["is_won"] = (closed["deal_stage"] == "Closed Won").astype(int)

    stats = closed.groupby(dimension).agg(
        total_deals=("is_won", "size"),
        wins=("is_won", "sum"),
    )
    stats["win_rate"] = (stats["wins"] / stats["total_deals"] * 100).round(1)
    stats = stats.sort_values("win_rate", ascending=False)

    print(f"\n=== Win Rate by {dimension} ===")
    print(stats)
    stats.to_csv(OUTPUT_DIR / f"win_rate_by_{dimension}.csv")
    return stats


def sales_cycle_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """Analyze sales cycle duration for won vs lost deals."""
    closed = df[df["deal_stage"].isin(["Closed Won", "Closed Lost"])].copy()
    closed["cycle_days"] = (closed["close_date"] - closed["created_date"]).dt.days

    # Remove negative or extreme outliers
    closed = closed[(closed["cycle_days"] >= 0) & (closed["cycle_days"] <= 730)]

    stats = closed.groupby("deal_stage")["cycle_days"].describe().round(1)
    print("\n=== Sales Cycle Duration (days) ===")
    print(stats)
    stats.to_csv(OUTPUT_DIR / "sales_cycle_analysis.csv")
    return stats


# =============================================================================
# Main Pipeline
# =============================================================================

def main():
    """Run the full win/loss analysis pipeline."""
    print("=" * 60)
    print("Win/Loss Analysis Pipeline")
    print("=" * 60)

    # Load data
    df = load_deals()

    # Core analyses
    win_loss_summary(df)
    sales_cycle_analysis(df)

    # Win rate by dimensions (adjust column names after data audit)
    dimensions = ["industry", "company_size_band", "deal_source"]
    for dim in dimensions:
        if dim in df.columns:
            win_rate_by_dimension(df, dim)
        else:
            print(f"\nSkipping {dim} — column not found in dataset")

    print("\n" + "=" * 60)
    print(f"Analysis complete. Outputs saved to {OUTPUT_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    main()
