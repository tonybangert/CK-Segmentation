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
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from templates.chart_config import (
    COLORS,
    TIER_COLORS,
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

MIN_SAMPLE_SIZE = 5  # Per methodology.md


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
    closed = df[df["deal_stage"].isin(["Closed Won", "Closed Lost"])].copy()

    summary = closed.groupby("deal_stage").agg(
        count=("deal_amount", "size"),
        total_value=("deal_amount", "sum"),
        avg_value=("deal_amount", "mean"),
        median_value=("deal_amount", "median"),
    ).round(2)

    total_closed = summary["count"].sum()
    if total_closed > 0:
        summary["pct_of_total"] = (summary["count"] / total_closed * 100).round(1)

    print("\n=== Win/Loss Summary ===")
    print(summary)
    summary.to_csv(OUTPUT_DIR / "win_loss_summary.csv")

    # --- Chart: Win/Loss count bar ---
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    colors = [COLORS["success"] if s == "Closed Won" else COLORS["danger"]
              for s in summary.index]
    summary["count"].plot(kind="bar", ax=axes[0], color=colors)
    format_chart(axes[0], "Win/Loss by Count", "", "Number of Deals")
    axes[0].set_xticklabels(axes[0].get_xticklabels(), rotation=0)

    summary["total_value"].plot(kind="bar", ax=axes[1], color=colors)
    format_chart(axes[1], "Win/Loss by Value", "", "Total Value ($)")
    axes[1].set_xticklabels(axes[1].get_xticklabels(), rotation=0)

    save_chart(fig, str(OUTPUT_DIR / "win_loss_overview.png"))

    return summary


def win_loss_trend(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate win rate trended over time (quarterly)."""
    closed = df[df["deal_stage"].isin(["Closed Won", "Closed Lost"])].copy()
    if closed.empty or closed["close_date"].isna().all():
        print("\nSkipping trend analysis — no close dates available")
        return pd.DataFrame()

    closed["quarter"] = closed["close_date"].dt.to_period("Q").astype(str)

    trend = closed.groupby("quarter").agg(
        total_deals=("is_won", "size"),
        wins=("is_won", "sum"),
        total_value=("deal_amount", "sum"),
        won_value=("deal_amount", lambda x: x[closed.loc[x.index, "is_won"] == 1].sum()),
    )
    trend["win_rate"] = (trend["wins"] / trend["total_deals"] * 100).round(1)

    print("\n=== Win Rate Trend (Quarterly) ===")
    print(trend)
    trend.to_csv(OUTPUT_DIR / "win_rate_trend.csv")

    # --- Chart: Win rate over time ---
    if len(trend) >= 2:
        fig, ax1 = plt.subplots(figsize=(12, 6))

        ax1.bar(range(len(trend)), trend["total_deals"],
                color=COLORS["neutral"], alpha=0.3, label="Total Deals")
        ax1.set_ylabel("Deal Count", color=COLORS["neutral"])

        ax2 = ax1.twinx()
        ax2.plot(range(len(trend)), trend["win_rate"],
                 color=COLORS["primary"], linewidth=2.5, marker="o",
                 markersize=8, label="Win Rate %")
        ax2.set_ylabel("Win Rate (%)", color=COLORS["primary"])
        ax2.set_ylim(0, 100)

        ax1.set_xticks(range(len(trend)))
        ax1.set_xticklabels(trend.index, rotation=45, ha="right")
        format_chart(ax1, "Win Rate Trend (Quarterly)", "Quarter", "")

        lines1, labels1 = ax1.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")

        save_chart(fig, str(OUTPUT_DIR / "win_rate_trend.png"))

    return trend


def win_rate_by_dimension(df: pd.DataFrame, dimension: str) -> pd.DataFrame:
    """Calculate win rate segmented by a given dimension."""
    closed = df[df["deal_stage"].isin(["Closed Won", "Closed Lost"])].copy()
    closed = closed.dropna(subset=[dimension])

    if closed.empty:
        print(f"\nSkipping {dimension} — no data available")
        return pd.DataFrame()

    stats = closed.groupby(dimension).agg(
        total_deals=("is_won", "size"),
        wins=("is_won", "sum"),
        avg_deal_value=("deal_amount", "mean"),
    )
    stats["win_rate"] = (stats["wins"] / stats["total_deals"] * 100).round(1)
    stats["avg_deal_value"] = stats["avg_deal_value"].round(0)
    stats = stats.sort_values("win_rate", ascending=False)

    # Flag low sample sizes
    stats["sample_flag"] = stats["total_deals"].apply(
        lambda n: "" if n >= MIN_SAMPLE_SIZE else f"n<{MIN_SAMPLE_SIZE}"
    )

    print(f"\n=== Win Rate by {dimension} ===")
    print(stats)
    stats.to_csv(OUTPUT_DIR / f"win_rate_by_{dimension}.csv")

    # --- Chart ---
    qualified = stats[stats["total_deals"] >= MIN_SAMPLE_SIZE]
    if not qualified.empty and len(qualified) >= 2:
        fig, ax = plt.subplots(figsize=(12, max(6, len(qualified) * 0.6)))

        overall_wr = closed["is_won"].mean() * 100
        colors_list = [COLORS["success"] if wr >= overall_wr else COLORS["danger"]
                       for wr in qualified["win_rate"]]

        bars = ax.barh(range(len(qualified)), qualified["win_rate"], color=colors_list)
        ax.set_yticks(range(len(qualified)))
        ax.set_yticklabels([f"{idx} (n={row['total_deals']})"
                            for idx, row in qualified.iterrows()])
        ax.axvline(x=overall_wr, color=COLORS["neutral"], linestyle="--",
                   linewidth=1.5, label=f"Overall: {overall_wr:.1f}%")
        ax.legend()
        ax.set_xlim(0, 100)

        for bar, val in zip(bars, qualified["win_rate"]):
            ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height() / 2,
                    f"{val:.0f}%", va="center", fontsize=10)

        format_chart(ax, f"Win Rate by {dimension.replace('_', ' ').title()}",
                     "Win Rate (%)", "")
        save_chart(fig, str(OUTPUT_DIR / f"win_rate_by_{dimension}.png"))

    return stats


def sales_cycle_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """Analyze sales cycle duration for won vs lost deals."""
    closed = df[df["deal_stage"].isin(["Closed Won", "Closed Lost"])].copy()

    if "cycle_days" not in closed.columns:
        closed["cycle_days"] = (closed["close_date"] - closed["created_date"]).dt.days

    # Remove negative or extreme outliers
    closed = closed[(closed["cycle_days"] >= 0) & (closed["cycle_days"] <= 730)]

    if closed.empty:
        print("\nSkipping sales cycle analysis — no valid data")
        return pd.DataFrame()

    stats = closed.groupby("deal_stage")["cycle_days"].describe().round(1)
    print("\n=== Sales Cycle Duration (days) ===")
    print(stats)
    stats.to_csv(OUTPUT_DIR / "sales_cycle_analysis.csv")

    # --- Chart: Distribution comparison ---
    fig, ax = plt.subplots(figsize=(12, 6))
    for stage, color in [("Closed Won", COLORS["success"]), ("Closed Lost", COLORS["danger"])]:
        data = closed[closed["deal_stage"] == stage]["cycle_days"]
        if not data.empty:
            ax.hist(data, bins=25, alpha=0.6, color=color, label=stage, edgecolor="white")

    format_chart(ax, "Sales Cycle Duration Distribution", "Days to Close", "Number of Deals")
    ax.legend()
    save_chart(fig, str(OUTPUT_DIR / "sales_cycle_distribution.png"))

    return stats


def stage_conversion_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """Analyze stage-to-stage conversion rates across the pipeline."""
    # Define expected stage order
    stage_order = [
        "Appointment Scheduled",
        "Qualified to Buy",
        "Presentation Scheduled",
        "Decision Maker Bought-In",
        "Contract Sent",
        "Closed Won",
    ]

    # Only use stages that exist in data
    existing_stages = [s for s in stage_order if s in df["deal_stage"].values]
    if len(existing_stages) < 2:
        print("\nSkipping stage conversion — insufficient stage data")
        return pd.DataFrame()

    # Count deals that reached each stage (including won deals that passed through)
    closed_won = df[df["deal_stage"] == "Closed Won"]
    all_deals = df.copy()

    stage_counts = {}
    for stage in existing_stages:
        at_or_past = df[df["deal_stage"].isin(
            existing_stages[existing_stages.index(stage):]
        )]
        stage_counts[stage] = len(at_or_past) + len(closed_won) if stage != "Closed Won" else len(closed_won)

    # Build conversion table
    conversions = []
    for i in range(len(existing_stages) - 1):
        from_stage = existing_stages[i]
        to_stage = existing_stages[i + 1]
        from_count = stage_counts.get(from_stage, 0)
        to_count = stage_counts.get(to_stage, 0)
        rate = (to_count / from_count * 100) if from_count > 0 else 0

        conversions.append({
            "from_stage": from_stage,
            "to_stage": to_stage,
            "from_count": from_count,
            "to_count": to_count,
            "conversion_rate": round(rate, 1),
        })

    conv_df = pd.DataFrame(conversions)
    print("\n=== Stage Conversion Rates ===")
    print(conv_df)
    conv_df.to_csv(OUTPUT_DIR / "stage_conversions.csv", index=False)

    # --- Chart: Funnel ---
    if not conv_df.empty:
        fig, ax = plt.subplots(figsize=(12, 6))
        stages = [conv_df.iloc[0]["from_stage"]] + conv_df["to_stage"].tolist()
        counts = [conv_df.iloc[0]["from_count"]] + conv_df["to_count"].tolist()

        bars = ax.bar(range(len(stages)), counts,
                      color=[CATEGORICAL_PALETTE[i % len(CATEGORICAL_PALETTE)]
                             for i in range(len(stages))])
        ax.set_xticks(range(len(stages)))
        ax.set_xticklabels(stages, rotation=45, ha="right")

        for bar, count in zip(bars, counts):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                    str(count), ha="center", va="bottom", fontsize=10, fontweight="bold")

        format_chart(ax, "Pipeline Funnel — Deal Volume by Stage", "", "Number of Deals")
        save_chart(fig, str(OUTPUT_DIR / "pipeline_funnel.png"))

    return conv_df


def revenue_concentration(df: pd.DataFrame) -> pd.DataFrame:
    """Analyze revenue concentration among won deals."""
    won = df[df["deal_stage"] == "Closed Won"].dropna(subset=["deal_amount"]).copy()

    if won.empty:
        print("\nSkipping revenue concentration — no won deals")
        return pd.DataFrame()

    won = won.sort_values("deal_amount", ascending=False).reset_index(drop=True)
    won["cumulative_revenue"] = won["deal_amount"].cumsum()
    total_revenue = won["deal_amount"].sum()
    won["cumulative_pct"] = (won["cumulative_revenue"] / total_revenue * 100).round(1)
    won["deal_rank"] = range(1, len(won) + 1)

    # Key metrics
    top_10_pct = won.head(10)["deal_amount"].sum() / total_revenue * 100 if len(won) >= 10 else 100
    top_20_pct = won.head(20)["deal_amount"].sum() / total_revenue * 100 if len(won) >= 20 else 100

    concentration = pd.DataFrame({
        "metric": ["Total Won Revenue", "Won Deal Count", "Avg Deal Size",
                    "Top 10 Deals (% Revenue)", "Top 20 Deals (% Revenue)"],
        "value": [f"${total_revenue:,.0f}", len(won), f"${won['deal_amount'].mean():,.0f}",
                  f"{top_10_pct:.1f}%", f"{top_20_pct:.1f}%"],
    })

    print("\n=== Revenue Concentration ===")
    print(concentration.to_string(index=False))
    concentration.to_csv(OUTPUT_DIR / "revenue_concentration.csv", index=False)

    # --- Chart: Pareto ---
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.bar(range(len(won)), won["deal_amount"], color=COLORS["primary"], alpha=0.7)
    ax2 = ax.twinx()
    ax2.plot(range(len(won)), won["cumulative_pct"],
             color=COLORS["danger"], linewidth=2, label="Cumulative %")
    ax2.set_ylim(0, 105)
    ax2.set_ylabel("Cumulative Revenue (%)")
    ax2.axhline(y=80, color=COLORS["warning"], linestyle="--", alpha=0.7, label="80% line")
    ax2.legend(loc="center right")

    format_chart(ax, "Revenue Concentration (Pareto)", "Deals (ranked by value)", "Deal Value ($)")
    save_chart(fig, str(OUTPUT_DIR / "revenue_concentration.png"))

    return concentration


def deal_owner_performance(df: pd.DataFrame) -> pd.DataFrame:
    """Analyze win rate and performance by deal owner."""
    if "deal_owner" not in df.columns:
        print("\nSkipping deal owner analysis — column not found")
        return pd.DataFrame()

    closed = df[df["deal_stage"].isin(["Closed Won", "Closed Lost"])].copy()
    closed = closed.dropna(subset=["deal_owner"])

    stats = closed.groupby("deal_owner").agg(
        total_deals=("is_won", "size"),
        wins=("is_won", "sum"),
        total_value=("deal_amount", "sum"),
        avg_deal_value=("deal_amount", "mean"),
    )
    stats["win_rate"] = (stats["wins"] / stats["total_deals"] * 100).round(1)
    stats["avg_deal_value"] = stats["avg_deal_value"].round(0)
    stats = stats.sort_values("win_rate", ascending=False)

    print("\n=== Deal Owner Performance ===")
    print(stats)
    stats.to_csv(OUTPUT_DIR / "deal_owner_performance.csv")

    return stats


def synthesize_drivers(df: pd.DataFrame) -> dict:
    """Identify top win and loss drivers from the quantitative data."""
    closed = df[df["deal_stage"].isin(["Closed Won", "Closed Lost"])].copy()
    overall_win_rate = closed["is_won"].mean() * 100

    drivers = {"win_drivers": [], "loss_drivers": [], "overall_win_rate": round(overall_win_rate, 1)}

    dimensions = ["industry", "company_size_band", "deal_source", "buyer_title"]
    for dim in dimensions:
        if dim not in closed.columns:
            continue
        dim_data = closed.dropna(subset=[dim])
        if dim_data.empty:
            continue

        grouped = dim_data.groupby(dim)["is_won"].agg(["mean", "count"])
        grouped = grouped[grouped["count"] >= MIN_SAMPLE_SIZE]
        grouped["win_rate"] = (grouped["mean"] * 100).round(1)

        # Win drivers: significantly above average
        for idx, row in grouped.iterrows():
            delta = row["win_rate"] - overall_win_rate
            if delta >= 5:
                drivers["win_drivers"].append({
                    "dimension": dim,
                    "value": idx,
                    "win_rate": row["win_rate"],
                    "delta": round(delta, 1),
                    "sample_size": int(row["count"]),
                })
            elif delta <= -5:
                drivers["loss_drivers"].append({
                    "dimension": dim,
                    "value": idx,
                    "win_rate": row["win_rate"],
                    "delta": round(delta, 1),
                    "sample_size": int(row["count"]),
                })

    # Sort by impact
    drivers["win_drivers"].sort(key=lambda x: x["delta"], reverse=True)
    drivers["loss_drivers"].sort(key=lambda x: x["delta"])

    print("\n=== Top Win Drivers ===")
    for d in drivers["win_drivers"][:5]:
        print(f"  {d['dimension']}: {d['value']} — {d['win_rate']}% "
              f"(+{d['delta']}pp vs avg, n={d['sample_size']})")

    print("\n=== Top Loss Drivers ===")
    for d in drivers["loss_drivers"][:5]:
        print(f"  {d['dimension']}: {d['value']} — {d['win_rate']}% "
              f"({d['delta']}pp vs avg, n={d['sample_size']})")

    # Save
    pd.DataFrame(drivers["win_drivers"]).to_csv(OUTPUT_DIR / "win_drivers.csv", index=False)
    pd.DataFrame(drivers["loss_drivers"]).to_csv(OUTPUT_DIR / "loss_drivers.csv", index=False)

    return drivers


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
    win_loss_trend(df)
    sales_cycle_analysis(df)
    revenue_concentration(df)
    stage_conversion_analysis(df)
    deal_owner_performance(df)

    # Win rate by dimensions
    dimensions = ["industry", "company_size_band", "deal_source", "buyer_title"]
    for dim in dimensions:
        if dim in df.columns:
            win_rate_by_dimension(df, dim)
        else:
            print(f"\nSkipping {dim} — column not found in dataset")

    # Driver synthesis
    synthesize_drivers(df)

    print("\n" + "=" * 60)
    print(f"Analysis complete. Outputs saved to {OUTPUT_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    main()
