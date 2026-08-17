# Methodology

## Layer 1 — Source

Download the official CFPB bulk complaint file.

## Layer 2 — Raw

Preserve source fields without analytical transformations.

## Layer 3 — Curated

Normalize column names, parse dates, remove exact duplicate complaint IDs, standardize missing values, and derive analytical fields.

## Layer 4 — Analytics database

Load curated data into DuckDB and create reusable SQL views for:

- monthly complaint trends
- product performance
- issue performance
- company response performance
- geographic trends
- narrative coverage

## Layer 5 — Advanced analytics

Use public consumer narratives for NLP after data-quality checks. Planned methods include:

- text normalization
- keyword/phrase analysis
- TF-IDF
- topic clustering
- emerging-term analysis

## Layer 6 — BI

Build a Power BI model using curated tables and aggregate views.

## Data interpretation

Complaint data are observational reports submitted to the CFPB. They are not a random sample of all customers and should not be interpreted as direct measures of prevalence, misconduct, or company quality without exposure context.
