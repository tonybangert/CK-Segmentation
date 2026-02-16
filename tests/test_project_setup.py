"""
Basic tests to validate project structure and imports.
"""

import sys
from pathlib import Path

# Ensure project root is on path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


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
