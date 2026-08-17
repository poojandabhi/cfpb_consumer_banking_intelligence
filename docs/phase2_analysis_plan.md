# Phase 2 — Analytical Layer

## Objective

Convert the curated CFPB complaint dataset into reusable analytical tables for business intelligence and advanced analysis.

## Outputs

### Data profiling
- row and column counts
- date coverage
- uniqueness checks
- null rates
- narrative availability
- response timeliness
- top products, issues, and companies

### DuckDB views
- `v_monthly_trend`
- `v_product_summary`
- `v_issue_summary`
- `v_company_summary_enhanced`
- `v_company_monthly`
- `v_state_summary`
- `v_submission_channel`
- `v_response_type`
- `v_emerging_issue_monthly`
- `v_yearly_product`

### Power BI exports
CSV exports are generated under:

`data/processed/powerbi/`

These are intermediate dashboard-ready tables. Later, Power BI can connect directly to a stable semantic layer if preferred.

## Analytical caution

Company complaint counts remain raw counts at this stage. They must not be presented as a normalized company-quality ranking until an exposure denominator is introduced.
