import sqlite3
import pandas as pd
from datetime import datetime

print("=" * 50)
print("GENERATING JOB MARKET REPORT")
print("=" * 50)

# --- READ FROM DATABASE ---
print("\n[1/4] Loading data from database...")

conn = sqlite3.connect("job_market.db")
df = pd.read_sql("SELECT * FROM labour_market ORDER BY date ASC", conn)
conn.close()

df["date"] = pd.to_datetime(df["date"])

province_cols = [
    "labour_shortage_ontario",
    "labour_shortage_bc",
    "labour_shortage_quebec",
    "labour_shortage_prairies",
    "labour_shortage_atlantic"
]

print(f"    Loaded {len(df)} rows")

# --- CALCULATE INSIGHTS ---
print("[2/4] Calculating insights...")

df_provinces = df[["date"] + province_cols].dropna()
latest = df_provinces.iloc[-1]
previous = df_provinces.iloc[-2]
latest_date = latest["date"].strftime("%B %Y")

tightest_province = max(province_cols, key=lambda c: latest[c])
loosest_province  = min(province_cols, key=lambda c: latest[c])

clean_name = lambda c: c.replace("labour_shortage_", "").replace("_", " ").title()

print(f"    Latest data  : {latest_date}")
print(f"    Tightest market : {clean_name(tightest_province)} ({latest[tightest_province]:.1f}%)")
print(f"    Loosest market  : {clean_name(loosest_province)} ({latest[loosest_province]:.1f}%)")

# --- BUILD EXCEL REPORT ---
print("[3/4] Building Excel report...")

report_date = datetime.now().strftime("%Y-%m-%d")
filename = f"canadian_job_market_{report_date}.xlsx"

writer = pd.ExcelWriter(filename, engine="openpyxl")

# Sheet 1 — Executive Summary
summary_data = {
    "Metric": [
        "Report Date",
        "Latest Data Period",
        "Tightest Labour Market (highest shortage)",
        "Shortage Rate — Tightest",
        "Loosest Labour Market (lowest shortage)",
        "Shortage Rate — Loosest",
        "Ontario Shortage Rate",
        "BC Shortage Rate",
        "Quebec Shortage Rate",
        "Prairies Shortage Rate",
        "Atlantic Shortage Rate",
    ],
    "Value": [
        report_date,
        latest_date,
        clean_name(tightest_province),
        f"{latest[tightest_province]:.1f}%",
        clean_name(loosest_province),
        f"{latest[loosest_province]:.1f}%",
        f"{latest['labour_shortage_ontario']:.1f}%",
        f"{latest['labour_shortage_bc']:.1f}%",
        f"{latest['labour_shortage_quebec']:.1f}%",
        f"{latest['labour_shortage_prairies']:.1f}%",
        f"{latest['labour_shortage_atlantic']:.1f}%",
    ]
}

df_summary = pd.DataFrame(summary_data)
df_summary.to_excel(writer, sheet_name="Executive Summary", index=False)

# Sheet 2 — Province Trends
df_provinces_export = df_provinces.copy()
df_provinces_export["date"] = df_provinces_export["date"].dt.strftime("%Y-%m-%d")
df_provinces_export.columns = [
    "Date",
    "Ontario (%)",
    "British Columbia (%)",
    "Quebec (%)",
    "Prairies (%)",
    "Atlantic (%)"
]
df_provinces_export.to_excel(writer, sheet_name="Province Trends", index=False)

# Sheet 3 — Month over Month Changes
df_changes = df_provinces.copy()
for col in province_cols:
    df_changes[f"change_{col}"] = df_changes[col].diff().round(2)

df_changes = df_changes.dropna()
df_changes["date"] = df_changes["date"].dt.strftime("%Y-%m-%d")
df_changes.to_excel(writer, sheet_name="Period Changes", index=False)

writer.close()

print(f"[4/4] Report saved: {filename}")
print("\n" + "=" * 50)
print("Done! Open the Excel file in your project folder.")
print("=" * 50)