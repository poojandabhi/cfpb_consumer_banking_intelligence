from pathlib import Path
import json
import duckdb

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "config" / "settings.json"
EXPORT_DIR = ROOT / "data" / "processed" / "powerbi"

EXPORTS = {
    "monthly_trend.csv": "SELECT * FROM v_monthly_trend ORDER BY month",
    "product_summary.csv": "SELECT * FROM v_product_summary",
    "issue_summary.csv": "SELECT * FROM v_issue_summary",
    "company_summary.csv": "SELECT * FROM v_company_summary_enhanced",
    "company_monthly.csv": "SELECT * FROM v_company_monthly",
    "state_summary.csv": "SELECT * FROM v_state_summary",
    "submission_channel.csv": "SELECT * FROM v_submission_channel",
    "response_type.csv": "SELECT * FROM v_response_type",
    "emerging_issue_monthly.csv": "SELECT * FROM v_emerging_issue_monthly",
    "yearly_product.csv": "SELECT * FROM v_yearly_product",
}

def load_config():
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

def main():
    cfg = load_config()
    db_path = ROOT / "data" / "processed" / cfg["duckdb_filename"]

    if not db_path.exists():
        raise FileNotFoundError(
            f"Missing {db_path}. Run src/ingestion/load_duckdb.py first."
        )

    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(db_path), read_only=True)

    for filename, query in EXPORTS.items():
        output = EXPORT_DIR / filename
        df = con.execute(query).df()
        df.to_csv(output, index=False)
        print(f"{filename:30} {len(df):>10,} rows")

    con.close()
    print(f"\nPower BI exports saved to: {EXPORT_DIR}")

if __name__ == "__main__":
    main()
