from pathlib import Path
import json
import duckdb

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "config" / "settings.json"

def load_config():
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

def main():
    cfg = load_config()
    parquet_path = ROOT / "data" / "processed" / cfg["curated_filename"]
    db_path = ROOT / "data" / "processed" / cfg["duckdb_filename"]

    con = duckdb.connect(str(db_path))

    con.execute(
        f"""
        CREATE OR REPLACE TABLE complaints AS
        SELECT *
        FROM read_parquet('{parquet_path.as_posix()}')
        """
    )

    con.execute(
        """
        CREATE OR REPLACE VIEW v_monthly_complaints AS
        SELECT
            received_month_start AS month,
            COUNT(*) AS complaints,
            COUNT(DISTINCT company) AS companies,
            AVG(CASE WHEN is_timely_response THEN 1.0 ELSE 0.0 END) AS timely_response_rate,
            AVG(CASE WHEN has_narrative THEN 1.0 ELSE 0.0 END) AS narrative_rate
        FROM complaints
        GROUP BY 1
        ORDER BY 1
        """
    )

    con.execute(
        """
        CREATE OR REPLACE VIEW v_product_monthly AS
        SELECT
            received_month_start AS month,
            product,
            COUNT(*) AS complaints,
            AVG(CASE WHEN is_timely_response THEN 1.0 ELSE 0.0 END) AS timely_response_rate
        FROM complaints
        GROUP BY 1, 2
        """
    )

    con.execute(
        """
        CREATE OR REPLACE VIEW v_company_summary AS
        SELECT
            company,
            COUNT(*) AS complaints,
            MIN(date_received) AS first_complaint_date,
            MAX(date_received) AS latest_complaint_date,
            AVG(CASE WHEN is_timely_response THEN 1.0 ELSE 0.0 END) AS timely_response_rate,
            AVG(CASE WHEN has_narrative THEN 1.0 ELSE 0.0 END) AS narrative_rate
        FROM complaints
        GROUP BY 1
        """
    )

    con.close()
    print(f"Created analytics database: {db_path}")

if __name__ == "__main__":
    main()
