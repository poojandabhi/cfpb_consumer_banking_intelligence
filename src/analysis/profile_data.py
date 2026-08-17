from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "config" / "settings.json"

def load_config():
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

def pct(x, total):
    return round((x / total * 100), 2) if total else 0.0

def main():
    cfg = load_config()
    path = ROOT / "data" / "processed" / cfg["curated_filename"]

    if not path.exists():
        raise FileNotFoundError(
            f"Missing {path}. Run src/cleaning/prepare_complaints.py first."
        )

    df = pd.read_parquet(path)
    total = len(df)

    print("\n=== CFPB DATA PROFILE ===")
    print(f"Rows: {total:,}")
    print(f"Columns: {len(df.columns):,}")
    print(f"Date range: {df['date_received'].min().date()} -> {df['date_received'].max().date()}")
    print(f"Unique complaint IDs: {df['complaint_id'].nunique():,}")
    print(f"Unique companies: {df['company'].nunique(dropna=True):,}")
    print(f"Unique products: {df['product'].nunique(dropna=True):,}")
    print(f"Unique issues: {df['issue'].nunique(dropna=True):,}")

    print("\n=== DATA QUALITY ===")
    for col in [
        "product",
        "issue",
        "company",
        "state",
        "timely_response",
        "consumer_complaint_narrative",
    ]:
        if col in df.columns:
            missing = df[col].isna().sum()
            print(f"{col:32} missing={missing:,} ({pct(missing, total)}%)")

    if "has_narrative" in df.columns:
        narrative_count = int(df["has_narrative"].sum())
        print(f"\nNarratives available: {narrative_count:,} ({pct(narrative_count, total)}%)")

    if "is_timely_response" in df.columns:
        timely_count = int(df["is_timely_response"].sum())
        print(f"Timely responses: {timely_count:,} ({pct(timely_count, total)}%)")

    print("\n=== TOP PRODUCTS ===")
    print(df["product"].value_counts(dropna=False).head(15).to_string())

    print("\n=== TOP ISSUES ===")
    print(df["issue"].value_counts(dropna=False).head(15).to_string())

    print("\n=== TOP COMPANIES ===")
    print(df["company"].value_counts(dropna=False).head(20).to_string())

    print("\n=== RECENT MONTHS ===")
    recent = (
        df.groupby("received_month_start", dropna=False)
          .size()
          .rename("complaints")
          .reset_index()
          .sort_values("received_month_start", ascending=False)
          .head(12)
    )
    print(recent.to_string(index=False))

if __name__ == "__main__":
    main()
