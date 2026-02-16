# CK Marketing Solutions — Revenue Intelligence & Segmentation Sprint

> **Provider**: PerformanceLabs.AI
> **Client**: CK Marketing Solutions
> **Engagement**: 60-day fixed-scope strategic sprint
> **Start Date**: March 1, 2026

---

## Overview

This project delivers a revenue intelligence foundation and defensible market segmentation system based on CK Marketing's historical HubSpot performance data.

## Deliverables

| # | Deliverable | Format | Location |
|---|-------------|--------|----------|
| 1 | Revenue Insights Report | PDF/Word | `deliverables/01-revenue-insights-report/` |
| 2 | Segmentation Strategy & ICP Pack | Doc + Matrix | `deliverables/02-segmentation-icp-pack/` |
| 3 | Prioritized Target Account Lists | Excel/CSV | `deliverables/03-target-account-lists/` |
| 4 | 90-Day Roadmap to Scale | Document | `deliverables/04-90-day-roadmap/` |

## Quick Start

```bash
# Set up environment
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt

# Run analysis pipelines
python analysis/win-loss/run.py
python analysis/segmentation/run.py
python analysis/scoring/run.py

# Launch notebooks
jupyter lab
```

## Project Structure

```
├── CLAUDE.md                    # Claude Code project context
├── SPEC.md                      # Detailed execution specification
├── Plan.md                      # Living execution checklist
├── .claude/commands/            # Claude Code slash commands
├── data/
│   ├── raw/                     # Untouched HubSpot exports (gitignored)
│   ├── processed/               # Cleaned datasets (gitignored)
│   └── interviews/              # Stakeholder notes (gitignored)
├── analysis/
│   ├── win-loss/                # D1: Win/loss analysis scripts
│   ├── segmentation/            # D2: Segmentation modeling
│   └── scoring/                 # D3: Account prioritization
├── deliverables/                # Final client-facing outputs
├── templates/                   # Chart config and doc templates
├── docs/                        # Data dictionary and methodology
└── tests/                       # Test suite
```

## Key Documentation

- **[SPEC.md](SPEC.md)** — Full execution specification with deliverable requirements
- **[Plan.md](Plan.md)** — Task checklist and progress tracker
- **[docs/data-dictionary.md](docs/data-dictionary.md)** — HubSpot field mappings
- **[docs/methodology.md](docs/methodology.md)** — Analytical approach and assumptions

## Data Security

All client data is **gitignored** and must never be committed. The `data/` directory contains `.gitkeep` files to preserve structure without including sensitive data.

## Working with Claude Code

This project is configured for use with [Claude Code](https://docs.anthropic.com/en/docs/claude-code/overview). Key features:

- **CLAUDE.md** provides persistent project context
- **Slash commands** in `.claude/commands/` for common workflows:
  - `/analyze-hubspot` — Run HubSpot data analysis
  - `/build-segmentation` — Work on segmentation model
  - `/generate-report` — Generate client-ready deliverables
- **Branch per deliverable** workflow (e.g., `d1/revenue-insights`)
