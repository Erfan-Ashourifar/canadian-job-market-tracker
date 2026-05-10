import requests
import pandas as pd
import sqlite3
from dotenv import load_dotenv

load_dotenv()

print("=" * 50)
print("CANADIAN JOB MARKET TRACKER PIPELINE")
print("=" * 50)

# --- SERIES TO FETCH ---
series_list = {
    "EPS_UNEMPLOYMENT"       : "unemployment_index",
    "ATOM_V41693242"         : "inflation_rate",
    "STATIC_ATABLE_V39079"   : "policy_interest_rate",
    "BOS_LS_ON"              : "labour_shortage_ontario",
    "BOS_LS_BC"              : "labour_shortage_bc",
    "BOS_LS_QC"              : "labour_shortage_quebec",
    "BOS_LS_PR"              : "labour_shortage_prairies",
    "BOS_LS_AT"              : "labour_shortage_atlantic",
}

# --- FETCH ALL SERIES ---
print("\n[1/3] Fetching data from Bank of Canada...")

all_data = {}

for series_code, friendly_name in series_list.items():
    url = f"https://www.bankofcanada.ca/valet/observations/{series_code}/json"
    response = requests.get(url, timeout=30)
    data = response.json()

    if "observations" not in data:
        print(f"    SKIPPED {series_code} — not found")
        continue

    rows = []
    for item in data["observations"]:
        date = item["d"]
        value = item[series_code]["v"]
        rows.append({"date": date, friendly_name: value})

    df_series = pd.DataFrame(rows)
    df_series["date"] = pd.to_datetime(df_series["date"])
    df_series[friendly_name] = pd.to_numeric(df_series[friendly_name], errors="coerce")

    all_data[friendly_name] = df_series
    print(f"    OK  {friendly_name}: {len(df_series)} rows")

# --- MERGE ALL INTO ONE TABLE ---
print("\n[2/3] Merging all series into one table...")

from functools import reduce
dfs = list(all_data.values())
df_merged = reduce(lambda left, right: pd.merge(left, right, on="date", how="outer"), dfs)
df_merged = df_merged.sort_values("date")

print(f"    Merged table: {len(df_merged)} rows x {len(df_merged.columns)} columns")
print(df_merged.tail(5).to_string(index=False))

# --- SAVE TO SQLITE ---
print("\n[3/3] Saving to database...")

conn = sqlite3.connect("job_market.db")

df_merged["date"] = df_merged["date"].astype(str)
df_merged.to_sql("labour_market", conn, if_exists="replace", index=False)

conn.commit()
conn.close()

print(f"    Saved to job_market.db")
print("\n" + "=" * 50)
print("Pipeline complete!")
print("=" * 50)