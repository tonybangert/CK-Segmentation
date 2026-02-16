# Execution Plan — CK Marketing Revenue Intelligence Sprint

> **Living document** — Update status as tasks complete.
> Legend: ⬜ Not started | 🟡 In progress | ✅ Complete | ❌ Blocked

---

## Phase 0: Setup & Kickoff (Week 1)

- ⬜ Client kickoff meeting
- ⬜ Confirm data access and export requirements
- ⬜ Receive HubSpot data exports (deals, companies, contacts, pipeline config)
- ⬜ Schedule stakeholder interviews (2-3 people)
- ⬜ Complete data audit — document field coverage and quality
- ⬜ Finalize data-dictionary.md with actual HubSpot field mappings
- ⬜ Finalize SPEC.md open questions
- ⬜ Set up analysis environment (requirements.txt, notebooks)

## Phase 1: Data Pipeline (Week 2)

- ⬜ Import raw HubSpot exports to `data/raw/`
- ⬜ Build data cleaning pipeline (`analysis/win-loss/clean.py`)
- ⬜ Normalize deal stages (map historical → current)
- ⬜ Join deals ↔ companies ↔ contacts
- ⬜ Create master analysis dataset in `data/processed/`
- ⬜ Validate row counts, null rates, date ranges
- ⬜ Document data quality findings in methodology.md

## Phase 2: Deliverable 1 — Revenue Insights Report (Weeks 3-4)

### Analysis
- ⬜ Closed-won vs closed-lost volume and value by period
- ⬜ Win rate overall and trended (monthly/quarterly)
- ⬜ Win rate by vertical/industry
- ⬜ Win rate by company size band
- ⬜ Win rate by buyer title/role
- ⬜ Win rate by deal source/channel
- ⬜ Sales cycle duration analysis (won vs lost)
- ⬜ Revenue concentration analysis
- ⬜ Stage conversion rates and drop-off points
- ⬜ Stage velocity comparison (won vs lost)

### Qualitative
- ⬜ Conduct stakeholder interview #1
- ⬜ Conduct stakeholder interview #2
- ⬜ (Optional) Conduct stakeholder interview #3
- ⬜ Synthesize qualitative win/loss drivers
- ⬜ Cross-validate quantitative patterns with interview findings

### Report Assembly
- ⬜ Draft executive summary (≤2 pages)
- ⬜ Generate all charts and visualizations
- ⬜ Write analysis narrative sections
- ⬜ Write implications and recommendations section
- ⬜ Internal QA review
- ⬜ Output final report to `deliverables/01-revenue-insights-report/`

## Phase 3: Deliverable 2 — Segmentation & ICP Pack (Week 5)

- ⬜ Define segments based on D1 win/loss patterns
- ⬜ Build tiering criteria (Tier 1/2/3)
- ⬜ Define ICP attributes per segment (firmographics, triggers, exclusions)
- ⬜ Create targeting rules (pursue / deprioritize / disqualify)
- ⬜ Build segmentation matrix (spreadsheet)
- ⬜ Write ICP pack document
- ⬜ Create Sales one-pager
- ⬜ Create Marketing one-pager
- ⬜ Internal QA review
- ⬜ Output to `deliverables/02-segmentation-icp-pack/`

## Phase 4: Deliverable 3 — Target Account Lists (Week 6)

- ⬜ Extract account universe from HubSpot data
- ⬜ Deduplicate and normalize company records
- ⬜ Apply ICP fit scoring from D2
- ⬜ Assign tiers to all accounts
- ⬜ Generate rationale column per account
- ⬜ Calculate confidence indicator per account
- ⬜ Rank accounts within each tier
- ⬜ Format output spreadsheet with all required fields
- ⬜ Internal QA review
- ⬜ Output to `deliverables/03-target-account-lists/`

## Phase 5: Deliverable 4 — 90-Day Roadmap (Week 7)

- ⬜ Draft data quality improvement plan
- ⬜ Draft scoring/prioritization iteration plan
- ⬜ Draft segment-specific campaign recommendations
- ⬜ Define measurement framework and KPIs
- ⬜ Build phased execution plan (3 x 30-day phases)
- ⬜ Map dependencies between phases
- ⬜ Create timeline visualization
- ⬜ Internal QA review
- ⬜ Output to `deliverables/04-90-day-roadmap/`

## Phase 6: Final QA & Delivery (Week 8)

- ⬜ Cross-deliverable consistency check (terms, data, segments align)
- ⬜ Proofread all documents
- ⬜ Verify all data citations are accurate
- ⬜ Client review session
- ⬜ Incorporate client feedback
- ⬜ Final delivery of all four deliverables
- ⬜ Handoff documentation and methodology notes

---

## Notes & Decisions Log

| Date | Decision/Note |
|------|---------------|
| 2026-02-15 | Project scaffolding created, SPEC.md drafted |
| | |
