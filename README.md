# Healthcare Executive Dashboard — CMS Medicare Data

![Tableau](https://img.shields.io/badge/Tableau-Public-E97627) ![SQL](https://img.shields.io/badge/SQL-SQLite-lightgrey) ![Python](https://img.shields.io/badge/Python-3.8+-blue) ![Data](https://img.shields.io/badge/Data-CMS%20Open%20Data-green)

A 3-dashboard Tableau executive briefing on $73.9B in Medicare spend and 2,833 hospitals — built for a CFO/COO audience and published to Tableau Public.

---

## Live Dashboard

### [View Live Dashboard on Tableau Public](https://public.tableau.com/app/profile/priyamvada.barve/viz/Healthcare-Executive-Dashboard)

![Dashboard 1 — Cost Intelligence](screenshots/dashboard_1_cost.png)

![Dashboard 2 — Readmission Benchmarks](screenshots/dashboard_2_readmission.png)

![Dashboard 3 — Priority Matrix](screenshots/dashboard_3_priority.png)

---

## Project Overview

This is **Part 2 of a two-part healthcare analytics portfolio**. The underlying data was sourced from three CMS Medicare datasets, cleaned, and analyzed using SQL in [Part 1 — Data Foundation](https://github.com/barvepriyamvada/SQL-Analytics). This project takes those findings and surfaces them as an executive-ready Tableau briefing designed for hospital CFOs and COOs making operational and financial decisions.

The dashboard covers 169,635 Medicare records across 540 DRG conditions and 2,833 hospitals, spanning inpatient costs, 30-day readmission rates, and CMS penalty exposure — all in one connected story.

---

## The Story This Dashboard Tells

Think of this as a Monday morning executive briefing — three chapters, one decision at the end.

**Chapter 1 — Where is the money going? (CFO)**
$73.9B in Medicare spend broken down by condition, with charge-to-payment ratios revealing how far submitted charges drift from what CMS actually pays. Septicemia alone accounts for 12% of all spend.

**Chapter 2 — Where are we failing patients? (COO)**
Six diagnoses tracked under CMS's Hospital Readmissions Reduction Program. Heart Failure leads at 19.58% — nearly 1 in 5 patients returns within 30 days. New Jersey and Massachusetts have 62%+ of hospitals receiving CMS penalties.

**Chapter 3 — Where do we act first? (CFO + COO)**
2,833 hospitals plotted by cost vs. readmission risk. Critical-tier facilities ranked by penalty exposure. Tufts Medical Center carries the highest single-facility exposure at $2.45M.

---

## Key Findings

| # | Finding | Number |
|---|---------|--------|
| 1 | Total Medicare spend analyzed | **$73.9B** across 540 conditions |
| 2 | #1 cost driver — Septicemia (DRG 871) | **$8.8B** — 12% of total spend |
| 3 | Highest 30-day readmission rate | **19.58%** — Heart Failure |
| 4 | States with 62%+ hospitals penalised | **NJ and MA** |
| 5 | Total penalty exposure (Critical tier) | **$235.72M** |
| 6 | Highest single-facility penalty exposure | **$2.45M** — Tufts Medical Center |

---

## Dashboard Previews

### Dashboard 1 — "Where Is Our Money Going?" (Cost Intelligence)
- 4 KPI tiles: $73.9B total spend · $8.8B Septicemia · 4.95M discharges · 6.5× billing ratio
- Top 15 conditions by total Medicare spend
- Billing gap scatter: submitted charges vs. Medicare payments

![Dashboard 1](screenshots/dashboard_1_cost.png)

### Dashboard 2 — "Where Are We Underperforming?" (Readmission Benchmarks)
- US state heatmap by excess readmission ratio
- 30-day readmission rates vs. CMS benchmark by diagnosis
- Top 15 states by % of hospitals receiving CMS penalties

![Dashboard 2](screenshots/dashboard_2_readmission.png)

### Dashboard 3 — "Where Do We Act First?" (Priority Matrix)
- Cost vs. readmission risk scatter across 2,833 hospitals
- Top 10 Critical hospitals ranked by penalty exposure
- $235.72M total penalty exposure KPI

![Dashboard 3](screenshots/dashboard_3_priority.png)

---

## Data Sources

All data is sourced from **[data.cms.gov](https://data.cms.gov)** — public domain, no license or account required.

| Dataset | Rows | What It Contains |
|---------|------|-----------------|
| Medicare Inpatient Hospitals by Provider and Service | 145,879 | Charges, payments by DRG and hospital |
| Hospital Readmissions Reduction Program (HRRP) FY2024 | 18,330 | Excess readmission ratios, predicted rates by facility and diagnosis |
| Hospital General Information | 5,426 | Facility type, ownership, state, CMS star rating |

> Raw CSVs are excluded from this repo via `.gitignore`. Run `python scripts/prepare_tableau_data.py` to regenerate the export CSVs from the source database, or use `python scripts/create_sample_db.py` (from Part 1) for a sample database.

---

## How to Run Locally

```bash
# 1. Clone the repo
git clone https://github.com/barvepriyamvada/Healthcare-Executive-Dashboard.git
cd Healthcare-Executive-Dashboard

# 2. Install dependencies
pip install -r requirements.txt

# 3. Point to your local copy of the SQL-Analytics database
#    (see Part 1 repo for setup instructions)
#    Update DB_PATH in scripts/prepare_tableau_data.py if needed

# 4. Export Tableau-ready CSVs
python scripts/prepare_tableau_data.py

# 5. Open Tableau Public and connect to the exports/ folder
#    Or view the live dashboard at:
#    https://public.tableau.com/app/profile/priyamvada.barve/viz/Healthcare-Executive-Dashboard
```

---

## Project Structure

```
Healthcare-Executive-Dashboard/
├── scripts/
│   └── prepare_tableau_data.py   # Extracts and transforms 3 CSVs from SQLite
├── exports/                       # Tableau-ready CSVs (excluded from git)
│   ├── cost_by_service_line.csv
│   ├── readmission_by_state_and_diagnosis.csv
│   └── facility_priority_matrix.csv
├── screenshots/                   # Dashboard preview images
│   ├── dashboard_1_cost.png
│   ├── dashboard_2_readmission.png
│   └── dashboard_3_priority.png
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Part of a Two-Part Portfolio

This dashboard is the visualization layer built on findings from the SQL Analytics case study.

**[Part 1 — Data Foundation: Healthcare SQL Analytics](https://github.com/barvepriyamvada/SQL-Analytics)**
20 layered SQL queries on 169,635 CMS Medicare records in SQLite — covering data exploration, aggregations, window functions, CTEs, and five executive business questions.

---

*Data sourced from CMS.gov — public domain. Built as part of a data analytics portfolio.*
