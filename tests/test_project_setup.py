"""
Project tests — validates structure, imports, and pipeline logic.
"""

import sys
from pathlib import Path

import pandas as pd
import numpy as np
import pytest

# Ensure project root is on path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


# =============================================================================
# Structure Tests
# =============================================================================

class TestProjectStructure:
    """Verify the project directory structure exists."""

    def test_data_directories_exist(self):
        assert (PROJECT_ROOT / "data" / "raw").is_dir()
        assert (PROJECT_ROOT / "data" / "processed").is_dir()
        assert (PROJECT_ROOT / "data" / "interviews").is_dir()

    def test_analysis_directories_exist(self):
        assert (PROJECT_ROOT / "analysis" / "win-loss").is_dir()
        assert (PROJECT_ROOT / "analysis" / "segmentation").is_dir()
        assert (PROJECT_ROOT / "analysis" / "scoring").is_dir()

    def test_deliverable_directories_exist(self):
        for i in range(1, 5):
            deliverable_dirs = list(PROJECT_ROOT.glob(f"deliverables/0{i}-*"))
            assert len(deliverable_dirs) == 1, f"Missing deliverable {i} directory"

    def test_key_docs_exist(self):
        assert (PROJECT_ROOT / "CLAUDE.md").is_file()
        assert (PROJECT_ROOT / "SPEC.md").is_file()
        assert (PROJECT_ROOT / "Plan.md").is_file()
        assert (PROJECT_ROOT / "docs" / "data-dictionary.md").is_file()
        assert (PROJECT_ROOT / "docs" / "methodology.md").is_file()

    def test_requirements_exist(self):
        assert (PROJECT_ROOT / "requirements.txt").is_file()

    def test_analysis_scripts_exist(self):
        assert (PROJECT_ROOT / "analysis" / "data_cleaning.py").is_file()
        assert (PROJECT_ROOT / "analysis" / "win-loss" / "run.py").is_file()
        assert (PROJECT_ROOT / "analysis" / "segmentation" / "run.py").is_file()
        assert (PROJECT_ROOT / "analysis" / "scoring" / "run.py").is_file()
        assert (PROJECT_ROOT / "analysis" / "report_generator.py").is_file()

    def test_scripts_directory_exists(self):
        assert (PROJECT_ROOT / "scripts" / "generate_sample_data.py").is_file()


# =============================================================================
# Chart Config Tests
# =============================================================================

class TestChartConfig:
    """Verify chart configuration imports and works."""

    def test_import_chart_config(self):
        from templates.chart_config import COLORS, TIER_COLORS, apply_style
        assert "primary" in COLORS
        assert "Tier 1" in TIER_COLORS
        apply_style()  # Should not raise

    def test_color_palette_complete(self):
        from templates.chart_config import COLORS, CONFIDENCE_COLORS
        required_colors = ["primary", "secondary", "success", "danger", "warning", "neutral"]
        for color in required_colors:
            assert color in COLORS, f"Missing color: {color}"

        for level in ["high", "medium", "low"]:
            assert level in CONFIDENCE_COLORS, f"Missing confidence color: {level}"

    def test_categorical_palette_length(self):
        from templates.chart_config import CATEGORICAL_PALETTE
        assert len(CATEGORICAL_PALETTE) >= 5, "Categorical palette too short"

    def test_tier_colors_complete(self):
        from templates.chart_config import TIER_COLORS
        for tier in ["Tier 1", "Tier 2", "Tier 3"]:
            assert tier in TIER_COLORS, f"Missing tier color: {tier}"


# =============================================================================
# Data Cleaning Tests
# =============================================================================

class TestDataCleaning:
    """Test data cleaning pipeline logic."""

    def test_size_band_assignment(self):
        from analysis.data_cleaning import _assign_size_band
        assert _assign_size_band(5) == "Micro"
        assert _assign_size_band(25) == "Small"
        assert _assign_size_band(100) == "Mid-Market"
        assert _assign_size_band(500) == "Upper Mid-Market"
        assert _assign_size_band(2000) == "Enterprise"
        assert _assign_size_band(10000) == "Large Enterprise"
        assert _assign_size_band(np.nan) is None

    def test_column_mapping(self):
        from analysis.data_cleaning import _build_column_map
        df = pd.DataFrame({"dealname": [1], "amount": [2], "extra": [3]})
        mapping = {"dealname": "deal_name", "amount": "deal_amount", "missing": "foo"}
        result = _build_column_map(df, mapping)
        assert result == {"dealname": "deal_name", "amount": "deal_amount"}


# =============================================================================
# Scoring Tests
# =============================================================================

class TestScoring:
    """Test account scoring logic."""

    def test_assign_tier(self):
        sys.path.insert(0, str(PROJECT_ROOT))
        from analysis.scoring.run import assign_tier
        assert assign_tier(85) == "Tier 1"
        assert assign_tier(70) == "Tier 1"
        assert assign_tier(55) == "Tier 2"
        assert assign_tier(40) == "Tier 2"
        assert assign_tier(30) == "Tier 3"
        assert assign_tier(0) == "Tier 3"

    def test_calculate_confidence(self):
        from analysis.scoring.run import calculate_confidence
        full_row = pd.Series({"industry": "Tech", "employee_count": 50,
                              "company_size_band": "Small", "annual_revenue": 1e6, "city": "Austin"})
        assert calculate_confidence(full_row, ["industry", "employee_count", "company_size_band",
                                                "annual_revenue", "city"]) == "High"

        partial_row = pd.Series({"industry": "Tech", "employee_count": 50,
                                 "company_size_band": np.nan, "annual_revenue": np.nan, "city": "Austin"})
        assert calculate_confidence(partial_row, ["industry", "employee_count", "company_size_band",
                                                   "annual_revenue", "city"]) == "Medium"

        sparse_row = pd.Series({"industry": "Tech"})
        assert calculate_confidence(sparse_row, ["industry", "employee_count", "company_size_band",
                                                  "annual_revenue", "city"]) == "Low"

    def test_calculate_fit_score(self):
        from analysis.scoring.run import calculate_fit_score
        weights = {
            "industry": {"Technology": 50, "Healthcare": 30},
            "company_size_band": {"Mid-Market": 40},
        }
        row = pd.Series({"industry": "Technology", "company_size_band": "Mid-Market"})
        score = calculate_fit_score(row, weights)
        assert 0 <= score <= 100
        assert score > 0  # Should have a positive score

        empty_row = pd.Series({"industry": np.nan, "company_size_band": np.nan})
        empty_score = calculate_fit_score(empty_row, weights)
        assert empty_score == 0

    def test_generate_rationale(self):
        from analysis.scoring.run import generate_rationale
        weights = {"industry": {"Technology": 50}}
        row = pd.Series({"industry": "Technology"})
        rationale = generate_rationale(row, weights, {})
        assert "Technology" in rationale

        empty_row = pd.Series({"industry": "Unknown"})
        rationale = generate_rationale(empty_row, weights, {})
        assert "manual review" in rationale.lower()


# =============================================================================
# Synthetic Data Tests
# =============================================================================

class TestSyntheticData:
    """Test the synthetic data generator."""

    def test_generate_companies(self):
        from scripts.generate_sample_data import generate_companies
        companies = generate_companies(n=20)
        assert len(companies) == 20
        assert "name" in companies.columns
        assert "industry" in companies.columns
        assert "domain" in companies.columns

    def test_generate_deals(self):
        from scripts.generate_sample_data import generate_companies, generate_deals
        companies = generate_companies(n=20)
        deals = generate_deals(companies, n=50)
        assert len(deals) >= 50  # May include test deals
        assert "dealname" in deals.columns
        assert "dealstage" in deals.columns
        assert "amount" in deals.columns

    def test_generate_contacts(self):
        from scripts.generate_sample_data import generate_companies, generate_contacts
        companies = generate_companies(n=20)
        contacts = generate_contacts(companies, n=40)
        assert len(contacts) == 40
        assert "firstname" in contacts.columns
        assert "email" in contacts.columns
