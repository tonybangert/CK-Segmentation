"""
Account Scoring & Prioritization Pipeline
==========================================
Deliverable 3: Prioritized Target Account Lists

Reads segmentation criteria from D2 and scores all accounts
to produce ranked, tiered target lists.

Usage:
    python analysis/scoring/run.py

Outputs:
    - analysis/scoring/outputs/ (scored accounts, summary stats)
    - deliverables/03-target-account-lists/ (final client-ready spreadsheet)
"""

import json
import sys
from pathlib import Path

import pandas as pd
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from templates.chart_config import COLORS, TIER_COLORS

# =============================================================================
# Configuration
# =============================================================================

DATA_DIR = PROJECT_ROOT / "data" / "processed"
SEGMENTATION_DIR = PROJECT_ROOT / "analysis" / "segmentation" / "outputs"
OUTPUT_DIR = Path(__file__).parent / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

DELIVERABLE_DIR = PROJECT_ROOT / "deliverables" / "03-target-account-lists"

# Fields used for confidence calculation
REQUIRED_FIELDS = ["industry", "employee_count", "company_size_band", "annual_revenue", "city"]

# Tier score thresholds
TIER_1_THRESHOLD = 70
TIER_2_THRESHOLD = 40


# =============================================================================
# Data Loading
# =============================================================================

def load_companies() -> pd.DataFrame:
    """Load the cleaned companies dataset."""
    filepath = DATA_DIR / "companies_clean.csv"
    if not filepath.exists():
        raise FileNotFoundError(f"Cleaned companies file not found: {filepath}")
    return pd.read_csv(filepath)


def load_deals() -> pd.DataFrame:
    """Load the cleaned deals dataset for enrichment."""
    filepath = DATA_DIR / "deals_clean.csv"
    if not filepath.exists():
        return pd.DataFrame()
    return pd.read_csv(filepath, parse_dates=["created_date", "close_date"])


def load_tiering_logic() -> pd.DataFrame:
    """Load tiering criteria from D2."""
    filepath = SEGMENTATION_DIR / "tiering_logic.csv"
    if not filepath.exists():
        raise FileNotFoundError(
            f"Tiering logic not found: {filepath}. Run segmentation pipeline first."
        )
    return pd.read_csv(filepath)


def load_scoring_weights() -> dict:
    """Load scoring weights from D2."""
    filepath = SEGMENTATION_DIR / "scoring_weights.json"
    if not filepath.exists():
        raise FileNotFoundError(
            f"Scoring weights not found: {filepath}. Run segmentation pipeline first."
        )
    with open(filepath) as f:
        return json.load(f)


def load_icp_profile() -> dict:
    """Load ICP profile from D2."""
    filepath = SEGMENTATION_DIR / "icp_profile.json"
    if not filepath.exists():
        return {}
    with open(filepath) as f:
        return json.load(f)


# =============================================================================
# Scoring Functions
# =============================================================================

def calculate_fit_score(row: pd.Series, scoring_weights: dict) -> float:
    """
    Calculate composite fit score for a single account.

    Scores each dimension based on D2 weights, normalizes to 0-100.
    """
    score = 0
    max_possible = 0
    dimensions_scored = 0

    for dimension, value_scores in scoring_weights.items():
        if not value_scores:
            continue

        max_dim_score = max(value_scores.values()) if value_scores else 0
        max_possible += max_dim_score

        if dimension in row.index and pd.notna(row[dimension]):
            dim_value = str(row[dimension])
            dim_score = value_scores.get(dim_value, 0)
            score += dim_score
            if dim_score > 0:
                dimensions_scored += 1

    if max_possible == 0:
        return 0

    # Normalize to 0-100
    normalized = score / max_possible * 100

    # Bonus for matching multiple dimensions (rewards breadth of fit)
    dimension_bonus = min(dimensions_scored * 5, 15)
    final_score = min(normalized + dimension_bonus, 100)

    return round(final_score, 1)


def assign_tier(score: float) -> str:
    """Assign tier based on composite fit score."""
    if score >= TIER_1_THRESHOLD:
        return "Tier 1"
    elif score >= TIER_2_THRESHOLD:
        return "Tier 2"
    else:
        return "Tier 3"


def calculate_confidence(row: pd.Series, required_fields: list[str]) -> str:
    """
    Calculate confidence indicator based on data completeness.

    High: All required fields populated
    Medium: 1-2 fields missing
    Low: 3+ fields missing
    """
    missing = sum(1 for field in required_fields
                  if field not in row.index or pd.isna(row.get(field)))
    if missing == 0:
        return "High"
    elif missing <= 2:
        return "Medium"
    else:
        return "Low"


def generate_rationale(row: pd.Series, scoring_weights: dict, icp: dict) -> str:
    """Generate human-readable rationale for why an account is prioritized."""
    reasons = []

    for dimension, value_scores in scoring_weights.items():
        if dimension in row.index and pd.notna(row[dimension]):
            val = str(row[dimension])
            if val in value_scores and value_scores[val] > 0:
                reasons.append(f"{dimension.replace('_', ' ').title()}: {val}")

    # Check ICP match
    if icp:
        firmographics = icp.get("firmographics", {})
        target_industries = firmographics.get("target_industries", [])
        if "industry" in row.index and row.get("industry") in target_industries:
            if "Industry" not in str(reasons):
                reasons.append(f"ICP industry match")

    if not reasons:
        return "Limited data — manual review recommended"
    return "; ".join(reasons)


def enrich_with_deal_history(companies: pd.DataFrame, deals: pd.DataFrame) -> pd.DataFrame:
    """Add deal history metrics to company records."""
    if deals.empty:
        return companies

    # Match deals to companies by industry (since we don't have company IDs in synthetic data)
    # In production, this would join on company_id
    deal_stats = deals.groupby("industry").agg(
        past_deals=("deal_name", "size"),
        past_wins=("is_won", "sum"),
        avg_deal_value=("deal_amount", "mean"),
        last_deal_date=("created_date", "max"),
    ).reset_index()

    if "industry" in companies.columns:
        companies = companies.merge(deal_stats, on="industry", how="left")

    return companies


# =============================================================================
# Output Generation
# =============================================================================

def generate_target_list(df: pd.DataFrame) -> pd.DataFrame:
    """Format the scored accounts into a client-ready target list."""
    output_columns = [
        "company_name",
        "domain",
        "industry",
        "employee_count",
        "company_size_band",
        "city",
        "state",
        "tier",
        "fit_score",
        "rationale",
        "confidence",
    ]

    # Use only columns that exist
    available_cols = [col for col in output_columns if col in df.columns]
    output = df[available_cols].sort_values(
        ["tier", "fit_score"], ascending=[True, False]
    )

    return output


def export_to_excel(target_list: pd.DataFrame, output_path: Path) -> None:
    """Export the target list to a formatted Excel spreadsheet."""
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        # Main target list
        target_list.to_excel(writer, sheet_name="Target Accounts", index=False)

        # Summary sheet
        summary_data = []
        for tier in ["Tier 1", "Tier 2", "Tier 3"]:
            tier_data = target_list[target_list["tier"] == tier]
            summary_data.append({
                "Tier": tier,
                "Account Count": len(tier_data),
                "Avg Fit Score": tier_data["fit_score"].mean() if not tier_data.empty else 0,
                "High Confidence": len(tier_data[tier_data["confidence"] == "High"]) if "confidence" in tier_data.columns else 0,
                "Medium Confidence": len(tier_data[tier_data["confidence"] == "Medium"]) if "confidence" in tier_data.columns else 0,
                "Low Confidence": len(tier_data[tier_data["confidence"] == "Low"]) if "confidence" in tier_data.columns else 0,
            })

        pd.DataFrame(summary_data).to_excel(writer, sheet_name="Summary", index=False)

        # Format the workbook
        wb = writer.book

        # Style the Target Accounts sheet
        ws = wb["Target Accounts"]
        header_font = Font(bold=True, color="FFFFFF", size=11)
        header_fill = PatternFill(start_color="2563EB", end_color="2563EB", fill_type="solid")
        thin_border = Border(
            bottom=Side(style="thin", color="E5E7EB"),
        )

        for col_idx in range(1, ws.max_column + 1):
            cell = ws.cell(row=1, column=col_idx)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center")

        # Tier color coding
        tier_fills = {
            "Tier 1": PatternFill(start_color="D1FAE5", end_color="D1FAE5", fill_type="solid"),
            "Tier 2": PatternFill(start_color="DBEAFE", end_color="DBEAFE", fill_type="solid"),
            "Tier 3": PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid"),
        }

        tier_col = None
        for col_idx in range(1, ws.max_column + 1):
            if ws.cell(row=1, column=col_idx).value == "tier":
                tier_col = col_idx
                break

        if tier_col:
            for row_idx in range(2, ws.max_row + 1):
                tier_value = ws.cell(row=row_idx, column=tier_col).value
                if tier_value in tier_fills:
                    for col_idx in range(1, ws.max_column + 1):
                        ws.cell(row=row_idx, column=col_idx).fill = tier_fills[tier_value]
                        ws.cell(row=row_idx, column=col_idx).border = thin_border

        # Auto-size columns
        for col_idx in range(1, ws.max_column + 1):
            max_length = max(
                len(str(ws.cell(row=row_idx, column=col_idx).value or ""))
                for row_idx in range(1, min(ws.max_row + 1, 50))
            )
            ws.column_dimensions[get_column_letter(col_idx)].width = min(max_length + 4, 40)

        # Style Summary sheet
        ws_summary = wb["Summary"]
        for col_idx in range(1, ws_summary.max_column + 1):
            cell = ws_summary.cell(row=1, column=col_idx)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center")

    print(f"Excel file saved: {output_path}")


def generate_scoring_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Generate summary statistics for the scored accounts."""
    summary_rows = []
    for tier in ["Tier 1", "Tier 2", "Tier 3"]:
        tier_data = df[df["tier"] == tier]
        if tier_data.empty:
            continue
        summary_rows.append({
            "tier": tier,
            "count": len(tier_data),
            "avg_fit_score": round(tier_data["fit_score"].mean(), 1),
            "min_fit_score": tier_data["fit_score"].min(),
            "max_fit_score": tier_data["fit_score"].max(),
            "pct_high_confidence": round(
                len(tier_data[tier_data["confidence"] == "High"]) / len(tier_data) * 100, 1
            ) if "confidence" in tier_data.columns else 0,
        })

    summary = pd.DataFrame(summary_rows)
    summary.to_csv(OUTPUT_DIR / "scoring_summary.csv", index=False)

    print("\n=== Scoring Summary ===")
    print(summary.to_string(index=False))
    return summary


# =============================================================================
# Main Pipeline
# =============================================================================

def main():
    """Run the account scoring pipeline."""
    print("=" * 60)
    print("Account Scoring & Prioritization Pipeline")
    print("=" * 60)

    # Load inputs
    companies = load_companies()
    deals = load_deals()
    scoring_weights = load_scoring_weights()
    icp = load_icp_profile()

    print(f"\nLoaded {len(companies)} companies")
    print(f"Loaded {len(deals)} deals for enrichment")
    print(f"Scoring dimensions: {list(scoring_weights.keys())}")

    # Enrich companies with deal history
    companies = enrich_with_deal_history(companies, deals)

    # Score each account
    print("\nScoring accounts...")
    companies["fit_score"] = companies.apply(
        lambda row: calculate_fit_score(row, scoring_weights), axis=1
    )
    companies["tier"] = companies["fit_score"].apply(assign_tier)
    companies["confidence"] = companies.apply(
        lambda row: calculate_confidence(row, REQUIRED_FIELDS), axis=1
    )
    companies["rationale"] = companies.apply(
        lambda row: generate_rationale(row, scoring_weights, icp), axis=1
    )

    # Generate outputs
    target_list = generate_target_list(companies)
    target_list.to_csv(OUTPUT_DIR / "scored_accounts.csv", index=False)
    print(f"\nScored {len(target_list)} accounts")

    # Summary
    generate_scoring_summary(target_list)

    # Excel export to deliverables
    excel_path = DELIVERABLE_DIR / "CK_Target_Account_List.xlsx"
    export_to_excel(target_list, excel_path)

    # Also save CSV in deliverables
    target_list.to_csv(DELIVERABLE_DIR / "CK_Target_Account_List.csv", index=False)

    print("\n" + "=" * 60)
    print(f"Scoring complete.")
    print(f"  Analysis outputs: {OUTPUT_DIR}")
    print(f"  Deliverable:      {DELIVERABLE_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    main()
