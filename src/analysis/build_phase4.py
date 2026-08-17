from pathlib import Path
import json
import duckdb

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "config" / "settings.json"

def load_config():
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

def main():
    cfg = load_config()
    db_path = ROOT / "data" / "processed" / cfg["duckdb_filename"]
    con = duckdb.connect(str(db_path))

    con.execute("""
    CREATE OR REPLACE VIEW v_non_credit_reporting_summary AS
    SELECT
        product_family,
        COUNT(*) AS complaints,
        COUNT(DISTINCT company) AS companies,
        COUNT(DISTINCT issue) AS issues,
        AVG(CASE WHEN is_timely_response THEN 1.0 ELSE 0.0 END) AS timely_response_rate,
        AVG(CASE WHEN has_narrative THEN 1.0 ELSE 0.0 END) AS narrative_rate
    FROM v_complaints_enriched
    WHERE product_family <> 'Credit Reporting & Consumer Reports'
    GROUP BY 1
    ORDER BY complaints DESC
    """)

    con.execute("""
    CREATE OR REPLACE VIEW v_latest_12m_product_family AS
    WITH cutoff AS (
        SELECT data_through_date FROM v_data_cutoff
    )
    SELECT
        product_family,
        COUNT(*) AS complaints_last_12m,
        COUNT(DISTINCT company) AS companies_last_12m,
        AVG(CASE WHEN is_timely_response THEN 1.0 ELSE 0.0 END) AS timely_response_rate_last_12m,
        AVG(CASE WHEN has_narrative THEN 1.0 ELSE 0.0 END) AS narrative_rate_last_12m
    FROM v_complaints_enriched, cutoff
    WHERE date_received >= data_through_date - INTERVAL 12 MONTH
    GROUP BY 1
    ORDER BY complaints_last_12m DESC
    """)

    con.execute("""
    CREATE OR REPLACE VIEW v_latest_12m_company AS
    WITH cutoff AS (
        SELECT data_through_date FROM v_data_cutoff
    )
    SELECT
        company,
        product_family,
        COUNT(*) AS complaints_last_12m,
        AVG(CASE WHEN is_timely_response THEN 1.0 ELSE 0.0 END) AS timely_response_rate_last_12m,
        AVG(CASE WHEN has_narrative THEN 1.0 ELSE 0.0 END) AS narrative_rate_last_12m
    FROM v_complaints_enriched, cutoff
    WHERE date_received >= data_through_date - INTERVAL 12 MONTH
    GROUP BY 1,2
    """)

    con.execute("""
    CREATE OR REPLACE VIEW v_latest_12m_issue AS
    WITH cutoff AS (
        SELECT data_through_date FROM v_data_cutoff
    )
    SELECT
        product_family,
        issue,
        COUNT(*) AS complaints_last_12m,
        COUNT(DISTINCT company) AS companies_last_12m
    FROM v_complaints_enriched, cutoff
    WHERE date_received >= data_through_date - INTERVAL 12 MONTH
    GROUP BY 1,2
    ORDER BY complaints_last_12m DESC
    """)

    con.execute("""
    CREATE OR REPLACE VIEW v_dashboard_kpis AS
    WITH cutoff AS (
        SELECT
            data_through_date,
            latest_complete_month
        FROM v_data_cutoff
    ),
    latest_complete AS (
        SELECT complaints, mom_growth_rate, yoy_growth_rate
        FROM v_monthly_trend_complete, cutoff
        WHERE month = latest_complete_month
    ),
    totals AS (
        SELECT
            COUNT(*) AS total_complaints,
            COUNT(DISTINCT company) AS companies,
            AVG(CASE WHEN is_timely_response THEN 1.0 ELSE 0.0 END) AS timely_response_rate,
            AVG(CASE WHEN has_narrative THEN 1.0 ELSE 0.0 END) AS narrative_rate
        FROM v_complaints_enriched
    ),
    latest12 AS (
        SELECT COUNT(*) AS complaints_last_12m
        FROM v_complaints_enriched, cutoff
        WHERE date_received >= data_through_date - INTERVAL 12 MONTH
    )
    SELECT
        t.total_complaints,
        l12.complaints_last_12m,
        t.companies,
        t.timely_response_rate,
        t.narrative_rate,
        lc.complaints AS latest_complete_month_complaints,
        lc.mom_growth_rate AS latest_month_mom_growth_rate,
        lc.yoy_growth_rate AS latest_month_yoy_growth_rate
    FROM totals t
    CROSS JOIN latest12 l12
    CROSS JOIN latest_complete lc
    """)

    print("\n=== DASHBOARD KPIS ===")
    print(con.execute("SELECT * FROM v_dashboard_kpis").df().to_string(index=False))

    print("\n=== NON-CREDIT-REPORTING PRODUCT MIX ===")
    print(con.execute("SELECT * FROM v_non_credit_reporting_summary").df().to_string(index=False))

    con.close()

if __name__ == "__main__":
    main()
