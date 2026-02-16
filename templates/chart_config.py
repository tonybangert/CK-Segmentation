"""
Chart configuration for CK Marketing Sprint.
Provides consistent styling across all deliverable visualizations.
"""

import matplotlib.pyplot as plt
import matplotlib as mpl


# =============================================================================
# Color Palette — Brand-neutral, professional, accessible
# =============================================================================

# Primary palette (use for main data series)
COLORS = {
    "primary": "#2563EB",      # Blue — primary data / wins
    "secondary": "#7C3AED",    # Purple — secondary data
    "success": "#059669",      # Green — positive / wins
    "danger": "#DC2626",       # Red — negative / losses
    "warning": "#D97706",      # Amber — caution / medium
    "neutral": "#6B7280",      # Gray — baseline / reference
}

# Tier colors
TIER_COLORS = {
    "Tier 1": "#059669",       # Green
    "Tier 2": "#2563EB",       # Blue
    "Tier 3": "#D97706",       # Amber
}

# Sequential palette for multiple categories
CATEGORICAL_PALETTE = [
    "#2563EB", "#7C3AED", "#059669", "#DC2626", "#D97706",
    "#0891B2", "#4F46E5", "#0D9488", "#E11D48", "#CA8A04",
]

# Confidence indicator colors
CONFIDENCE_COLORS = {
    "high": "#059669",
    "medium": "#D97706",
    "low": "#DC2626",
}


# =============================================================================
# Chart Style Defaults
# =============================================================================

CHART_STYLE = {
    "figure.figsize": (12, 7),
    "figure.dpi": 150,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": "#E5E7EB",
    "axes.labelcolor": "#374151",
    "axes.titlesize": 14,
    "axes.titleweight": "bold",
    "axes.labelsize": 11,
    "axes.grid": True,
    "grid.color": "#F3F4F6",
    "grid.linewidth": 0.8,
    "xtick.color": "#6B7280",
    "ytick.color": "#6B7280",
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 10,
    "legend.frameon": False,
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
}


def apply_style():
    """Apply the project chart style globally."""
    mpl.rcParams.update(CHART_STYLE)


def format_chart(ax, title: str, xlabel: str = "", ylabel: str = ""):
    """Apply standard formatting to a matplotlib axes object."""
    ax.set_title(title, pad=15, fontsize=14, fontweight="bold", color="#111827")
    if xlabel:
        ax.set_xlabel(xlabel, labelpad=10)
    if ylabel:
        ax.set_ylabel(ylabel, labelpad=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#E5E7EB")
    ax.spines["bottom"].set_color("#E5E7EB")
    plt.tight_layout()


def save_chart(fig, filepath: str, dpi: int = 150):
    """Save chart with consistent settings."""
    fig.savefig(filepath, dpi=dpi, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Chart saved: {filepath}")


# Auto-apply style on import
apply_style()
