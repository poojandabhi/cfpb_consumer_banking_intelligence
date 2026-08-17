from pathlib import Path
from io import BytesIO

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "interim" / "census_state_population_2025.csv"

URL = (
    "https://www2.census.gov/programs-surveys/popest/"
    "datasets/2020-2025/state/totals/NST-EST2025-ALLDATA.csv"
)

FIPS_TO_ABBR = {
    1:"AL", 2:"AK", 4:"AZ", 5:"AR", 6:"CA", 8:"CO", 9:"CT", 10:"DE",
    11:"DC", 12:"FL", 13:"GA", 15:"HI", 16:"ID", 17:"IL", 18:"IN", 19:"IA",
    20:"KS", 21:"KY", 22:"LA", 23:"ME", 24:"MD", 25:"MA", 26:"MI", 27:"MN",
    28:"MS", 29:"MO", 30:"MT", 31:"NE", 32:"NV", 33:"NH", 34:"NJ", 35:"NM",
    36:"NY", 37:"NC", 38:"ND", 39:"OH", 40:"OK", 41:"OR", 42:"PA", 44:"RI",
    45:"SC", 46:"SD", 47:"TN", 48:"TX", 49:"UT", 50:"VT", 51:"VA", 53:"WA",
    54:"WV", 55:"WI", 56:"WY", 72:"PR"
}

def main():
    response = requests.get(URL, timeout=120)
    response.raise_for_status()

    df = pd.read_csv(BytesIO(response.content))

    required = ["STATE", "NAME", "POPESTIMATE2025"]

    missing = [col for col in required if col not in df.columns]
    if missing:
        raise ValueError(
            f"Expected Census columns missing: {missing}\n"
            f"Available columns: {df.columns.tolist()}"
        )

    df = df[df["STATE"].isin(FIPS_TO_ABBR.keys())].copy()

    df["state"] = df["STATE"].map(FIPS_TO_ABBR)
    df["state_name"] = df["NAME"]
    df["state_fips"] = df["STATE"].astype(int)
    df["population"] = pd.to_numeric(
        df["POPESTIMATE2025"],
        errors="coerce"
    )

    df = df[
        ["state", "state_name", "state_fips", "population"]
    ].dropna(subset=["state", "population"])

    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)

    print("\n=== CENSUS POPULATION DATA ===")
    print(f"Rows: {len(df):,}")
    print(f"Population year: 2025")
    print(df.head(10).to_string(index=False))

    print(f"\nSaved: {OUT}")

if __name__ == "__main__":
    main()