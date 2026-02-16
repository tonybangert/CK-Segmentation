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

import json
import sys
from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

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
WIN_LOSS_DIR = PROJECT_ROOT / "analysis" / "win-loss" / "outputs"
OUTPUT_DIR = Path(__file__).parent / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

MIN_SAMPLE_SIZE = 5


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


def load_drivers() -> dict:
    """Load win/loss driver files from D1."""
    drivers = {"win_drivers": [], "loss_drivers": []}
    win_path = WIN_LOSS_DIR / "win_drivers.csv"
    loss_path = WIN_LOSS_DIR / "loss_drivers.csv"

    if win_path.exists():
        drivers["win_drivers"] = pd.read_csv(win_path).to_dict("records")
    if loss_path.exists():
        drivers["loss_drivers"] = pd.read_csv(loss_path).to_dict("records")
    return drivers


# =============================================================================
# Segmentation Functions
# =============================================================================

def identify_winning_attributes(findings: dict) -> dict:
    """Identify attributes with above-average win rates per dimension."""
    winning_attrs = {}
    for dimension, df in findings.items():
        if "win_rate" not in df.columns or "total_deals" not in df.columns:
            continue

        qualified = df[df["total_deals"] >= MIN_SAMPLE_SIZE]
        if qualified.empty:
            continue

        overall_win_rate = qualified["wins"].sum() / qualified["total_deals"].sum() * 100

        winners = qualified[qualified["win_rate"] > overall_win_rate]
        losers = qualified[qualified["win_rate"] <= overall_win_rate * 0.7]

        winning_attrs[dimension] = {
            "overall_win_rate": round(overall_win_rate, 1),
            "winning_values": winners.index.tolist(),
            "winning_rates": winners["win_rate"].to_dict(),
            "sample_sizes": winners["total_deals"].to_dict(),
            "losing_values": losers.index.tolist(),
            "losing_rates": losers["win_rate"].to_dict(),
        }
        print(f"\n{dimension}: Overall win rate = {overall_win_rate:.1f}%")
        print(f"  Above-average: {winners.index.tolist()}")
        if not losers.empty:
            print(f"  Below threshold: {losers.index.tolist()}")

    return winning_attrs


def build_segment_definitions(winning_attrs: dict, deals: pd.DataFrame) -> list[dict]:
    """
    Define named segments based on winning attribute patterns.

    Creates 3-5 segments by clustering winning attribute combinations.
    """
    segments = []

    # Segment by industry clusters
    if "industry" in winning_attrs:
        top_industries = winning_attrs["industry"]["winning_values"]
        low_industries = winning_attrs["industry"]["losing_values"]

        if top_industries:
            segments.append({
                "name": "Core Verticals",
                "description": "Industries with proven above-average win rates",
                "industries": top_industries,
                "win_rate_range": f"{min(winning_attrs['industry']['winning_rates'].values()):.0f}%–{max(winning_attrs['industry']['winning_rates'].values()):.0f}%",
                "signal_strength": "Strong",
            })

        if low_industries:
            segments.append({
                "name": "Emerging Verticals",
                "description": "Industries with below-threshold win rates — monitor or deprioritize",
                "industries": low_industries,
                "win_rate_range": f"{min(winning_attrs['industry']['losing_rates'].values()):.0f}%–{max(winning_attrs['industry']['losing_rates'].values()):.0f}%",
                "signal_strength": "Weak",
            })

    # Segment by company size
    if "company_size_band" in winning_attrs:
        top_sizes = winning_attrs["company_size_band"]["winning_values"]
        if top_sizes:
            segments.append({
                "name": "Sweet Spot Company Size",
                "description": "Company size bands with highest win rates",
                "size_bands": top_sizes,
                "win_rate_range": f"{min(winning_attrs['company_size_band']['winning_rates'].values()):.0f}%–{max(winning_attrs['company_size_band']['winning_rates'].values()):.0f}%",
                "signal_strength": "Strong",
            })

    # Segment by deal source
    if "deal_source" in winning_attrs:
        top_sources = winning_attrs["deal_source"]["winning_values"]
        if top_sources:
            segments.append({
                "name": "High-Converting Channels",
                "description": "Acquisition channels with above-average conversion",
                "sources": top_sources,
                "win_rate_range": f"{min(winning_attrs['deal_source']['winning_rates'].values()):.0f}%–{max(winning_attrs['deal_source']['winning_rates'].values()):.0f}%",
                "signal_strength": "Moderate",
            })

    print(f"\n=== Defined {len(segments)} Segments ===")
    for seg in segments:
        print(f"  {seg['name']}: {seg['description']}")

    seg_df = pd.DataFrame(segments)
    seg_df.to_csv(OUTPUT_DIR / "segment_definitions.csv", index=False)

    return segments


def build_tiering_logic(winning_attrs: dict, drivers: dict) -> dict:
    """
    Define tiering rules based on winning attribute combinations.

    Tier 1: Matches 3+ winning attributes AND no disqualifiers
    Tier 2: Matches 2 winning attributes OR 1 with strong signal
    Tier 3: Matches 1 winning attribute OR emerging/untested
    """
    # Collect all winning values per dimension
    win_criteria = {}
    disqualifiers = {}

    for dimension, data in winning_attrs.items():
        win_criteria[dimension] = data["winning_values"]
        disqualifiers[dimension] = data["losing_values"]

    tiering = {
        "Tier 1": {
            "description": "Highest-probability opportunities",
            "criteria": "Matches 3+ winning attributes with no disqualifiers",
            "action": "Pursue actively — prioritize for outbound and campaigns",
            "win_criteria": {dim: vals for dim, vals in win_criteria.items()},
            "min_matches": 3,
            "disqualifiers": disqualifiers,
        },
        "Tier 2": {
            "description": "Good fit with partial signal match",
            "criteria": "Matches 2 winning attributes OR 1 with strong win rate signal",
            "action": "Pursue selectively — include in campaigns, monitor engagement",
            "min_matches": 2,
        },
        "Tier 3": {
            "description": "Exploratory opportunities",
            "criteria": "Matches 1 winning attribute OR emerging segment",
            "action": "Monitor — nurture passively, revisit quarterly",
            "min_matches": 1,
        },
    }

    # Save tiering logic
    tier_rows = []
    for tier, details in tiering.items():
        tier_rows.append({
            "tier": tier,
            "description": details["description"],
            "criteria": details["criteria"],
            "action": details["action"],
            "min_matches": details.get("min_matches", 0),
        })

    pd.DataFrame(tier_rows).to_csv(OUTPUT_DIR / "tiering_logic.csv", index=False)

    # Save scoring weights as JSON for D3
    scoring_weights = {}
    for dimension, data in winning_attrs.items():
        dim_weights = {}
        overall_wr = data["overall_win_rate"]
        for value in data["winning_values"]:
            wr = data["winning_rates"][value]
            # Weight by how much above average (normalized 0-100)
            dim_weights[value] = round(min((wr - overall_wr) / overall_wr * 100, 100), 1)
        for value in data["losing_values"]:
            dim_weights[value] = 0
        scoring_weights[dimension] = dim_weights

    with open(OUTPUT_DIR / "scoring_weights.json", "w") as f:
        json.dump(scoring_weights, f, indent=2)

    print("\nTiering logic and scoring weights saved.")
    return tiering


def build_icp_profile(winning_attrs: dict, deals: pd.DataFrame, drivers: dict) -> dict:
    """Build the Ideal Customer Profile from winning patterns."""
    won = deals[deals["deal_stage"] == "Closed Won"]

    icp = {
        "firmographics": {},
        "buyer_persona": {},
        "triggers": [],
        "disqualifiers": [],
    }

    # Firmographics
    if "industry" in winning_attrs:
        icp["firmographics"]["target_industries"] = winning_attrs["industry"]["winning_values"]
    if "company_size_band" in winning_attrs:
        icp["firmographics"]["target_size_bands"] = winning_attrs["company_size_band"]["winning_values"]

    # Geography from won deals
    for geo_col in ["state", "city"]:
        if geo_col in won.columns:
            top_geos = won[geo_col].value_counts().head(5).index.tolist()
            icp["firmographics"][f"top_{geo_col}s"] = top_geos

    # Buyer persona
    if "buyer_title" in won.columns:
        title_counts = won["buyer_title"].dropna().value_counts()
        icp["buyer_persona"]["common_titles"] = title_counts.head(5).index.tolist()
        icp["buyer_persona"]["title_distribution"] = title_counts.head(10).to_dict()

    # Triggers (from deal source patterns)
    if "deal_source" in winning_attrs:
        icp["triggers"] = [
            f"Inbound via {src}" for src in winning_attrs["deal_source"]["winning_values"]
        ]

    # Disqualifiers
    for dimension, data in winning_attrs.items():
        for val in data["losing_values"]:
            icp["disqualifiers"].append(f"{dimension}: {val}")

    # Save
    with open(OUTPUT_DIR / "icp_profile.json", "w") as f:
        json.dump(icp, f, indent=2)

    print("\n=== Ideal Customer Profile ===")
    print(f"  Target industries: {icp['firmographics'].get('target_industries', [])}")
    print(f"  Target sizes: {icp['firmographics'].get('target_size_bands', [])}")
    print(f"  Common titles: {icp['buyer_persona'].get('common_titles', [])}")
    print(f"  Disqualifiers: {icp['disqualifiers'][:5]}")

    return icp


def create_segmentation_matrix(segments: list, tiering: dict, winning_attrs: dict) -> pd.DataFrame:
    """Create the segmentation matrix spreadsheet."""
    rows = []

    for seg in segments:
        for tier_name, tier_data in tiering.items():
            rows.append({
                "Segment": seg["name"],
                "Tier": tier_name,
                "Description": seg["description"],
                "Tier Criteria": tier_data["criteria"],
                "Recommended Action": tier_data["action"],
                "Signal Strength": seg.get("signal_strength", ""),
                "Win Rate Range": seg.get("win_rate_range", ""),
            })

    matrix = pd.DataFrame(rows)
    matrix.to_csv(OUTPUT_DIR / "segmentation_matrix.csv", index=False)

    print(f"\nSegmentation matrix: {len(matrix)} rows")
    return matrix


def visualize_segments(winning_attrs: dict, deals: pd.DataFrame) -> None:
    """Create segmentation visualizations."""
    # --- Chart: Win rate heatmap by industry x size ---
    closed = deals[deals["deal_stage"].isin(["Closed Won", "Closed Lost"])].copy()

    if "industry" in closed.columns and "company_size_band" in closed.columns:
        pivot_data = closed.dropna(subset=["industry", "company_size_band"])
        if not pivot_data.empty:
            cross = pivot_data.groupby(["industry", "company_size_band"])["is_won"].agg(
                ["mean", "count"]
            ).reset_index()
            cross = cross[cross["count"] >= MIN_SAMPLE_SIZE]

            if not cross.empty:
                heatmap_data = cross.pivot_table(
                    index="industry", columns="company_size_band",
                    values="mean", aggfunc="first"
                ) * 100

                if not heatmap_data.empty and heatmap_data.shape[0] >= 2:
                    fig, ax = plt.subplots(figsize=(14, max(8, len(heatmap_data) * 0.7)))
                    sns_heatmap = plt.pcolormesh(
                        heatmap_data.values, cmap="RdYlGn", vmin=0, vmax=100
                    )
                    # Use seaborn for cleaner heatmap
                    plt.close(fig)

                    import seaborn as sns
                    fig, ax = plt.subplots(figsize=(14, max(8, len(heatmap_data) * 0.7)))
                    sns.heatmap(
                        heatmap_data, annot=True, fmt=".0f", cmap="RdYlGn",
                        vmin=0, vmax=100, ax=ax,
                        cbar_kws={"label": "Win Rate (%)"},
                        linewidths=0.5,
                    )
                    format_chart(ax, "Win Rate: Industry x Company Size",
                                 "Company Size", "Industry")
                    save_chart(fig, str(OUTPUT_DIR / "segment_heatmap.png"))

    # --- Chart: Tier distribution ---
    fig, ax = plt.subplots(figsize=(8, 8))
    tier_labels = list(TIER_COLORS.keys())
    tier_values = [len(winning_attrs.get("industry", {}).get("winning_values", [])),
                   2,  # Placeholder for partial matches
                   len(winning_attrs.get("industry", {}).get("losing_values", []))]

    if sum(tier_values) > 0:
        colors = [TIER_COLORS[t] for t in tier_labels]
        ax.pie(tier_values, labels=tier_labels, colors=colors,
               autopct="%1.0f%%", startangle=90, textprops={"fontsize": 12})
        ax.set_title("Segment Distribution by Tier", fontsize=14, fontweight="bold", pad=20)
        save_chart(fig, str(OUTPUT_DIR / "tier_distribution.png"))
    else:
        plt.close(fig)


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

    deals = load_deals()
    drivers = load_drivers()

    # Identify winning attributes
    winning_attrs = identify_winning_attributes(findings)

    # Build segments
    segments = build_segment_definitions(winning_attrs, deals)

    # Build tiering
    tiering = build_tiering_logic(winning_attrs, drivers)

    # Build ICP
    icp = build_icp_profile(winning_attrs, deals, drivers)

    # Create matrix
    matrix = create_segmentation_matrix(segments, tiering, winning_attrs)

    # Visualize
    visualize_segments(winning_attrs, deals)

    print("\n" + "=" * 60)
    print(f"Segmentation analysis complete. Outputs in {OUTPUT_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    main()
