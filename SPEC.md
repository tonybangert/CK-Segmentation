# Execution Specification: CK Marketing Revenue Intelligence Sprint

> **Status**: DRAFT — To be finalized after stakeholder interview and data audit
> **Last Updated**: 2026-02-15
> **Owner**: PerformanceLabs.AI

---

## 1. Engagement Parameters

| Parameter | Value |
|-----------|-------|
| Client | CK Marketing Solutions |
| Provider | PerformanceLabs.AI |
| Effective Date | March 1, 2026 |
| Duration | 60 days from kickoff |
| Investment | $5,000/mo ($10,000 total) |

## 2. Data Requirements

### 2.1 HubSpot Exports Required
Before analysis can begin, the following exports are needed from CK's HubSpot instance:

- **Deals Export** (last 24 months minimum)
  - Deal name, deal stage, pipeline, deal amount
  - Create date, close date, days in each stage (if available)
  - Deal owner, deal source/original source
  - Associated company ID, associated contact IDs
  - Win/loss reason (if captured)
  - Custom properties TBD after data audit

- **Companies Export**
  - Company name, domain, industry/vertical
  - Company size (employees and/or revenue range)
  - Location (city, state, country)
  - Lifecycle stage, lead source
  - Custom properties TBD

- **Contacts Export** (associated with deals)
  - Contact name, title/role, department
  - Associated company, associated deals
  - Lead source, lifecycle stage

- **Pipeline Configuration**
  - Stage names, stage order, stage probabilities
  - Pipeline definitions (if multiple pipelines exist)

### 2.2 Supplementary Data
- Stakeholder interview notes (minimum 2-3 interviews with sales/leadership)
- Any existing ICP documentation or targeting criteria
- Historical campaign performance data (if available and relevant)
- Any existing segmentation or tiering documentation

### 2.3 Data Quality Assumptions
> **[ACTION REQUIRED]**: Validate these assumptions during data audit

- [ ] Deal amounts are populated for >80% of closed deals
- [ ] Deal stages follow a consistent pipeline structure
- [ ] Close dates are reliably populated for won and lost deals
- [ ] Industry/vertical is captured at the company level
- [ ] Buyer titles/roles are captured at the contact level
- [ ] Deal source attribution exists for the majority of deals

---

## 3. Deliverable Specifications

### 3.1 Deliverable 1: Revenue Insights Report

**Purpose**: Establish a defensible, evidence-backed view of historical performance and conversion barriers.

**Analysis Components**:

1. **Win/Loss Analysis**
   - Closed-won count, value, and average deal size by period (monthly/quarterly)
   - Closed-lost count, value, and average deal size by period
   - Win rate overall and trended over time
   - Win rate segmented by: vertical/industry, company size, deal source, deal owner
   - Top 10 wins and top 10 losses profiled (if data supports)

2. **Pattern Analysis**
   - Win rate by vertical/industry
   - Win rate by company size band
   - Win rate by buyer title/role
   - Win rate by deal source/channel
   - Average sales cycle duration (won vs lost)
   - Revenue concentration analysis (% of revenue from top N clients)

3. **Stage Conversion Analysis** (where pipeline history supports)
   - Stage-to-stage conversion rates
   - Average time in each stage
   - Drop-off points and volume at each stage
   - Stage velocity comparison (won vs lost deals)

4. **Driver Synthesis**
   - Top 3-5 quantitative win drivers (from data)
   - Top 3-5 quantitative loss drivers (from data)
   - Qualitative validation via stakeholder interviews
   - Implications for GTM focus

**Output Format**: Client-ready PDF or Word document with executive summary, data visualizations, and recommendations section.

**Acceptance Criteria**:
- [ ] All claims are backed by data with sample sizes noted
- [ ] Visualizations are clear, labeled, and client-presentable
- [ ] Executive summary is ≤2 pages
- [ ] Recommendations directly connect to segmentation strategy (D2)

---

### 3.2 Deliverable 2: Segmentation Strategy & ICP Pack

**Purpose**: Provide a practical, defensible segmentation model that guides GTM decisions.

**Components**:

1. **Segment Definitions**
   - 3-5 named segments based on D1 findings
   - Each segment defined by observable firmographic and behavioral attributes
   - Clear boundaries between segments (mutually exclusive where possible)

2. **Tiering Model**
   - **Tier 1**: Highest-probability opportunities (best fit + strongest signals)
   - **Tier 2**: Good fit with partial signal match OR strong signals with moderate fit
   - **Tier 3**: Exploratory / emerging opportunities worth monitoring

3. **ICP Attributes per Segment**
   - Firmographics: industry, company size, revenue range, geography
   - Buyer personas: titles, roles, departments
   - Triggers: signals that indicate buying readiness
   - Exclusions/disqualifiers: attributes that indicate poor fit

4. **Targeting Rules**
   - Pursue criteria (what qualifies an account for active pursuit)
   - Deprioritize criteria (what moves an account to passive/nurture)
   - Disqualify criteria (what removes an account from targeting)

5. **Enablement Documentation**
   - One-page segment summary for Sales
   - One-page ICP quick-reference for Marketing
   - Alignment guide for Sales-Marketing handoff

**Output Format**: Segmentation matrix (spreadsheet) + ICP pack (Word/PDF document)

**Acceptance Criteria**:
- [ ] Segments are grounded in D1 data findings
- [ ] Tiering criteria are objective and repeatable
- [ ] A new sales rep could use the ICP pack to qualify accounts without additional training
- [ ] Targeting rules produce actionable yes/no/maybe decisions

---

### 3.3 Deliverable 3: Prioritized Target Account Lists

**Purpose**: Ranked lists of target accounts aligned to the segmentation model.

**Components**:

1. **Account Identification**
   - Source accounts from HubSpot CRM data
   - Supplement with any additional prospecting data CK provides
   - Deduplicate and normalize company records

2. **Scoring and Ranking**
   - Apply ICP fit criteria from D2
   - Score each account on fit dimensions
   - Assign tier (1/2/3) based on composite score
   - Rank within each tier

3. **Output Fields per Account**
   - Company name, domain, industry/vertical
   - Company size, location
   - Tier assignment (1/2/3)
   - Fit score (composite)
   - Rationale column (why this account is prioritized)
   - Confidence indicator (high/medium/low based on data completeness)
   - Key contact(s) if available

**Output Format**: Excel spreadsheet / CSV with sortable columns

**Acceptance Criteria**:
- [ ] Every account has a tier, rationale, and confidence score
- [ ] Lists are sorted by tier then by fit score within tier
- [ ] Confidence indicator reflects actual data completeness
- [ ] Volume is realistic given CK's capacity (discuss target count with client)

---

### 3.4 Deliverable 4: 90-Day Roadmap to Scale

**Purpose**: Define the next sequence of actions to operationalize and scale the segmentation system.

**Components**:

1. **Data Quality Improvement Plan**
   - Minimum viable HubSpot property recommendations
   - Data hygiene actions (fields to populate, cleanup tasks)
   - Ongoing data capture requirements

2. **Scoring/Prioritization Iteration Plan**
   - How to tune scoring logic as new data comes in
   - Feedback loop design (sales input → model refinement)
   - Milestone triggers for re-scoring

3. **Segment-Specific Campaign Recommendations**
   - Recommended campaigns per segment/tier
   - Channel and tactic recommendations
   - Sequencing: what to run first, why, expected impact
   - Budget allocation guidance (directional, not precise)

4. **Measurement Framework**
   - KPIs per segment and tier
   - Reporting cadence recommendation
   - Dashboard/report specifications
   - Success metrics for the 90-day period

5. **Phased Execution Plan**
   - Phase 1 (Days 1-30): Foundation and quick wins
   - Phase 2 (Days 31-60): Scale and optimize
   - Phase 3 (Days 61-90): Expand and measure
   - Dependencies between phases
   - Resource requirements per phase

**Output Format**: Roadmap document (Word/PDF) with timeline visualization

**Acceptance Criteria**:
- [ ] Roadmap is sequenced with clear phase gates
- [ ] Dependencies are identified and documented
- [ ] Success metrics are specific and measurable
- [ ] Recommendations are actionable by CK's team without Provider involvement

---

## 4. Open Questions

> **[ACTION REQUIRED]**: Resolve these during kickoff and data audit

- [ ] How many active pipelines exist in HubSpot?
- [ ] Are deal stages consistent across the 24-month period, or were they changed?
- [ ] What CRM hygiene level should we expect? (e.g., % of deals with complete data)
- [ ] Does CK have existing ICP documentation or personas?
- [ ] Who are the 2-3 stakeholders for win/loss driver interviews?
- [ ] What is CK's target account volume capacity (how many accounts can they actively work)?
- [ ] Are there verticals or segments CK has already decided to exit or enter?
- [ ] What campaign infrastructure exists (email, ads, outbound tooling)?
- [ ] Does CK want the target list sourced only from existing HubSpot data, or supplemented with external prospecting?

---

## 5. Timeline

| Week | Focus | Milestone |
|------|-------|-----------|
| 1 | Kickoff, data audit, stakeholder interviews scheduled | Data requirements confirmed |
| 2 | Data cleaning, exploratory analysis, first interviews | Clean dataset ready |
| 3-4 | Win/loss analysis, pattern identification | D1 draft complete |
| 5 | Segmentation modeling, ICP definition | D2 draft complete |
| 6 | Account scoring, list generation | D3 draft complete |
| 7 | Roadmap development, cross-deliverable QA | D4 draft complete |
| 8 | Client review, revisions, final delivery | All deliverables final |

---

## 6. Risks and Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| Insufficient deal data (<50 closed deals) | Weak statistical patterns | Supplement with qualitative interviews, caveat findings |
| Inconsistent HubSpot hygiene | Missing fields reduce analysis depth | Document coverage rates, work with available data, flag gaps |
| Deal stage changes during analysis period | Skewed conversion analysis | Map historical stages to current, document mapping |
| Limited buyer title/role data | Weaker persona analysis | Use company-level patterns as primary, personas as secondary |
| Stakeholder availability | Delayed qualitative validation | Schedule interviews in Week 1, have backup async survey |
