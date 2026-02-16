"""
Report Generator
================
Generates client-ready Word documents for all deliverables.

Usage:
    python analysis/report_generator.py

Outputs deliverable documents to deliverables/ subdirectories.
"""

import json
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

WIN_LOSS_DIR = PROJECT_ROOT / "analysis" / "win-loss" / "outputs"
SEGMENTATION_DIR = PROJECT_ROOT / "analysis" / "segmentation" / "outputs"
SCORING_DIR = PROJECT_ROOT / "analysis" / "scoring" / "outputs"

# Brand colors
BRAND_BLUE = RGBColor(0x25, 0x63, 0xEB)
BRAND_DARK = RGBColor(0x11, 0x18, 0x27)
BRAND_GRAY = RGBColor(0x6B, 0x72, 0x80)


# =============================================================================
# Document Helpers
# =============================================================================

def _create_base_document(title: str, subtitle: str = "") -> Document:
    """Create a base document with standard formatting."""
    doc = Document()

    # Set default font
    style = doc.styles["Normal"]
    font = style.font
    font.name = "Calibri"
    font.size = Pt(11)
    font.color.rgb = BRAND_DARK

    # Title
    title_para = doc.add_heading(title, level=0)
    for run in title_para.runs:
        run.font.color.rgb = BRAND_BLUE

    if subtitle:
        sub = doc.add_paragraph(subtitle)
        sub.alignment = WD_ALIGN_PARAGRAPH.LEFT
        for run in sub.runs:
            run.font.color.rgb = BRAND_GRAY
            run.font.size = Pt(12)

    # Metadata
    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = meta.add_run(f"Prepared for: CK Marketing Solutions")
    run.font.size = Pt(10)
    run.font.color.rgb = BRAND_GRAY
    meta.add_run("\n")
    run = meta.add_run(f"Prepared by: PerformanceLabs.AI")
    run.font.size = Pt(10)
    run.font.color.rgb = BRAND_GRAY
    meta.add_run("\n")
    run = meta.add_run(f"Date: {datetime.now().strftime('%B %d, %Y')}")
    run.font.size = Pt(10)
    run.font.color.rgb = BRAND_GRAY

    doc.add_paragraph("")  # Spacer

    return doc


def _add_table_from_df(doc: Document, df: pd.DataFrame, title: str = "") -> None:
    """Add a formatted table from a DataFrame."""
    if title:
        doc.add_heading(title, level=3)

    table = doc.add_table(rows=1, cols=len(df.columns))
    table.style = "Light Grid Accent 1"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # Headers
    for i, col in enumerate(df.columns):
        cell = table.rows[0].cells[i]
        cell.text = str(col).replace("_", " ").title()
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.font.bold = True
                run.font.size = Pt(9)

    # Data rows
    for _, row in df.iterrows():
        row_cells = table.add_row().cells
        for i, val in enumerate(row):
            row_cells[i].text = str(val) if pd.notna(val) else ""
            for paragraph in row_cells[i].paragraphs:
                for run in paragraph.runs:
                    run.font.size = Pt(9)


def _add_chart_image(doc: Document, image_path: Path, title: str = "", width: float = 6.0) -> None:
    """Add a chart image to the document."""
    if not image_path.exists():
        return
    if title:
        doc.add_heading(title, level=3)
    doc.add_picture(str(image_path), width=Inches(width))
    doc.add_paragraph("")  # Spacer


# =============================================================================
# D1: Revenue Insights Report
# =============================================================================

def generate_d1_report() -> Path:
    """Generate the Revenue Insights Report (Deliverable 1)."""
    output_path = PROJECT_ROOT / "deliverables" / "01-revenue-insights-report" / "CK_Revenue_Insights_Report.docx"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    doc = _create_base_document(
        "Revenue Insights Report",
        "HubSpot Snapshot-in-Time Analysis"
    )

    # --- Executive Summary ---
    doc.add_heading("Executive Summary", level=1)

    summary_path = WIN_LOSS_DIR / "win_loss_summary.csv"
    if summary_path.exists():
        summary = pd.read_csv(summary_path, index_col=0)
        total_deals = int(summary["count"].sum())
        won_count = int(summary.loc["Closed Won", "count"]) if "Closed Won" in summary.index else 0
        lost_count = int(summary.loc["Closed Lost", "count"]) if "Closed Lost" in summary.index else 0
        win_rate = won_count / total_deals * 100 if total_deals > 0 else 0
        total_value = summary.loc["Closed Won", "total_value"] if "Closed Won" in summary.index else 0
        avg_deal = summary.loc["Closed Won", "avg_value"] if "Closed Won" in summary.index else 0

        doc.add_paragraph(
            f"This report analyzes {total_deals} closed deals from CK Marketing Solutions' "
            f"HubSpot CRM, covering the most recent 24-month window of activity."
        )
        doc.add_paragraph(
            f"Key findings: Overall win rate of {win_rate:.1f}% across {total_deals} "
            f"closed deals, with {won_count} wins generating ${total_value:,.0f} in total "
            f"revenue (average deal: ${avg_deal:,.0f})."
        )
    else:
        doc.add_paragraph("Win/loss analysis data not yet available. Run the D1 pipeline first.")

    # Win/loss drivers
    win_drivers_path = WIN_LOSS_DIR / "win_drivers.csv"
    loss_drivers_path = WIN_LOSS_DIR / "loss_drivers.csv"
    if win_drivers_path.exists():
        drivers = pd.read_csv(win_drivers_path)
        if not drivers.empty:
            doc.add_paragraph("Top win drivers identified:")
            for _, d in drivers.head(3).iterrows():
                doc.add_paragraph(
                    f"{d['dimension'].replace('_', ' ').title()}: {d['value']} "
                    f"({d['win_rate']}% win rate, +{d['delta']}pp vs average)",
                    style="List Bullet"
                )

    if loss_drivers_path.exists():
        drivers = pd.read_csv(loss_drivers_path)
        if not drivers.empty:
            doc.add_paragraph("Top loss drivers identified:")
            for _, d in drivers.head(3).iterrows():
                doc.add_paragraph(
                    f"{d['dimension'].replace('_', ' ').title()}: {d['value']} "
                    f"({d['win_rate']}% win rate, {d['delta']}pp vs average)",
                    style="List Bullet"
                )

    # --- Win/Loss Overview ---
    doc.add_heading("Win/Loss Overview", level=1)
    _add_chart_image(doc, WIN_LOSS_DIR / "win_loss_overview.png", "Win/Loss by Count and Value")

    if summary_path.exists():
        _add_table_from_df(doc, pd.read_csv(summary_path), "Summary Statistics")

    # --- Win Rate Trends ---
    doc.add_heading("Win Rate Trends", level=1)
    _add_chart_image(doc, WIN_LOSS_DIR / "win_rate_trend.png", "Quarterly Win Rate Trend")

    trend_path = WIN_LOSS_DIR / "win_rate_trend.csv"
    if trend_path.exists():
        _add_table_from_df(doc, pd.read_csv(trend_path), "Quarterly Breakdown")

    # --- Win Rate by Dimension ---
    doc.add_heading("Win Rate Analysis by Segment", level=1)

    for dim in ["industry", "company_size_band", "deal_source", "buyer_title"]:
        chart_path = WIN_LOSS_DIR / f"win_rate_by_{dim}.png"
        data_path = WIN_LOSS_DIR / f"win_rate_by_{dim}.csv"
        dim_title = dim.replace("_", " ").title()

        if chart_path.exists():
            _add_chart_image(doc, chart_path, f"Win Rate by {dim_title}")
        if data_path.exists():
            _add_table_from_df(doc, pd.read_csv(data_path).head(10), f"{dim_title} Data")

    # --- Sales Cycle ---
    doc.add_heading("Sales Cycle Analysis", level=1)
    _add_chart_image(doc, WIN_LOSS_DIR / "sales_cycle_distribution.png", "Sales Cycle Distribution")

    cycle_path = WIN_LOSS_DIR / "sales_cycle_analysis.csv"
    if cycle_path.exists():
        _add_table_from_df(doc, pd.read_csv(cycle_path), "Sales Cycle Statistics")

    # --- Pipeline Funnel ---
    doc.add_heading("Pipeline Conversion Analysis", level=1)
    _add_chart_image(doc, WIN_LOSS_DIR / "pipeline_funnel.png", "Pipeline Funnel")

    conv_path = WIN_LOSS_DIR / "stage_conversions.csv"
    if conv_path.exists():
        _add_table_from_df(doc, pd.read_csv(conv_path), "Stage Conversion Rates")

    # --- Revenue Concentration ---
    doc.add_heading("Revenue Concentration", level=1)
    _add_chart_image(doc, WIN_LOSS_DIR / "revenue_concentration.png", "Revenue Pareto Analysis")

    conc_path = WIN_LOSS_DIR / "revenue_concentration.csv"
    if conc_path.exists():
        _add_table_from_df(doc, pd.read_csv(conc_path), "Concentration Metrics")

    # --- Recommendations ---
    doc.add_heading("Recommendations", level=1)
    doc.add_paragraph(
        "Based on the quantitative analysis above, the following recommendations "
        "inform the segmentation strategy (Deliverable 2):"
    )
    doc.add_paragraph(
        "Focus outbound efforts on top-performing verticals and company size bands.",
        style="List Bullet"
    )
    doc.add_paragraph(
        "Invest in high-converting acquisition channels identified in the analysis.",
        style="List Bullet"
    )
    doc.add_paragraph(
        "Establish stage-specific interventions at pipeline drop-off points.",
        style="List Bullet"
    )
    doc.add_paragraph(
        "Monitor revenue concentration risk and diversify the client portfolio.",
        style="List Bullet"
    )

    doc.save(str(output_path))
    print(f"D1 Report saved: {output_path}")
    return output_path


# =============================================================================
# D2: Segmentation & ICP Pack
# =============================================================================

def generate_d2_report() -> Path:
    """Generate the Segmentation Strategy & ICP Pack (Deliverable 2)."""
    output_path = PROJECT_ROOT / "deliverables" / "02-segmentation-icp-pack" / "CK_Segmentation_ICP_Pack.docx"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    doc = _create_base_document(
        "Segmentation Strategy & ICP Pack",
        "Defensible Market Segmentation Model"
    )

    # --- Executive Summary ---
    doc.add_heading("Executive Summary", level=1)
    doc.add_paragraph(
        "This document presents a data-driven segmentation model for CK Marketing Solutions, "
        "derived from analysis of historical win/loss patterns. The model assigns all accounts "
        "to one of three tiers based on objective fit criteria."
    )

    # --- Segment Definitions ---
    doc.add_heading("Segment Definitions", level=1)
    seg_path = SEGMENTATION_DIR / "segment_definitions.csv"
    if seg_path.exists():
        segments = pd.read_csv(seg_path)
        _add_table_from_df(doc, segments, "Defined Segments")

    # --- Tiering Model ---
    doc.add_heading("Tiering Model", level=1)
    tier_path = SEGMENTATION_DIR / "tiering_logic.csv"
    if tier_path.exists():
        tiers = pd.read_csv(tier_path)
        _add_table_from_df(doc, tiers, "Tier Definitions")

    # --- Heatmap ---
    _add_chart_image(doc, SEGMENTATION_DIR / "segment_heatmap.png", "Win Rate Heatmap")
    _add_chart_image(doc, SEGMENTATION_DIR / "tier_distribution.png", "Tier Distribution")

    # --- ICP Profile ---
    doc.add_heading("Ideal Customer Profile", level=1)
    icp_path = SEGMENTATION_DIR / "icp_profile.json"
    if icp_path.exists():
        with open(icp_path) as f:
            icp = json.load(f)

        firmographics = icp.get("firmographics", {})
        if firmographics.get("target_industries"):
            doc.add_heading("Target Industries", level=2)
            for ind in firmographics["target_industries"]:
                doc.add_paragraph(ind, style="List Bullet")

        if firmographics.get("target_size_bands"):
            doc.add_heading("Target Company Size", level=2)
            for size in firmographics["target_size_bands"]:
                doc.add_paragraph(size, style="List Bullet")

        persona = icp.get("buyer_persona", {})
        if persona.get("common_titles"):
            doc.add_heading("Buyer Persona — Common Titles", level=2)
            for title in persona["common_titles"]:
                doc.add_paragraph(title, style="List Bullet")

        if icp.get("triggers"):
            doc.add_heading("Buying Triggers", level=2)
            for trigger in icp["triggers"]:
                doc.add_paragraph(trigger, style="List Bullet")

        if icp.get("disqualifiers"):
            doc.add_heading("Disqualifiers", level=2)
            for dq in icp["disqualifiers"]:
                doc.add_paragraph(dq, style="List Bullet")

    # --- Segmentation Matrix ---
    doc.add_heading("Segmentation Matrix", level=1)
    matrix_path = SEGMENTATION_DIR / "segmentation_matrix.csv"
    if matrix_path.exists():
        _add_table_from_df(doc, pd.read_csv(matrix_path), "Segment x Tier Matrix")

    # --- Targeting Rules ---
    doc.add_heading("Targeting Rules", level=1)
    doc.add_heading("Pursue (Active Outbound)", level=2)
    doc.add_paragraph("Account matches Tier 1 criteria across 3+ dimensions", style="List Bullet")
    doc.add_paragraph("Known buyer persona at target company", style="List Bullet")
    doc.add_paragraph("Recent inbound activity from high-converting channel", style="List Bullet")

    doc.add_heading("Deprioritize (Passive Nurture)", level=2)
    doc.add_paragraph("Account matches Tier 2 criteria (partial fit)", style="List Bullet")
    doc.add_paragraph("Limited engagement signals", style="List Bullet")

    doc.add_heading("Disqualify (Do Not Pursue)", level=2)
    doc.add_paragraph("Account matches known disqualifier attributes", style="List Bullet")
    doc.add_paragraph("Industry/size combination with consistently low win rates", style="List Bullet")

    doc.save(str(output_path))
    print(f"D2 Report saved: {output_path}")
    return output_path


# =============================================================================
# D4: 90-Day Roadmap
# =============================================================================

def generate_d4_report() -> Path:
    """Generate the 90-Day Roadmap (Deliverable 4)."""
    output_path = PROJECT_ROOT / "deliverables" / "04-90-day-roadmap" / "CK_90_Day_Roadmap.docx"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    doc = _create_base_document(
        "90-Day Roadmap to Scale",
        "Operationalizing Segmentation & Revenue Intelligence"
    )

    # --- Executive Summary ---
    doc.add_heading("Executive Summary", level=1)
    doc.add_paragraph(
        "This roadmap outlines a 90-day plan to operationalize the segmentation model "
        "and revenue intelligence insights delivered in this engagement. The plan is "
        "structured in three 30-day phases, each building on the previous."
    )

    # --- Phase 1 ---
    doc.add_heading("Phase 1: Foundation & Quick Wins (Days 1-30)", level=1)

    doc.add_heading("Data Quality", level=2)
    doc.add_paragraph("Implement mandatory HubSpot field requirements for new deals", style="List Bullet")
    doc.add_paragraph("Backfill missing industry/vertical data for top 50 accounts", style="List Bullet")
    doc.add_paragraph("Standardize deal stage definitions and train team on usage", style="List Bullet")

    doc.add_heading("Scoring Activation", level=2)
    doc.add_paragraph("Import Tier 1 target list into HubSpot as active list", style="List Bullet")
    doc.add_paragraph("Create HubSpot views for each tier (Tier 1 / Tier 2 / Tier 3)", style="List Bullet")
    doc.add_paragraph("Brief sales team on ICP and tiering logic", style="List Bullet")

    doc.add_heading("Quick Win Campaigns", level=2)
    doc.add_paragraph("Launch Tier 1 outbound email sequence", style="List Bullet")
    doc.add_paragraph("Retarget Tier 1 companies via LinkedIn/paid channels", style="List Bullet")

    doc.add_heading("Success Metrics — Phase 1", level=3)
    metrics_1 = pd.DataFrame({
        "Metric": ["Data completeness", "Tier 1 outreach", "Response rate"],
        "Target": [">90% for key fields", "100% of Tier 1 accounts contacted", ">5% response rate"],
    })
    _add_table_from_df(doc, metrics_1)

    # --- Phase 2 ---
    doc.add_heading("Phase 2: Scale & Optimize (Days 31-60)", level=1)

    doc.add_heading("Scoring Refinement", level=2)
    doc.add_paragraph("Collect sales feedback on tier accuracy (thumbs up/down per account)", style="List Bullet")
    doc.add_paragraph("Re-calibrate scoring weights based on first 30 days of results", style="List Bullet")
    doc.add_paragraph("Expand scoring to Tier 2 accounts for selective outreach", style="List Bullet")

    doc.add_heading("Campaign Expansion", level=2)
    doc.add_paragraph("Launch segment-specific content campaigns for top 2 verticals", style="List Bullet")
    doc.add_paragraph("Test messaging variations by buyer persona", style="List Bullet")
    doc.add_paragraph("Implement lead scoring in HubSpot aligned with ICP fit", style="List Bullet")

    doc.add_heading("Success Metrics — Phase 2", level=3)
    metrics_2 = pd.DataFrame({
        "Metric": ["Tier 1 pipeline", "Win rate improvement", "Scoring accuracy"],
        "Target": ["3+ Tier 1 deals in pipeline", "+5pp vs baseline", ">70% sales agreement with tier assignments"],
    })
    _add_table_from_df(doc, metrics_2)

    # --- Phase 3 ---
    doc.add_heading("Phase 3: Expand & Measure (Days 61-90)", level=1)

    doc.add_heading("Model Expansion", level=2)
    doc.add_paragraph("Incorporate deal outcome data from Phases 1-2 into model", style="List Bullet")
    doc.add_paragraph("Add engagement scoring layer (website visits, email opens)", style="List Bullet")
    doc.add_paragraph("Evaluate emerging segments for Tier promotion", style="List Bullet")

    doc.add_heading("Reporting & Automation", level=2)
    doc.add_paragraph("Build monthly segmentation performance dashboard", style="List Bullet")
    doc.add_paragraph("Automate tier assignment for new accounts entering HubSpot", style="List Bullet")
    doc.add_paragraph("Establish quarterly review cadence for model updates", style="List Bullet")

    doc.add_heading("Success Metrics — Phase 3", level=3)
    metrics_3 = pd.DataFrame({
        "Metric": ["Overall win rate", "Revenue from Tier 1", "Model coverage"],
        "Target": ["+10pp vs baseline", ">50% of new revenue from Tier 1 accounts", "100% of accounts scored"],
    })
    _add_table_from_df(doc, metrics_3)

    # --- Dependencies ---
    doc.add_heading("Dependencies & Prerequisites", level=1)
    deps = pd.DataFrame({
        "Phase": ["1", "1", "2", "2", "3"],
        "Dependency": [
            "HubSpot admin access for field configuration",
            "Sales team availability for ICP briefing",
            "30 days of outreach data for recalibration",
            "Marketing team capacity for campaign execution",
            "60 days of outcome data for model refinement",
        ],
        "Owner": ["CK Marketing", "PerformanceLabs.AI", "CK Marketing", "CK Marketing", "CK Marketing"],
    })
    _add_table_from_df(doc, deps, "Key Dependencies")

    # --- Measurement Framework ---
    doc.add_heading("Measurement Framework", level=1)
    doc.add_paragraph("Monthly reporting cadence with the following KPIs:")
    kpis = pd.DataFrame({
        "KPI": ["Win rate by tier", "Pipeline value by tier", "Tier 1 conversion rate",
                "Data completeness score", "Scoring accuracy (sales feedback)"],
        "Frequency": ["Monthly", "Monthly", "Monthly", "Monthly", "Quarterly"],
        "Target": ["Tier 1 > Tier 2 > Tier 3", "Growing quarter-over-quarter",
                    ">50%", ">90%", ">75% agreement"],
    })
    _add_table_from_df(doc, kpis, "Key Performance Indicators")

    doc.save(str(output_path))
    print(f"D4 Report saved: {output_path}")
    return output_path


# =============================================================================
# Main
# =============================================================================

def main():
    """Generate all deliverable reports."""
    print("=" * 60)
    print("Report Generator")
    print("=" * 60)

    d1_path = generate_d1_report()
    d2_path = generate_d2_report()
    d4_path = generate_d4_report()

    print("\n" + "=" * 60)
    print("All reports generated.")
    print(f"  D1: {d1_path}")
    print(f"  D2: {d2_path}")
    print(f"  D4: {d4_path}")
    print("=" * 60)


if __name__ == "__main__":
    main()
