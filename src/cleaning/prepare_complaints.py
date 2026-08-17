from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "config" / "settings.json"

COLUMN_MAP = {
    "Date received": "date_received",
    "Product": "product",
    "Sub-product": "sub_product",
    "Issue": "issue",
    "Sub-issue": "sub_issue",
    "Consumer complaint narrative": "consumer_complaint_narrative",
    "Company public response": "company_public_response",
    "Company": "company",
    "State": "state",
    "ZIP code": "zip_code",
    "Tags": "tags",
    "Consumer consent provided?": "consumer_consent_provided",
    "Submitted via": "submitted_via",
    "Date sent to company": "date_sent_to_company",
    "Company response to consumer": "company_response_to_consumer",
    "Timely response?": "timely_response",
    "Consumer disputed?": "consumer_disputed",
    "Complaint ID": "complaint_id",
}

def load_config():
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

def main():
    cfg = load_config()
    source = ROOT / "data" / "raw" / cfg["raw_filename"]
    destination = ROOT / "data" / "processed" / cfg["curated_filename"]

    df = pd.read_csv(source, compression="zip", low_memory=False)
    df = df.rename(columns={k: v for k, v in COLUMN_MAP.items() if k in df.columns})

    required = [
        "complaint_id",
        "date_received",
        "product",
        "issue",
        "company",
        "timely_response",
    ]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    df["date_received"] = pd.to_datetime(df["date_received"], errors="coerce")
    if "date_sent_to_company" in df.columns:
        df["date_sent_to_company"] = pd.to_datetime(df["date_sent_to_company"], errors="coerce")

    df = df.dropna(subset=["complaint_id", "date_received"])
    df = df.drop_duplicates(subset=["complaint_id"], keep="last")

    df["complaint_id"] = df["complaint_id"].astype("int64")
    df["received_year"] = df["date_received"].dt.year
    df["received_quarter"] = df["date_received"].dt.to_period("Q").astype(str)
    df["received_month"] = df["date_received"].dt.to_period("M").astype(str)
    df["received_month_start"] = df["date_received"].dt.to_period("M").dt.to_timestamp()
    df["has_narrative"] = (
        df.get("consumer_complaint_narrative", pd.Series(index=df.index, dtype="object"))
        .fillna("")
        .str.strip()
        .ne("")
    )
    df["is_timely_response"] = df["timely_response"].eq("Yes")

    if "date_sent_to_company" in df.columns:
        df["days_to_send"] = (df["date_sent_to_company"] - df["date_received"]).dt.days

    sub_issue = df["sub_issue"] if "sub_issue" in df.columns else pd.Series("", index=df.index)
    df["product_issue_key"] = (
        df["product"].fillna("Unknown").astype(str)
        + " | "
        + df["issue"].fillna("Unknown").astype(str)
        + " | "
        + sub_issue.fillna("").astype(str)
    )

    destination.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(destination, index=False)

    print(f"Rows: {len(df):,}")
    print(f"Date range: {df['date_received'].min().date()} to {df['date_received'].max().date()}")
    print(f"Saved: {destination}")

if __name__ == "__main__":
    main()
