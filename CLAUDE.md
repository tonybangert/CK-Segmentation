# CK Marketing Solutions — Revenue Intelligence & Segmentation Sprint

## Project Purpose
60-day fixed-scope engagement delivering a revenue intelligence foundation and defensible market segmentation system for CK Marketing Solutions. Provider: PerformanceLabs.AI. Effective March 1, 2026.

Four concrete deliverables at Day 60:
1. Revenue Insights Report (HubSpot Snapshot-in-Time)
2. Defensible Segmentation Strategy & ICP Pack
3. Prioritized Target Account Lists
4. 90-Day Roadmap to Scale

## Key Context
- HubSpot is the single source of truth for all revenue and pipeline data
- Analysis window: last 24 months of deal activity (or available period)
- Client is a B2B marketing agency
- All deliverables must be client-ready, executive-friendly, and evidence-backed
- Segmentation uses Tier 1 / Tier 2 / Tier 3 model
- Stakeholder interviews supplement quantitative data for win/loss driver validation

## Tech Stack
- Python 3.11+ for all data analysis
- pandas, numpy for data manipulation
- matplotlib, seaborn, plotly for visualization
- jupyter for exploratory analysis
- python-docx for Word document generation
- openpyxl for Excel/spreadsheet outputs
- python-pptx if presentation format needed

## Commands
- `pip install -r requirements.txt` — install dependencies
- `python -m pytest tests/` — run test suite
- `jupyter lab` — launch notebook server
- `python analysis/win-loss/run.py` — execute win/loss analysis pipeline
- `python analysis/segmentation/run.py` — run segmentation model
- `python analysis/scoring/run.py` — run account scoring/prioritization

## Directory Guide
- `data/raw/` — untouched HubSpot exports. NEVER modify these files.
- `data/processed/` — cleaned/transformed datasets. Safe to regenerate.
- `data/interviews/` — stakeholder interview notes and transcripts
- `analysis/win-loss/` — closed-won vs closed-lost analysis
- `analysis/segmentation/` — segment definitions, ICP modeling, tiering
- `analysis/scoring/` — account prioritization and fit scoring logic
- `deliverables/` — final client-facing outputs organized by deliverable number
- `templates/` — reusable document and chart templates
- `docs/data-dictionary.md` — HubSpot field definitions, mappings, and notes
- `docs/methodology.md` — analytical approach and assumptions

## Code Style
- Use pandas for all tabular data manipulation
- All analysis scripts must be fully reproducible from raw data
- Include docstrings on all public functions
- Type hints on function signatures
- Charts: consistent color palette defined in templates/chart_config.py
- Prefer explicit variable names over abbreviations
- One logical operation per code cell in notebooks

## Workflow Rules
- Create a feature branch per deliverable (e.g., `d1/revenue-insights`, `d2/segmentation`)
- Commit frequently with descriptive messages prefixed by deliverable (e.g., "D1: add stage conversion analysis")
- NEVER commit raw client data — it is in .gitignore
- All generated deliverables go to the appropriate deliverables/ subfolder
- For methodology questions, see @docs/methodology.md
- For HubSpot field questions, see @docs/data-dictionary.md

## Important Gotchas
- HubSpot deal stages may use custom names — always validate against data-dictionary.md
- Some deals may lack close dates, amount fields, or contact associations — handle nulls gracefully
- Client expects discrete Tier 1/2/3 segmentation, NOT a continuous score
- Win/loss drivers must be validated via stakeholder interviews, not just data patterns
- Target account lists need a confidence indicator (high/medium/low) per account
- The 90-day roadmap must be sequenced with phases, dependencies, and success metrics
