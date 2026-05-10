import sqlite3
import pandas as pd
from datetime import datetime

print("=" * 50)
print("GENERATING CANADIAN FINANCIAL MARKET REPORT")
print("=" * 50)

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

df_provinces  = df[["date"] + province_cols].dropna()
df_inflation  = df[["date", "inflation_rate"]].dropna()
df_rate       = df[["date", "policy_interest_rate"]].dropna()

latest_province  = df_provinces.iloc[-1]
latest_inflation = df_inflation.iloc[-1]
latest_rate      = df_rate.iloc[-1]
prev_inflation   = df_inflation.iloc[-2]

clean_name = lambda c: c.replace("labour_shortage_", "").replace("_", " ").title()

tightest = max(province_cols, key=lambda c: latest_province[c])
loosest  = min(province_cols, key=lambda c: latest_province[c])

inflation_change = round(latest_inflation["inflation_rate"] - prev_inflation["inflation_rate"], 2)
inflation_trend  = "UP ▲" if inflation_change > 0 else "DOWN ▼" if inflation_change < 0 else "UNCHANGED"

print(f"    Latest inflation     : {latest_inflation['inflation_rate']}%")
print(f"    Inflation trend      : {inflation_trend}")
print(f"    Policy interest rate : {latest_rate['policy_interest_rate']}%")
print(f"    Tightest market      : {clean_name(tightest)} ({latest_province[tightest]:.1f}%)")
print(f"    Loosest market       : {clean_name(loosest)} ({latest_province[loosest]:.1f}%)")

# --- BUILD EXCEL REPORT ---
print("[3/4] Building Excel report...")

report_date = datetime.now().strftime("%Y-%m-%d")
filename = f"canadian_financial_monitor_{report_date}.xlsx"

writer = pd.ExcelWriter(filename, engine="openpyxl")

# Sheet 1 — Executive Summary
summary_data = {
    "Metric": [
        "Report Date",
        "Latest Inflation Rate",
        "Inflation Trend (vs previous month)",
        "Bank of Canada Policy Rate",
        "Tightest Labour Market",
        "Tightest — Shortage Rate",
        "Loosest Labour Market",
        "Loosest — Shortage Rate",
        "Ontario Shortage Rate",
        "BC Shortage Rate",
        "Quebec Shortage Rate",
        "Prairies Shortage Rate",
        "Atlantic Shortage Rate",
    ],
    "Value": [
        report_date,
        f"{latest_inflation['inflation_rate']}%",
        f"{inflation_trend} ({inflation_change:+.2f}%)",
        f"{latest_rate['policy_interest_rate']}%",
        clean_name(tightest),
        f"{latest_province[tightest]:.1f}%",
        clean_name(loosest),
        f"{latest_province[loosest]:.1f}%",
        f"{latest_province['labour_shortage_ontario']:.1f}%",
        f"{latest_province['labour_shortage_bc']:.1f}%",
        f"{latest_province['labour_shortage_quebec']:.1f}%",
        f"{latest_province['labour_shortage_prairies']:.1f}%",
        f"{latest_province['labour_shortage_atlantic']:.1f}%",
    ]
}

df_summary = pd.DataFrame(summary_data)
df_summary.to_excel(writer, sheet_name="Executive Summary", index=False)

# Sheet 2 — Inflation and Interest Rate
df_macro = df[["date", "inflation_rate", "policy_interest_rate"]].dropna(subset=["inflation_rate"])
df_macro = df_macro.tail(36).copy()
df_macro["date"] = df_macro["date"].dt.strftime("%Y-%m-%d")
df_macro.columns = ["Date", "Inflation Rate (%)", "Policy Interest Rate (%)"]
df_macro.to_excel(writer, sheet_name="Macro Indicators", index=False)

# Sheet 3 — Province Trends
df_prov = df_provinces.copy()
df_prov["date"] = df_prov["date"].dt.strftime("%Y-%m-%d")
df_prov.columns = ["Date", "Ontario (%)", "BC (%)", "Quebec (%)", "Prairies (%)", "Atlantic (%)"]
df_prov.to_excel(writer, sheet_name="Province Trends", index=False)

# Sheet 4 — Period Changes
df_changes = df_provinces.copy()
for col in province_cols:
    df_changes[f"change_{col}"] = df_changes[col].diff().round(2)
df_changes = df_changes.dropna()
df_changes["date"] = df_changes["date"].dt.strftime("%Y-%m-%d")
df_changes.to_excel(writer, sheet_name="Period Changes", index=False)

# Sheet 5 — Latest values only for KPI cards
df_latest = df_provinces.tail(1).copy()
df_latest["date"] = df_latest["date"].dt.strftime("%Y-%m-%d")
df_latest.columns = ["Date", "Ontario (%)", "BC (%)", "Quebec (%)", "Prairies (%)", "Atlantic (%)"]
df_latest.to_excel(writer, sheet_name="Latest Values", index=False)

writer.close()

print(f"[4/4] Report saved: {filename}")
print("\n" + "=" * 50)
print("Done!")
print("=" * 50)