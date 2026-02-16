# Analytical Methodology

> **Last Updated**: 2026-02-15
> **Status**: DRAFT — Finalize after data audit

---

## 1. Data Preparation

### 1.1 Source Data
- Primary source: HubSpot CRM exports (deals, companies, contacts)
- Supplementary: Stakeholder interviews (qualitative win/loss validation)
- Analysis window: 24 months prior to engagement start (target: March 2024 – February 2026)

### 1.2 Cleaning Rules
- Remove test/dummy deals (identified by: deal name patterns, $0 amounts on won deals, internal owner flags)
- Normalize deal stages to current pipeline configuration (document historical → current mapping)
- Standardize industry/vertical values (consolidate synonyms and variants)
- Bin company size into standard bands (see data-dictionary.md)
- Handle nulls: document null rates per field, exclude from specific analyses where null, never impute values

### 1.3 Joining Logic
- Deals → Companies: via HubSpot association (primary company)
- Deals → Contacts: via HubSpot association (all associated contacts)
- Where multiple contacts exist per deal, identify primary contact by role/title seniority

---

## 2. Win/Loss Analysis

### 2.1 Definitions
- **Closed-Won**: Deal stage = "Closed Won" (or equivalent custom stage)
- **Closed-Lost**: Deal stage = "Closed Lost" (or equivalent custom stage)
- **Win Rate**: Closed-Won / (Closed-Won + Closed-Lost) — excludes open deals
- **Sales Cycle**: Days between deal create date and close date

### 2.2 Segmentation Dimensions
Analysis is performed across these dimensions independently:
- Time period (monthly, quarterly)
- Industry/vertical
- Company size band
- Buyer title/role (primary contact)
- Deal source/channel
- Deal owner
- Deal size band

### 2.3 Statistical Considerations
- Minimum sample size for reporting: n ≥ 5 per segment (note where below threshold)
- Percentages reported with absolute counts (e.g., "45% win rate, n=22")
- Confidence context provided for small samples
- No statistical significance testing unless sample sizes support it (n ≥ 30 per group)

---

## 3. Stage Conversion Analysis

### 3.1 Approach
- Calculate stage-to-stage conversion rates across the full pipeline
- Compare conversion rates for won vs lost deals at each stage transition
- Measure average days in each stage (won vs lost)
- Identify primary drop-off points (stages with >20% incremental drop vs prior stage)

### 3.2 Limitations
- Requires `hs_date_entered_*` fields to be populated
- Historical stage changes may not be captured if pipeline was modified
- Deals that skipped stages will be flagged and handled separately

---

## 4. Segmentation Methodology

### 4.1 Approach
- Segments derived from win/loss pattern clustering (which combinations of attributes predict wins)
- Tiering based on composite fit score, not single dimension
- Tier thresholds set based on natural breaks in win rate distribution

### 4.2 Tiering Logic
- **Tier 1**: Matches ≥3 of top win-driver attributes AND zero disqualifiers
- **Tier 2**: Matches ≥2 of top win-driver attributes OR matches 1 win-driver with strong signal
- **Tier 3**: Matches 1 win-driver attribute OR is in an emerging/untested segment

> **Note**: Exact thresholds will be calibrated based on actual data distribution

### 4.3 ICP Construction
- Start with highest-win-rate segments
- Define firmographic boundaries (industry, size, geo) based on where win rates exceed overall average
- Define buyer persona based on most common titles/roles in won deals
- Define triggers based on deal source patterns and timing signals
- Define disqualifiers based on attributes strongly correlated with losses

---

## 5. Account Scoring

### 5.1 Fit Score Components
Each account scored on dimensions derived from D2 ICP:

| Dimension | Weight | Scoring Basis |
|-----------|--------|---------------|
| Industry fit | TBD | Match to winning verticals |
| Size fit | TBD | Match to winning size bands |
| Buyer presence | TBD | Known contacts match ICP titles |
| Source/channel | TBD | Came through high-converting channels |
| Engagement signals | TBD | Activity recency and depth |

> Weights calibrated based on each dimension's predictive strength from D1 analysis

### 5.2 Confidence Indicator
- **High**: All scoring dimensions have data populated
- **Medium**: 1-2 dimensions missing data
- **Low**: 3+ dimensions missing data OR account data is sparse

---

## 6. Qualitative Validation

### 6.1 Stakeholder Interviews
- Semi-structured interviews with 2-3 CK stakeholders (sales leadership, account managers)
- Focus areas: win drivers they observe, loss patterns, market perceptions, segment opinions
- Used to validate and contextualize quantitative findings — NOT as primary evidence
- Interview notes stored in `data/interviews/`

### 6.2 Integration
- Quantitative findings presented first
- Qualitative themes mapped to quantitative patterns
- Discrepancies between quant and qual noted and discussed in report
