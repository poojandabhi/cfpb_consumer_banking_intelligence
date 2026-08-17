from pathlib import Path
import json
import duckdb

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "config" / "settings.json"
EXPORT_DIR = ROOT / "data" / "processed" / "powerbi"

EXPORTS = {
    "dashboard_kpis.csv": "SELECT * FROM v_dashboard_kpis",
    "non_credit_reporting_summary.csv": "SELECT * FROM v_non_credit_reporting_summary",
    "latest_12m_product_family.csv": "SELECT * FROM v_latest_12m_product_family",
    "latest_12m_company.csv": "SELECT * FROM v_latest_12m_company",
    "latest_12m_issue.csv": "SELECT * FROM v_latest_12m_issue",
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
        print(f"{filename:38} {len(df):>10,} rows")

    con.close()

if __name__ == "__main__":
    main()
