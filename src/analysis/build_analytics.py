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

    if not db_path.exists():
        raise FileNotFoundError(
            f"Missing {db_path}. Run src/ingestion/load_duckdb.py first."
        )

    con = duckdb.connect(str(db_path))

    con.execute("""
    CREATE OR REPLACE VIEW v_monthly_trend AS
    WITH monthly AS (
        SELECT
            received_month_start AS month,
            COUNT(*) AS complaints,
            COUNT(DISTINCT company) AS active_companies,
            SUM(CASE WHEN is_timely_response THEN 1 ELSE 0 END) AS timely_responses,
            COUNT(*) FILTER (WHERE timely_response IS NOT NULL) AS responses_with_status,
            SUM(CASE WHEN has_narrative THEN 1 ELSE 0 END) AS narratives
        FROM complaints
        GROUP BY 1
    )
    SELECT
        month,
        complaints,
        active_companies,
        timely_responses,
        responses_with_status,
        narratives,
        CASE
            WHEN responses_with_status = 0 THEN NULL
            ELSE timely_responses::DOUBLE / responses_with_status
        END AS timely_response_rate,
        CASE
            WHEN complaints = 0 THEN NULL
            ELSE narratives::DOUBLE / complaints
        END AS narrative_rate,
        complaints - LAG(complaints) OVER (ORDER BY month) AS mom_change,
        CASE
            WHEN LAG(complaints) OVER (ORDER BY month) = 0 THEN NULL
            ELSE (
                complaints - LAG(complaints) OVER (ORDER BY month)
            )::DOUBLE / LAG(complaints) OVER (ORDER BY month)
        END AS mom_growth_rate,
        complaints - LAG(complaints, 12) OVER (ORDER BY month) AS yoy_change,
        CASE
            WHEN LAG(complaints, 12) OVER (ORDER BY month) = 0 THEN NULL
            ELSE (
                complaints - LAG(complaints, 12) OVER (ORDER BY month)
            )::DOUBLE / LAG(complaints, 12) OVER (ORDER BY month)
        END AS yoy_growth_rate
    FROM monthly
    ORDER BY month
    """)

    con.execute("""
    CREATE OR REPLACE VIEW v_product_summary AS
    WITH base AS (
        SELECT
            product,
            COUNT(*) AS complaints,
            COUNT(DISTINCT company) AS companies,
            SUM(CASE WHEN is_timely_response THEN 1 ELSE 0 END) AS timely_responses,
            COUNT(*) FILTER (WHERE timely_response IS NOT NULL) AS responses_with_status,
            SUM(CASE WHEN has_narrative THEN 1 ELSE 0 END) AS narratives,
            MIN(date_received) AS first_date,
            MAX(date_received) AS latest_date
        FROM complaints
        GROUP BY 1
    ),
    totals AS (
        SELECT COUNT(*) AS total_complaints FROM complaints
    )
    SELECT
        b.*,
        b.complaints::DOUBLE / t.total_complaints AS complaint_share,
        CASE
            WHEN b.responses_with_status = 0 THEN NULL
            ELSE b.timely_responses::DOUBLE / b.responses_with_status
        END AS timely_response_rate,
        CASE
            WHEN b.complaints = 0 THEN NULL
            ELSE b.narratives::DOUBLE / b.complaints
        END AS narrative_rate
    FROM base b
    CROSS JOIN totals t
    ORDER BY complaints DESC
    """)

    con.execute("""
    CREATE OR REPLACE VIEW v_issue_summary AS
    SELECT
        product,
        issue,
        COUNT(*) AS complaints,
        COUNT(DISTINCT company) AS companies,
        AVG(CASE WHEN is_timely_response THEN 1.0 ELSE 0.0 END) AS timely_response_rate,
        AVG(CASE WHEN has_narrative THEN 1.0 ELSE 0.0 END) AS narrative_rate,
        MIN(date_received) AS first_date,
        MAX(date_received) AS latest_date
    FROM complaints
    GROUP BY 1, 2
    ORDER BY complaints DESC
    """)

    con.execute("""
    CREATE OR REPLACE VIEW v_company_summary_enhanced AS
    WITH totals AS (
        SELECT COUNT(*) AS total_complaints FROM complaints
    )
    SELECT
        company,
        COUNT(*) AS complaints,
        COUNT(DISTINCT product) AS products,
        COUNT(DISTINCT issue) AS issues,
        COUNT(DISTINCT state) AS states,
        MIN(date_received) AS first_complaint_date,
        MAX(date_received) AS latest_complaint_date,
        AVG(CASE WHEN is_timely_response THEN 1.0 ELSE 0.0 END) AS timely_response_rate,
        AVG(CASE WHEN has_narrative THEN 1.0 ELSE 0.0 END) AS narrative_rate,
        COUNT(*)::DOUBLE / MAX(t.total_complaints) AS complaint_share
    FROM complaints
    CROSS JOIN totals t
    GROUP BY company
    ORDER BY complaints DESC
    """)

    con.execute("""
    CREATE OR REPLACE VIEW v_company_monthly AS
    SELECT
        received_month_start AS month,
        company,
        product,
        COUNT(*) AS complaints,
        AVG(CASE WHEN is_timely_response THEN 1.0 ELSE 0.0 END) AS timely_response_rate,
        AVG(CASE WHEN has_narrative THEN 1.0 ELSE 0.0 END) AS narrative_rate
    FROM complaints
    GROUP BY 1, 2, 3
    """)

    con.execute("""
    CREATE OR REPLACE VIEW v_state_summary AS
    SELECT
        state,
        COUNT(*) AS complaints,
        COUNT(DISTINCT company) AS companies,
        COUNT(DISTINCT product) AS products,
        AVG(CASE WHEN is_timely_response THEN 1.0 ELSE 0.0 END) AS timely_response_rate,
        AVG(CASE WHEN has_narrative THEN 1.0 ELSE 0.0 END) AS narrative_rate
    FROM complaints
    WHERE state IS NOT NULL
    GROUP BY 1
    ORDER BY complaints DESC
    """)

    con.execute("""
    CREATE OR REPLACE VIEW v_submission_channel AS
    SELECT
        submitted_via,
        COUNT(*) AS complaints,
        AVG(CASE WHEN is_timely_response THEN 1.0 ELSE 0.0 END) AS timely_response_rate
    FROM complaints
    GROUP BY 1
    ORDER BY complaints DESC
    """)

    con.execute("""
    CREATE OR REPLACE VIEW v_response_type AS
    SELECT
        company_response_to_consumer,
        COUNT(*) AS complaints,
        AVG(CASE WHEN is_timely_response THEN 1.0 ELSE 0.0 END) AS timely_response_rate
    FROM complaints
    GROUP BY 1
    ORDER BY complaints DESC
    """)

    con.execute("""
    CREATE OR REPLACE VIEW v_emerging_issue_monthly AS
    WITH monthly AS (
        SELECT
            received_month_start AS month,
            product,
            issue,
            COUNT(*) AS complaints
        FROM complaints
        GROUP BY 1, 2, 3
    )
    SELECT
        month,
        product,
        issue,
        complaints,
        LAG(complaints) OVER (
            PARTITION BY product, issue
            ORDER BY month
        ) AS prior_month_complaints,
        complaints - LAG(complaints) OVER (
            PARTITION BY product, issue
            ORDER BY month
        ) AS mom_change,
        CASE
            WHEN LAG(complaints) OVER (
                PARTITION BY product, issue
                ORDER BY month
            ) = 0 THEN NULL
            ELSE (
                complaints - LAG(complaints) OVER (
                    PARTITION BY product, issue
                    ORDER BY month
                )
            )::DOUBLE
            / LAG(complaints) OVER (
                PARTITION BY product, issue
                ORDER BY month
            )
        END AS mom_growth_rate
    FROM monthly
    """)

    con.execute("""
    CREATE OR REPLACE VIEW v_yearly_product AS
    WITH yearly AS (
        SELECT
            received_year AS year,
            product,
            COUNT(*) AS complaints
        FROM complaints
        GROUP BY 1, 2
    )
    SELECT
        year,
        product,
        complaints,
        LAG(complaints) OVER (
            PARTITION BY product
            ORDER BY year
        ) AS prior_year_complaints,
        CASE
            WHEN LAG(complaints) OVER (
                PARTITION BY product
                ORDER BY year
            ) = 0 THEN NULL
            ELSE (
                complaints - LAG(complaints) OVER (
                    PARTITION BY product
                    ORDER BY year
                )
            )::DOUBLE
            / LAG(complaints) OVER (
                PARTITION BY product
                ORDER BY year
            )
        END AS yoy_growth_rate
    FROM yearly
    """)

    print("Analytics views created:")
    for row in con.execute("""
        SELECT table_name
        FROM information_schema.views
        WHERE table_schema = 'main'
        ORDER BY table_name
    """).fetchall():
        print(f"  - {row[0]}")

    con.close()

if __name__ == "__main__":
    main()
