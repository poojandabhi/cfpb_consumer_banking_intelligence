from pathlib import Path
import json
import duckdb

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "config" / "settings.json"
EXPORT_DIR = ROOT / "data" / "processed" / "powerbi"

EXPORTS = {
    "data_cutoff.csv": "SELECT * FROM v_data_cutoff",
    "monthly_trend_complete.csv": "SELECT * FROM v_monthly_trend_complete ORDER BY month",
    "product_family_summary.csv": "SELECT * FROM v_product_family_summary",
    "state_population_normalized.csv": "SELECT * FROM v_state_population_normalized",
    "latest_complete_month_issue_growth.csv":
        "SELECT * FROM v_latest_complete_month_issue_growth ORDER BY complaints DESC",
}

def load_config():
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

def main():
    cfg = load_config()
    db_path = ROOT / "data" / "processed" / cfg["duckdb_filename"]
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)

    con = duckdb.connect(str(db_path), read_only=True)
    for filename, sql in EXPORTS.items():
        df = con.execute(sql).df()
        out = EXPORT_DIR / filename
        df.to_csv(out, index=False)
        print(f"{filename:42} {len(df):>8,} rows")
    con.close()

if __name__ == "__main__":
    main()
