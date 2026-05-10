# Canadian Job Market Tracker

Automated ETL pipeline that fetches live Canadian labour market data 
from the Bank of Canada, stores it in a database, and generates a 
provincial trend report in Excel — fully automated with Python.

---

## The Business Problem

Understanding where labour shortages are tightest across Canadian 
provinces is critical for workforce planning and economic analysis. 
This pipeline automates that tracking — replacing manual data 
collection with a single command.

---

## How It Works

Step 1 - fetch_data.py pulls labour shortage data for 5 provinces 
from the Bank of Canada API, merges them into one table, and saves 
to a SQLite database

Step 2 - generate_report.py reads the database and produces an Excel 
report with executive summary, provincial trends, and period-over-period changes

---

## What the Report Shows

- Tightest and loosest labour markets by province
- Labour shortage rates: Ontario, BC, Quebec, Prairies, Atlantic
- Period-over-period changes per province
- Full historical trend data

---

## Tech Stack

- Python
- pandas
- SQLite
- requests
- openpyxl
- Git and GitHub

---

## How to Run It

Install libraries:
pip install pandas requests openpyxl python-dotenv

Fetch data and load database:
python fetch_data.py

Generate Excel report:
python generate_report.py
---

## Dashboard Preview

![Canadian Financial Market Monitor](dashboard.png)

---

## Built By

Erfan Ashourifar
Business and Data Analyst | Python | SQL | Power BI | ETL Pipelines
https://www.linkedin.com/in/erfan-ashourifar/