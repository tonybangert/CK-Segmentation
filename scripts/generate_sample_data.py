"""
Synthetic Data Generator
========================
Generates realistic sample HubSpot data for development and testing.

Usage:
    python scripts/generate_sample_data.py

Outputs to data/raw/ (matching expected HubSpot export format).
These files are gitignored and safe to regenerate.
"""

import sys
from pathlib import Path

import pandas as pd
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

RAW_DIR = PROJECT_ROOT / "data" / "raw"

# Seed for reproducibility
RNG = np.random.default_rng(42)

# =============================================================================
# Configuration — Industry & segment profiles
# =============================================================================

INDUSTRIES = {
    "Technology": {"weight": 0.25, "win_rate": 0.45, "avg_deal": 18000},
    "Healthcare": {"weight": 0.15, "win_rate": 0.38, "avg_deal": 22000},
    "Financial Services": {"weight": 0.12, "win_rate": 0.42, "avg_deal": 25000},
    "Manufacturing": {"weight": 0.10, "win_rate": 0.30, "avg_deal": 15000},
    "Professional Services": {"weight": 0.10, "win_rate": 0.50, "avg_deal": 12000},
    "Retail & E-Commerce": {"weight": 0.08, "win_rate": 0.35, "avg_deal": 10000},
    "Education": {"weight": 0.07, "win_rate": 0.28, "avg_deal": 8000},
    "Real Estate": {"weight": 0.05, "win_rate": 0.33, "avg_deal": 14000},
    "Nonprofit": {"weight": 0.04, "win_rate": 0.25, "avg_deal": 6000},
    "Energy": {"weight": 0.04, "win_rate": 0.40, "avg_deal": 20000},
}

DEAL_STAGES = [
    "Appointment Scheduled",
    "Qualified to Buy",
    "Presentation Scheduled",
    "Decision Maker Bought-In",
    "Contract Sent",
    "Closed Won",
    "Closed Lost",
]

DEAL_SOURCES = [
    "Organic Search",
    "Paid Search",
    "Direct Traffic",
    "Referral",
    "Social Media",
    "Email Marketing",
    "Events",
    "Partner",
]

SOURCE_WIN_RATES = {
    "Referral": 0.55,
    "Partner": 0.50,
    "Events": 0.42,
    "Organic Search": 0.38,
    "Email Marketing": 0.35,
    "Direct Traffic": 0.33,
    "Paid Search": 0.30,
    "Social Media": 0.25,
}

DEAL_OWNERS = [
    "Sarah Chen",
    "Mike Johnson",
    "Emily Rodriguez",
    "David Park",
    "Lisa Thompson",
]

BUYER_TITLES = [
    "VP of Marketing",
    "Marketing Director",
    "CMO",
    "Head of Growth",
    "Marketing Manager",
    "Director of Digital Marketing",
    "CEO",
    "COO",
    "Director of Business Development",
    "Head of Demand Gen",
]

LOSS_REASONS = [
    "Budget constraints",
    "Went with competitor",
    "No decision / went dark",
    "Timing not right",
    "Internal restructuring",
    "Scope mismatch",
    "Champion left company",
]

COMPANY_NAMES = [
    "Apex Digital", "Brightwave Solutions", "CoreVista Technologies",
    "DataPulse Inc", "Elevate Partners", "FusionPoint Group",
    "GreenPath Analytics", "Harbor Systems", "Innovate Labs",
    "Keystone Dynamics", "Luminary Health", "MeridianTech",
    "NovaStar Capital", "Oakridge Manufacturing", "Pinnacle Group",
    "Quantum Services", "Radiant Energy", "Silverline Education",
    "TrueNorth Consulting", "Unified Commerce", "Vantage Real Estate",
    "WaveForm Media", "Xenith Financial", "Yield Analytics",
    "Zenith Partners", "AccelPoint", "BlueSky Ventures",
    "ClearView Health", "DynaCore Systems", "Embark Solutions",
    "Frontier Digital", "GlobalReach Corp", "Highline Services",
    "InsightForge", "JetStream Technologies", "KineticGrowth",
    "Lighthouse Financial", "Momentum Labs", "Northstar Manufacturing",
    "Optima Group", "PrimeEdge", "QualityFirst Health",
    "Resolute Partners", "SummitView", "TechVantage",
    "Uplift Education", "Velocity Digital", "Westfield Retail",
    "XcelRate", "Yellowstone Energy",
]

CITIES = [
    ("Austin", "TX"), ("San Francisco", "CA"), ("New York", "NY"),
    ("Chicago", "IL"), ("Denver", "CO"), ("Seattle", "WA"),
    ("Boston", "MA"), ("Atlanta", "GA"), ("Miami", "FL"),
    ("Nashville", "TN"), ("Portland", "OR"), ("Dallas", "TX"),
    ("Charlotte", "NC"), ("Phoenix", "AZ"), ("Minneapolis", "MN"),
]

FIRST_NAMES = [
    "James", "Mary", "Robert", "Patricia", "John", "Jennifer",
    "Michael", "Linda", "David", "Elizabeth", "William", "Barbara",
    "Richard", "Susan", "Joseph", "Jessica", "Thomas", "Sarah",
    "Christopher", "Karen", "Daniel", "Lisa", "Matthew", "Nancy",
    "Andrew", "Betty", "Mark", "Margaret", "Steven", "Sandra",
]

LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia",
    "Miller", "Davis", "Rodriguez", "Martinez", "Anderson", "Taylor",
    "Thomas", "Hernandez", "Moore", "Martin", "Jackson", "Thompson",
    "White", "Lopez", "Lee", "Gonzalez", "Harris", "Clark",
    "Lewis", "Robinson", "Walker", "Perez", "Hall", "Young",
]


# =============================================================================
# Generator Functions
# =============================================================================

def generate_companies(n: int = 120) -> pd.DataFrame:
    """Generate a synthetic companies dataset."""
    industries = list(INDUSTRIES.keys())
    industry_weights = [INDUSTRIES[i]["weight"] for i in industries]

    # Extend company names if needed
    names = COMPANY_NAMES.copy()
    while len(names) < n:
        suffix = len(names) // len(COMPANY_NAMES) + 1
        names.extend([f"{name} {suffix}" for name in COMPANY_NAMES])

    records = []
    for i in range(n):
        industry = RNG.choice(industries, p=industry_weights)
        city, state = CITIES[RNG.integers(len(CITIES))]
        employee_count = int(RNG.choice([
            RNG.integers(5, 15),
            RNG.integers(15, 80),
            RNG.integers(80, 300),
            RNG.integers(300, 1500),
            RNG.integers(1500, 8000),
        ], p=[0.15, 0.25, 0.30, 0.20, 0.10]))

        revenue_multiplier = RNG.uniform(80000, 200000)
        annual_revenue = int(employee_count * revenue_multiplier)

        records.append({
            "name": names[i],
            "domain": names[i].lower().replace(" ", "").replace("&", "") + ".com",
            "industry": industry,
            "numberofemployees": employee_count if RNG.random() > 0.08 else np.nan,
            "annualrevenue": annual_revenue if RNG.random() > 0.25 else np.nan,
            "city": city,
            "state": state,
            "country": "United States",
            "lifecyclestage": RNG.choice(
                ["lead", "marketingqualifiedlead", "salesqualifiedlead", "opportunity", "customer"],
                p=[0.20, 0.15, 0.20, 0.25, 0.20],
            ),
            "hs_analytics_source": RNG.choice(DEAL_SOURCES),
        })

    df = pd.DataFrame(records)
    # Add some nulls for realism
    null_indices = RNG.choice(len(df), size=int(n * 0.05), replace=False)
    df.loc[null_indices, "industry"] = np.nan

    return df


def generate_deals(companies: pd.DataFrame, n: int = 250) -> pd.DataFrame:
    """Generate a synthetic deals dataset linked to companies."""
    records = []
    start_date = pd.Timestamp("2024-03-01")
    end_date = pd.Timestamp("2026-02-15")
    date_range_days = (end_date - start_date).days

    for i in range(n):
        company_idx = RNG.integers(len(companies))
        company = companies.iloc[company_idx]
        industry = company.get("industry", "Technology")
        if pd.isna(industry):
            industry = "Technology"

        industry_profile = INDUSTRIES.get(industry, INDUSTRIES["Technology"])

        # Deal source with weighted win rate influence
        source = RNG.choice(DEAL_SOURCES)
        source_win_boost = SOURCE_WIN_RATES.get(source, 0.35) - 0.35

        # Calculate effective win rate
        base_win_rate = industry_profile["win_rate"]
        effective_win_rate = np.clip(base_win_rate + source_win_boost, 0.10, 0.70)

        # Create date (spread across 24-month window)
        created_date = start_date + pd.Timedelta(days=int(RNG.integers(0, date_range_days)))

        # Determine deal outcome
        is_closed = RNG.random() < 0.75  # 75% of deals are closed
        if is_closed:
            is_won = RNG.random() < effective_win_rate
            deal_stage = "Closed Won" if is_won else "Closed Lost"
            cycle_days = int(RNG.lognormal(mean=3.5, sigma=0.7))
            cycle_days = min(cycle_days, 365)
            close_date = created_date + pd.Timedelta(days=cycle_days)
        else:
            # Open deal — randomly in a stage
            deal_stage = RNG.choice(DEAL_STAGES[:5])
            close_date = pd.NaT

        # Deal amount
        base_amount = industry_profile["avg_deal"]
        deal_amount = max(1000, int(RNG.lognormal(
            mean=np.log(base_amount), sigma=0.5
        )))
        # Round to nearest 500
        deal_amount = round(deal_amount / 500) * 500

        # Loss reason
        loss_reason = RNG.choice(LOSS_REASONS) if deal_stage == "Closed Lost" else np.nan

        # Owner
        owner = RNG.choice(DEAL_OWNERS)

        # Buyer title
        buyer_title = RNG.choice(BUYER_TITLES) if RNG.random() > 0.15 else np.nan

        records.append({
            "dealname": f"{company['name']} - {RNG.choice(['Website Redesign', 'SEO Campaign', 'Content Strategy', 'Paid Media', 'Brand Strategy', 'Marketing Automation', 'Social Media Management', 'Lead Gen Program'])}",
            "dealstage": deal_stage,
            "pipeline": "Sales Pipeline",
            "amount": deal_amount if RNG.random() > 0.05 else np.nan,
            "createdate": created_date.strftime("%Y-%m-%d"),
            "closedate": close_date.strftime("%Y-%m-%d") if pd.notna(close_date) else np.nan,
            "hubspot_owner_id": owner,
            "hs_analytics_source": source,
            "closed_lost_reason": loss_reason,
            "industry": industry,
            "company_size_band": None,  # Will be computed in cleaning
            "employee_count": company.get("numberofemployees"),
            "buyer_title": buyer_title,
        })

    df = pd.DataFrame(records)

    # Add a few test deals to verify cleaning removes them
    test_deals = pd.DataFrame([
        {"dealname": "Test Deal - Delete Me", "dealstage": "Closed Won", "amount": 0,
         "createdate": "2025-01-15", "pipeline": "Sales Pipeline"},
        {"dealname": "Demo Internal", "dealstage": "Closed Won", "amount": 5000,
         "createdate": "2025-06-01", "pipeline": "Sales Pipeline"},
    ])
    df = pd.concat([df, test_deals], ignore_index=True)

    return df


def generate_contacts(companies: pd.DataFrame, n: int = 300) -> pd.DataFrame:
    """Generate synthetic contacts linked to companies."""
    records = []
    for i in range(n):
        company_idx = RNG.integers(len(companies))
        company = companies.iloc[company_idx]
        first = RNG.choice(FIRST_NAMES)
        last = RNG.choice(LAST_NAMES)
        domain = company.get("domain", "example.com")

        records.append({
            "firstname": first,
            "lastname": last,
            "jobtitle": RNG.choice(BUYER_TITLES + [
                "Account Executive", "Sales Manager", "Operations Director",
                "Product Manager", "CTO", "CFO",
            ]) if RNG.random() > 0.10 else np.nan,
            "email": f"{first.lower()}.{last.lower()}@{domain}",
            "associatedcompanyid": company_idx,
            "lifecyclestage": RNG.choice(
                ["subscriber", "lead", "marketingqualifiedlead",
                 "salesqualifiedlead", "opportunity", "customer"],
            ),
            "hs_analytics_source": RNG.choice(DEAL_SOURCES),
        })

    return pd.DataFrame(records)


# =============================================================================
# Main
# =============================================================================

def main():
    """Generate all sample data files."""
    print("=" * 60)
    print("Synthetic Data Generator")
    print("=" * 60)

    RAW_DIR.mkdir(parents=True, exist_ok=True)

    # Generate companies first (deals and contacts reference them)
    print("\nGenerating companies...")
    companies = generate_companies(n=120)
    companies.to_csv(RAW_DIR / "companies_export.csv", index=False)
    print(f"  Saved {len(companies)} companies to {RAW_DIR / 'companies_export.csv'}")

    print("\nGenerating deals...")
    deals = generate_deals(companies, n=250)
    deals.to_csv(RAW_DIR / "deals_export.csv", index=False)
    print(f"  Saved {len(deals)} deals to {RAW_DIR / 'deals_export.csv'}")

    print("\nGenerating contacts...")
    contacts = generate_contacts(companies, n=300)
    contacts.to_csv(RAW_DIR / "contacts_export.csv", index=False)
    print(f"  Saved {len(contacts)} contacts to {RAW_DIR / 'contacts_export.csv'}")

    print("\n" + "=" * 60)
    print("Sample data generation complete.")
    print(f"  Output: {RAW_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    main()
