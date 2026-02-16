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
SEGMENTATION_DIR = PROJECT_ROOT / "analysis" / "segmentation" / "outputs"
OUTPUT_DIR = Path(__file__).parent / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

DELIVERABLE_DIR = PROJECT_ROOT / "deliverables" / "03-target-account-lists"


# =============================================================================
# Data Loading
# =============================================================================

def load_companies() -> pd.DataFrame:
    """Load the cleaned companies dataset."""
    filepath = DATA_DIR / "companies_clean.csv"
    if not filepath.exists():
        raise FileNotFoundError(f"Cleaned companies file not found: {filepath}")
    return pd.read_csv(filepath)


def load_tiering_logic() -> pd.DataFrame:
    """Load tiering criteria from D2."""
    filepath = SEGMENTATION_DIR / "tiering_logic.csv"
    if not filepath.exists():
        raise FileNotFoundError(
            f"Tiering logic not found: {filepath}. Run segmentation pipeline first."
        )
    return pd.read_csv(filepath)


# =============================================================================
# Scoring Functions
# =============================================================================

def calculate_fit_score(row: pd.Series, scoring_weights: dict) -> float:
    """
    Calculate composite fit score for a single account.

    Args:
        row: Account record
        scoring_weights: Dict of {dimension: {value: score}} mappings

    Returns:
        Composite fit score (0-100)
    """
    score = 0
    max_possible = 0

    for dimension, value_scores in scoring_weights.items():
        max_possible += max(value_scores.values()) if value_scores else 0
        if dimension in row.index and pd.notna(row[dimension]):
            score += value_scores.get(row[dimension], 0)

    if max_possible == 0:
        return 0
    return round(score / max_possible * 100, 1)


def assign_tier(score: float) -> str:
    """Assign tier based on composite fit score."""
    if score >= 70:
        return "Tier 1"
    elif score >= 40:
        return "Tier 2"
    else:
        return "Tier 3"


def calculate_confidence(row: pd.Series, required_fields: list) -> str:
    """
    Calculate confidence indicator based on data completeness.

    High: All required fields populated
    Medium: 1-2 fields missing
    Low: 3+ fields missing
    """
    missing = sum(1 for field in required_fields if pd.isna(row.get(field)))
    if missing == 0:
        return "High"
    elif missing <= 2:
        return "Medium"
    else:
        return "Low"


def generate_rationale(row: pd.Series, scoring_weights: dict) -> str:
    """Generate human-readable rationale for why an account is prioritized."""
    reasons = []
    for dimension, value_scores in scoring_weights.items():
        if dimension in row.index and pd.notna(row[dimension]):
            val = row[dimension]
            if val in value_scores and value_scores[val] > 0:
                reasons.append(f"{dimension}: {val}")
    return "; ".join(reasons) if reasons else "Limited data — manual review recommended"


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


# =============================================================================
# Main Pipeline
# =============================================================================

def main():
    """Run the account scoring pipeline."""
    print("=" * 60)
    print("Account Scoring & Prioritization Pipeline")
    print("=" * 60)

    # Placeholder — actual scoring weights come from D2 segmentation
    print("\nThis pipeline requires completed D1 and D2 outputs.")
    print("Scoring weights will be calibrated from segmentation analysis.")
    print(f"\nExpected segmentation outputs in: {SEGMENTATION_DIR}")
    print(f"Final target lists will be saved to: {DELIVERABLE_DIR}")

    print("\n" + "=" * 60)
    print("Pipeline ready — awaiting D2 completion for calibration.")
    print("=" * 60)


if __name__ == "__main__":
    main()
