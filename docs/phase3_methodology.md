# Phase 3 — Analytical Corrections and Census Enrichment

## Why this phase is necessary

The Phase 2 profile exposed three analytical risks.

### 1. Partial current month

The source data currently extend only through part of August 2026. Comparing that partial month to a complete July would create a misleading month-over-month decline.

Phase 3 therefore marks complete months and creates trend views that exclude the current partial month.

### 2. Product taxonomy changes

CFPB product labels changed over time. Examples include multiple historical labels for credit reporting and deposit-account complaints.

The project preserves the original `product` value and adds `product_family` for stable longitudinal reporting.

### 3. Raw geographic volume

California, Texas, Florida, and other large states naturally generate high complaint counts partly because they have larger populations.

Phase 3 joins U.S. Census ACS state population data and adds complaints per 100,000 residents.

## Census source

2024 American Community Survey 5-Year Estimates.

Population variable:

`B01003_001E — Total Population`

## Important limitation

Population-normalized complaint rates still do not adjust for:
- product ownership
- number of financial accounts
- lender market share
- internet access
- complaint awareness
- demographic differences
- credit-reporting exposure

These metrics are therefore descriptive indicators, not causal measures of company or state performance.
