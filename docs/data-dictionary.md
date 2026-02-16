# HubSpot Data Dictionary

> **Status**: TEMPLATE — Update with actual field names after data export received
> **Last Updated**: 2026-02-15

---

## Deals

| HubSpot Property | Analysis Field Name | Type | Description | Notes |
|------------------|-------------------|------|-------------|-------|
| `dealname` | `deal_name` | String | Name of the deal | |
| `dealstage` | `deal_stage` | String | Current stage in pipeline | Map to standardized stages |
| `pipeline` | `pipeline` | String | Pipeline name | Check if multiple pipelines exist |
| `amount` | `deal_amount` | Numeric | Deal value | Check currency, null rate |
| `createdate` | `created_date` | Date | When deal was created | |
| `closedate` | `close_date` | Date | When deal was closed (won or lost) | May be null for open deals |
| `hs_date_entered_*` | `stage_entry_*` | Date | Date entered each stage | Used for velocity analysis |
| `hubspot_owner_id` | `deal_owner` | String | Deal owner / sales rep | Map to owner names |
| `hs_analytics_source` | `deal_source` | String | Original traffic source | |
| `closed_lost_reason` | `loss_reason` | String | Why deal was lost | May be free-text or picklist |
| `closed_won_reason` | `win_reason` | String | Why deal was won | May not exist |
| TBD | `vertical` | String | Industry vertical | May come from associated company |
| TBD | `company_size` | String | Company size band | May come from associated company |

## Companies

| HubSpot Property | Analysis Field Name | Type | Description | Notes |
|------------------|-------------------|------|-------------|-------|
| `name` | `company_name` | String | Company name | |
| `domain` | `domain` | String | Company website domain | Use for dedup |
| `industry` | `industry` | String | Industry classification | Check picklist values |
| `numberofemployees` | `employee_count` | Numeric | Number of employees | |
| `annualrevenue` | `annual_revenue` | Numeric | Annual revenue | May be estimated |
| `city` | `city` | String | Company city | |
| `state` | `state` | String | Company state/region | |
| `country` | `country` | String | Company country | |
| `lifecyclestage` | `lifecycle_stage` | String | HubSpot lifecycle stage | |
| `hs_analytics_source` | `company_source` | String | Original source | |

## Contacts

| HubSpot Property | Analysis Field Name | Type | Description | Notes |
|------------------|-------------------|------|-------------|-------|
| `firstname` | `first_name` | String | Contact first name | |
| `lastname` | `last_name` | String | Contact last name | |
| `jobtitle` | `job_title` | String | Contact's job title | Key for buyer persona analysis |
| `email` | `email` | String | Contact email | |
| `associatedcompanyid` | `company_id` | String | Linked company | |
| `lifecyclestage` | `contact_lifecycle` | String | Contact lifecycle stage | |
| `hs_analytics_source` | `contact_source` | String | Original source | |

## Pipeline Stages

> **[ACTION REQUIRED]**: Populate after receiving pipeline configuration

| Stage Name | Stage Order | Stage Type | Probability | Notes |
|------------|-------------|------------|-------------|-------|
| TBD | 1 | Open | TBD | |
| TBD | 2 | Open | TBD | |
| TBD | 3 | Open | TBD | |
| Closed Won | N | Won | 100% | |
| Closed Lost | N+1 | Lost | 0% | |

---

## Company Size Bands

> Standardized bands for analysis. Map raw employee_count to these bands.

| Band | Employee Range | Label |
|------|---------------|-------|
| 1 | 1-10 | Micro |
| 2 | 11-50 | Small |
| 3 | 51-200 | Mid-Market |
| 4 | 201-1000 | Upper Mid-Market |
| 5 | 1001-5000 | Enterprise |
| 6 | 5001+ | Large Enterprise |

---

## Data Quality Notes

| Field | Coverage Rate | Notes |
|-------|--------------|-------|
| TBD | TBD | Populate after data audit |
