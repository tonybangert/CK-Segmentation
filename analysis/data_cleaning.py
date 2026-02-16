"""
Data Cleaning Pipeline
======================
Transforms raw HubSpot exports into analysis-ready datasets.

Reads from: data/raw/
Writes to:  data/processed/

Usage:
    python analysis/data_cleaning.py

This pipeline is idempotent — safe to re-run at any time.
"""

import sys
from pathlib import Path

import pandas as pd
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# =============================================================================
# Configuration
# =============================================================================

RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

# Company size bands (from data-dictionary.md)
SIZE_BANDS = [
    (1, 10, "Micro"),
    (11, 50, "Small"),
    (51, 200, "Mid-Market"),
    (201, 1000, "Upper Mid-Market"),
    (1001, 5000, "Enterprise"),
    (5001, float("inf"), "Large Enterprise"),
]

# Known test/dummy deal patterns to exclude
TEST_DEAL_PATTERNS = [
    r"(?i)^test\b",
    r"(?i)^demo\b",
    r"(?i)^dummy\b",
    r"(?i)^sample\b",
    r"(?i)^internal\b",
]


# =============================================================================
# Deals Cleaning
# =============================================================================

def clean_deals(raw_path: Path | None = None) -> pd.DataFrame:
    """
    Clean and normalize the raw deals export.

    Steps:
        1. Load raw CSV
        2. Rename columns to analysis field names
        3. Remove test/dummy deals
        4. Parse and validate dates
        5. Clean deal amounts
        6. Normalize deal stages
        7. Calculate derived fields
    """
    if raw_path is None:
        raw_path = RAW_DIR / "deals_export.csv"

    if not raw_path.exists():
        raise FileNotFoundError(f"Raw deals file not found: {raw_path}")

    print(f"Loading raw deals from {raw_path}")
    df = pd.read_csv(raw_path)
    initial_count = len(df)
    print(f"  Loaded {initial_count} raw deals")

    # --- Column mapping ---
    column_map = _build_column_map(df, {
        "dealname": "deal_name",
        "deal_name": "deal_name",
        "dealstage": "deal_stage",
        "deal_stage": "deal_stage",
        "pipeline": "pipeline",
        "amount": "deal_amount",
        "deal_amount": "deal_amount",
        "createdate": "created_date",
        "created_date": "created_date",
        "closedate": "close_date",
        "close_date": "close_date",
        "hubspot_owner_id": "deal_owner",
        "deal_owner": "deal_owner",
        "hs_analytics_source": "deal_source",
        "deal_source": "deal_source",
        "closed_lost_reason": "loss_reason",
        "loss_reason": "loss_reason",
        "closed_won_reason": "win_reason",
        "win_reason": "win_reason",
        "industry": "industry",
        "vertical": "industry",
        "company_size_band": "company_size_band",
        "numberofemployees": "employee_count",
        "employee_count": "employee_count",
        "buyer_title": "buyer_title",
        "jobtitle": "buyer_title",
    })
    df = df.rename(columns=column_map)

    # --- Remove test deals ---
    if "deal_name" in df.columns:
        mask = pd.Series(False, index=df.index)
        for pattern in TEST_DEAL_PATTERNS:
            mask |= df["deal_name"].astype(str).str.contains(pattern, regex=True, na=False)
        removed = mask.sum()
        df = df[~mask].copy()
        if removed > 0:
            print(f"  Removed {removed} test/dummy deals")

    # --- Parse dates ---
    for col in ["created_date", "close_date"]:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")

    # --- Clean deal amounts ---
    if "deal_amount" in df.columns:
        df["deal_amount"] = pd.to_numeric(df["deal_amount"], errors="coerce")
        # Remove $0 won deals (likely test data)
        zero_won = (
            (df.get("deal_stage") == "Closed Won") &
            (df["deal_amount"].fillna(1) == 0)
        )
        if zero_won.any():
            df = df[~zero_won].copy()
            print(f"  Removed {zero_won.sum()} $0 Closed Won deals")

    # --- Normalize deal stages ---
    if "deal_stage" in df.columns:
        df["deal_stage"] = df["deal_stage"].astype(str).str.strip()

    # --- Company size banding ---
    if "employee_count" in df.columns:
        df["company_size_band"] = df["employee_count"].apply(_assign_size_band)

    # --- Calculate derived fields ---
    if "created_date" in df.columns and "close_date" in df.columns:
        df["cycle_days"] = (df["close_date"] - df["created_date"]).dt.days

    # --- Calculate is_won flag ---
    if "deal_stage" in df.columns:
        df["is_won"] = (df["deal_stage"] == "Closed Won").astype(int)
        df["is_closed"] = df["deal_stage"].isin(["Closed Won", "Closed Lost"]).astype(int)

    final_count = len(df)
    print(f"  Final dataset: {final_count} deals ({initial_count - final_count} removed)")

    # --- Save ---
    output_path = PROCESSED_DIR / "deals_clean.csv"
    df.to_csv(output_path, index=False)
    print(f"  Saved to {output_path}")

    # --- Data quality report ---
    _print_quality_report(df, "Deals")

    return df


# =============================================================================
# Companies Cleaning
# =============================================================================

def clean_companies(raw_path: Path | None = None) -> pd.DataFrame:
    """
    Clean and normalize the raw companies export.

    Steps:
        1. Load raw CSV
        2. Rename columns
        3. Standardize industry values
        4. Assign company size bands
        5. Deduplicate by domain
    """
    if raw_path is None:
        raw_path = RAW_DIR / "companies_export.csv"

    if not raw_path.exists():
        raise FileNotFoundError(f"Raw companies file not found: {raw_path}")

    print(f"\nLoading raw companies from {raw_path}")
    df = pd.read_csv(raw_path)
    initial_count = len(df)
    print(f"  Loaded {initial_count} raw companies")

    # --- Column mapping ---
    column_map = _build_column_map(df, {
        "name": "company_name",
        "company_name": "company_name",
        "domain": "domain",
        "industry": "industry",
        "numberofemployees": "employee_count",
        "employee_count": "employee_count",
        "annualrevenue": "annual_revenue",
        "annual_revenue": "annual_revenue",
        "city": "city",
        "state": "state",
        "country": "country",
        "lifecyclestage": "lifecycle_stage",
        "lifecycle_stage": "lifecycle_stage",
        "hs_analytics_source": "company_source",
        "company_source": "company_source",
    })
    df = df.rename(columns=column_map)

    # --- Numeric conversions ---
    for col in ["employee_count", "annual_revenue"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # --- Company size banding ---
    if "employee_count" in df.columns:
        df["company_size_band"] = df["employee_count"].apply(_assign_size_band)

    # --- Industry standardization ---
    if "industry" in df.columns:
        df["industry"] = df["industry"].astype(str).str.strip().str.title()
        df.loc[df["industry"].isin(["Nan", "None", ""]), "industry"] = np.nan

    # --- Deduplicate by domain ---
    if "domain" in df.columns:
        before = len(df)
        df = df.drop_duplicates(subset=["domain"], keep="first")
        dupes = before - len(df)
        if dupes > 0:
            print(f"  Removed {dupes} duplicate companies (by domain)")

    final_count = len(df)
    print(f"  Final dataset: {final_count} companies")

    # --- Save ---
    output_path = PROCESSED_DIR / "companies_clean.csv"
    df.to_csv(output_path, index=False)
    print(f"  Saved to {output_path}")

    _print_quality_report(df, "Companies")

    return df


# =============================================================================
# Contacts Cleaning
# =============================================================================

def clean_contacts(raw_path: Path | None = None) -> pd.DataFrame:
    """
    Clean and normalize the raw contacts export.

    Steps:
        1. Load raw CSV
        2. Rename columns
        3. Standardize job titles
        4. Deduplicate by email
    """
    if raw_path is None:
        raw_path = RAW_DIR / "contacts_export.csv"

    if not raw_path.exists():
        raise FileNotFoundError(f"Raw contacts file not found: {raw_path}")

    print(f"\nLoading raw contacts from {raw_path}")
    df = pd.read_csv(raw_path)
    initial_count = len(df)
    print(f"  Loaded {initial_count} raw contacts")

    # --- Column mapping ---
    column_map = _build_column_map(df, {
        "firstname": "first_name",
        "first_name": "first_name",
        "lastname": "last_name",
        "last_name": "last_name",
        "jobtitle": "job_title",
        "job_title": "job_title",
        "email": "email",
        "associatedcompanyid": "company_id",
        "company_id": "company_id",
        "lifecyclestage": "contact_lifecycle",
        "contact_lifecycle": "contact_lifecycle",
        "hs_analytics_source": "contact_source",
        "contact_source": "contact_source",
    })
    df = df.rename(columns=column_map)

    # --- Standardize titles ---
    if "job_title" in df.columns:
        df["job_title"] = df["job_title"].astype(str).str.strip().str.title()
        df.loc[df["job_title"].isin(["Nan", "None", ""]), "job_title"] = np.nan

    # --- Deduplicate by email ---
    if "email" in df.columns:
        before = len(df)
        df = df.drop_duplicates(subset=["email"], keep="first")
        dupes = before - len(df)
        if dupes > 0:
            print(f"  Removed {dupes} duplicate contacts (by email)")

    final_count = len(df)
    print(f"  Final dataset: {final_count} contacts")

    # --- Save ---
    output_path = PROCESSED_DIR / "contacts_clean.csv"
    df.to_csv(output_path, index=False)
    print(f"  Saved to {output_path}")

    _print_quality_report(df, "Contacts")

    return df


# =============================================================================
# Helper Functions
# =============================================================================

def _build_column_map(df: pd.DataFrame, mapping: dict) -> dict:
    """Build a column rename map, only including columns that exist."""
    result = {}
    for raw_col, clean_col in mapping.items():
        if raw_col in df.columns and raw_col != clean_col:
            result[raw_col] = clean_col
    return result


def _assign_size_band(employee_count) -> str | None:
    """Map employee count to standard size band."""
    if pd.isna(employee_count):
        return None
    try:
        count = float(employee_count)
    except (ValueError, TypeError):
        return None
    for low, high, label in SIZE_BANDS:
        if low <= count <= high:
            return label
    return None


def _print_quality_report(df: pd.DataFrame, dataset_name: str) -> None:
    """Print a data quality summary."""
    print(f"\n  --- {dataset_name} Data Quality ---")
    total = len(df)
    for col in df.columns:
        null_count = df[col].isna().sum()
        coverage = ((total - null_count) / total * 100) if total > 0 else 0
        if null_count > 0:
            print(f"    {col}: {coverage:.0f}% populated ({null_count} nulls)")


# =============================================================================
# Main Pipeline
# =============================================================================

def main():
    """Run the full data cleaning pipeline."""
    print("=" * 60)
    print("Data Cleaning Pipeline")
    print("=" * 60)

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    deals = clean_deals()
    companies = clean_companies()
    contacts = clean_contacts()

    print("\n" + "=" * 60)
    print("Data cleaning complete.")
    print(f"  Deals:     {len(deals)} records")
    print(f"  Companies: {len(companies)} records")
    print(f"  Contacts:  {len(contacts)} records")
    print(f"  Output:    {PROCESSED_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    main()
