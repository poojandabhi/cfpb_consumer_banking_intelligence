from pathlib import Path
import json
import duckdb

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "config" / "settings.json"
CENSUS_PATH = ROOT / "data" / "interim" / "census_state_population_2025.csv"

def load_config():
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

def main():
    cfg = load_config()
    db_path = ROOT / "data" / "processed" / cfg["duckdb_filename"]

    if not db_path.exists():
        raise FileNotFoundError(f"Missing {db_path}")
    if not CENSUS_PATH.exists():
        raise FileNotFoundError(
            f"Missing {CENSUS_PATH}. Run download_census_population.py first."
        )

    con = duckdb.connect(str(db_path))

    con.execute(f"""
    CREATE OR REPLACE TABLE census_state_population AS
    SELECT *
    FROM read_csv_auto('{CENSUS_PATH.as_posix()}', header=true)
    """)

    con.execute("""
    CREATE OR REPLACE VIEW v_data_cutoff AS
    SELECT
        MAX(date_received) AS data_through_date,
        DATE_TRUNC('month', MAX(date_received)) AS current_partial_month,
        DATE_TRUNC('month', MAX(date_received)) - INTERVAL 1 MONTH AS latest_complete_month
    FROM complaints
    """)

    con.execute("""
    CREATE OR REPLACE VIEW v_complaints_enriched AS
    SELECT
        c.*,
        CASE
            WHEN LOWER(product) LIKE '%credit reporting%'
              OR LOWER(product) LIKE '%consumer reports%'
                THEN 'Credit Reporting & Consumer Reports'
            WHEN LOWER(product) LIKE '%debt collection%'
                THEN 'Debt Collection'
            WHEN LOWER(product) LIKE '%mortgage%'
                THEN 'Mortgage'
            WHEN LOWER(product) LIKE '%checking%'
              OR LOWER(product) LIKE '%savings%'
              OR LOWER(product) LIKE '%bank account%'
                THEN 'Checking & Savings'
            WHEN LOWER(product) LIKE '%credit card%'
              OR LOWER(product) LIKE '%prepaid%'
                THEN 'Cards & Prepaid'
            WHEN LOWER(product) LIKE '%money transfer%'
              OR LOWER(product) LIKE '%virtual currency%'
                THEN 'Money Transfer & Digital Payments'
            WHEN LOWER(product) LIKE '%student loan%'
                THEN 'Student Loans'
            WHEN LOWER(product) LIKE '%vehicle%'
                THEN 'Vehicle Finance'
            WHEN LOWER(product) LIKE '%payday%'
              OR LOWER(product) LIKE '%title loan%'
              OR LOWER(product) LIKE '%personal loan%'
                THEN 'Payday, Title & Personal Loans'
            ELSE product
        END AS product_family,
        CASE
            WHEN received_month_start < DATE_TRUNC('month', (SELECT MAX(date_received) FROM complaints))
            THEN TRUE ELSE FALSE
        END AS is_complete_month
    FROM complaints c
    """)

    con.execute("""
    CREATE OR REPLACE VIEW v_monthly_trend_complete AS
    WITH monthly AS (
        SELECT
            received_month_start AS month,
            COUNT(*) AS complaints,
            COUNT(DISTINCT company) AS active_companies,
            AVG(CASE WHEN is_timely_response THEN 1.0 ELSE 0.0 END) AS timely_response_rate,
            AVG(CASE WHEN has_narrative THEN 1.0 ELSE 0.0 END) AS narrative_rate
        FROM v_complaints_enriched
        WHERE is_complete_month
        GROUP BY 1
    )
    SELECT
        month,
        complaints,
        active_companies,
        timely_response_rate,
        narrative_rate,
        complaints - LAG(complaints) OVER (ORDER BY month) AS mom_change,
        CASE WHEN LAG(complaints) OVER (ORDER BY month) > 0
             THEN (complaints - LAG(complaints) OVER (ORDER BY month))::DOUBLE
                  / LAG(complaints) OVER (ORDER BY month)
        END AS mom_growth_rate,
        complaints - LAG(complaints, 12) OVER (ORDER BY month) AS yoy_change,
        CASE WHEN LAG(complaints, 12) OVER (ORDER BY month) > 0
             THEN (complaints - LAG(complaints, 12) OVER (ORDER BY month))::DOUBLE
                  / LAG(complaints, 12) OVER (ORDER BY month)
        END AS yoy_growth_rate
    FROM monthly
    ORDER BY month
    """)

    con.execute("""
    CREATE OR REPLACE VIEW v_product_family_summary AS
    WITH totals AS (
        SELECT COUNT(*) AS total_complaints FROM v_complaints_enriched
    )
    SELECT
        product_family,
        COUNT(*) AS complaints,
        COUNT(DISTINCT product) AS source_product_labels,
        COUNT(DISTINCT company) AS companies,
        COUNT(DISTINCT issue) AS issues,
        AVG(CASE WHEN is_timely_response THEN 1.0 ELSE 0.0 END) AS timely_response_rate,
        AVG(CASE WHEN has_narrative THEN 1.0 ELSE 0.0 END) AS narrative_rate,
        COUNT(*)::DOUBLE / MAX(t.total_complaints) AS complaint_share
    FROM v_complaints_enriched
    CROSS JOIN totals t
    GROUP BY product_family
    ORDER BY complaints DESC
    """)

    con.execute("""
    CREATE OR REPLACE VIEW v_state_population_normalized AS
    SELECT
        p.state,
        p.state_name,
        p.population,
        COUNT(c.complaint_id) AS complaints_all_time,
        COUNT(c.complaint_id)::DOUBLE / NULLIF(p.population, 0) * 100000
            AS complaints_per_100k_all_time,
        COUNT(c.complaint_id) FILTER (
            WHERE c.date_received >= CURRENT_DATE - INTERVAL 12 MONTH
        ) AS complaints_last_12m,
        COUNT(c.complaint_id) FILTER (
            WHERE c.date_received >= CURRENT_DATE - INTERVAL 12 MONTH
        )::DOUBLE / NULLIF(p.population, 0) * 100000
            AS complaints_per_100k_last_12m,
        AVG(CASE WHEN c.is_timely_response THEN 1.0 ELSE 0.0 END)
            AS timely_response_rate
    FROM census_state_population p
    LEFT JOIN v_complaints_enriched c
        ON c.state = p.state
    WHERE p.state IS NOT NULL
    GROUP BY p.state, p.state_name, p.population
    """)

    con.execute("""
    CREATE OR REPLACE VIEW v_latest_complete_month_issue_growth AS
    WITH cutoff AS (
        SELECT latest_complete_month FROM v_data_cutoff
    ),
    monthly AS (
        SELECT
            received_month_start AS month,
            product_family,
            issue,
            COUNT(*) AS complaints
        FROM v_complaints_enriched
        WHERE is_complete_month
        GROUP BY 1,2,3
    ),
    growth AS (
        SELECT
            month,
            product_family,
            issue,
            complaints,
            LAG(complaints) OVER (
                PARTITION BY product_family, issue ORDER BY month
            ) AS prior_month_complaints
        FROM monthly
    )
    SELECT
        g.month,
        g.product_family,
        g.issue,
        g.complaints,
        g.prior_month_complaints,
        g.complaints - g.prior_month_complaints AS mom_change,
        CASE WHEN g.prior_month_complaints > 0
             THEN (g.complaints - g.prior_month_complaints)::DOUBLE
                  / g.prior_month_complaints
        END AS mom_growth_rate
    FROM growth g
    CROSS JOIN cutoff c
    WHERE g.month = c.latest_complete_month
    """)

    print("\n=== DATA CUTOFF ===")
    print(con.execute("SELECT * FROM v_data_cutoff").df().to_string(index=False))

    print("\n=== PRODUCT FAMILIES ===")
    print(con.execute("""
        SELECT product_family, complaints, complaint_share
        FROM v_product_family_summary
        ORDER BY complaints DESC
    """).df().to_string(index=False))

    print("\n=== TOP STATES PER 100K, LAST 12 MONTHS ===")
    print(con.execute("""
        SELECT state, state_name, population, complaints_last_12m,
               complaints_per_100k_last_12m
        FROM v_state_population_normalized
        WHERE population >= 100000
        ORDER BY complaints_per_100k_last_12m DESC
        LIMIT 15
    """).df().to_string(index=False))

    con.close()

if __name__ == "__main__":
    main()
