# Power BI Dashboard Specification

## Page 1 — Executive Overview

### KPI cards
- Total complaints
- Complaints in latest 12 months
- Latest complete-month complaints
- MoM growth
- YoY growth
- Timely response rate

### Visuals
- Monthly complaint trend
- Product-family share
- Top issues in latest 12 months
- State complaints per 100k
- Data-through date badge

### Required slicers
- Date
- Product family
- State
- Company

## Page 2 — Product & Issue Intelligence

### Visuals
- Product-family complaint trend
- Product × issue matrix
- Latest-12-month issue ranking
- Emerging issues table
- Narrative availability by product family

### Key question
Which products and complaint issues are driving current complaint growth?

## Page 3 — Company Intelligence

### Visuals
- Company complaint trend
- Company × product-family matrix
- Timely-response rate
- Narrative rate
- Latest-12-month complaint volume

### Analytical warning
Raw company complaint volume is not adjusted for customers, accounts, originations, or market share. Do not label this page as a "worst companies" ranking.

## Page 4 — Geographic Intelligence

### Visuals
- Complaints per 100k residents map
- Raw complaints vs per-capita complaints scatter
- State product mix
- State trend
- Top issues by state

### Key question
Where are complaint volumes unusually high after adjusting for population?

## Page 5 — Non-Credit-Reporting Banking View

Exclude:
`Credit Reporting & Consumer Reports`

Focus on:
- Debt Collection
- Cards & Prepaid
- Checking & Savings
- Mortgage
- Money Transfer & Digital Payments
- Student Loans
- Vehicle Finance
- Personal/Payday/Title Loans

This page prevents credit-reporting complaints from overwhelming traditional banking analysis.

## Page 6 — Narrative & Emerging Risk

Built in a later phase.

Planned content:
- top phrases
- topic clusters
- emerging terms
- product-specific narratives
- complaint-theme trend
