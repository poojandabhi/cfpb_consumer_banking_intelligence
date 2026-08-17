# CFPB Consumer Banking Complaint & Risk Intelligence

A production-style data analytics portfolio project using the U.S. Consumer Financial Protection Bureau's public Consumer Complaint Database.

## Business objective

Build a refreshable analytics system that identifies:

- complaint volume and growth
- high-friction products and issues
- company response performance
- geographic concentration
- emerging complaint themes
- complaint narrative topics
- operational and reputational risk signals

## Data source

Primary source: Consumer Financial Protection Bureau Consumer Complaint Database.

Official bulk file:
`https://files.consumerfinance.gov/ccdb/complaints.csv.zip`

The project treats the CFPB data as complaint intelligence rather than a statistically representative measure of total market harm or company quality.

## Planned stack

Python | SQL | DuckDB | Power BI | NLP

## Project phases

1. Data ingestion and validation
2. Cleaning and normalization
3. DuckDB analytics layer
4. KPI and business analysis
5. Complaint narrative NLP
6. Power BI semantic model and dashboard
7. Automated refresh pipeline
8. Portfolio case-study page
