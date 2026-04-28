"""
prepare_tableau_data.py
Connects to the SQL-Analytics SQLite DB and exports 3 clean CSVs for Tableau.
READ-ONLY — never writes to the source database.
"""

import sqlite3
import pandas as pd
from pathlib import Path

DB_PATH = Path("/Users/priyamvada/Desktop/Developer/Projects/SQL-Analytics/data/healthcare_analytics.db")
EXPORTS_DIR = Path("/Users/priyamvada/Desktop/Developer/Projects/Healthcare-Executive-Dashboard/exports")
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)  # read-only


# ── 1. cost_by_service_line ────────────────────────────────────────────────
cost_query = """
SELECT
    ic.drg_code,
    ic.drg_desc                                                     AS drg_description,
    SUM(ic.total_discharges)                                        AS total_discharges,
    ROUND(AVG(ic.avg_submitted_charges), 2)                        AS avg_covered_charges,
    ROUND(AVG(ic.avg_medicare_payment), 2)                         AS avg_medicare_payments,
    ROUND(AVG(ic.avg_total_payment), 2)                            AS avg_total_payments,
    ROUND(AVG(ic.avg_submitted_charges) /
          NULLIF(AVG(ic.avg_medicare_payment), 0), 4)              AS charge_to_payment_ratio,
    ROUND(SUM(ic.total_discharges) *
          AVG(ic.avg_medicare_payment), 0)                         AS total_national_cost
FROM inpatient_costs ic
GROUP BY ic.drg_code, ic.drg_desc
ORDER BY total_discharges DESC
"""

cost_df = pd.read_sql_query(cost_query, conn)

def classify_service_line(desc):
    d = desc.upper()
    if any(k in d for k in ["HEART", "CARDIAC", "VALVE", "CORONARY", "AORTIC"]):
        return "Cardiovascular"
    if any(k in d for k in ["SEPTIC", "INFECTION", "INFECTIOUS"]):
        return "Infectious Disease"
    if any(k in d for k in ["RESPIRATORY", "PULMONARY", "LUNG", "PNEUMONIA", "COPD"]):
        return "Pulmonary"
    if any(k in d for k in ["HIP", "KNEE", "SPINAL", "FUSION", "JOINT"]):
        return "Orthopedic / Surgical"
    if any(k in d for k in ["KIDNEY", "RENAL", "URINARY"]):
        return "Nephrology / Urology"
    if any(k in d for k in ["BRAIN", "CRANIAL", "STROKE", "CEREBRAL"]):
        return "Neurology"
    return "Other / Mixed"

cost_df["service_line"] = cost_df["drg_description"].apply(classify_service_line)

# Reorder columns
cost_df = cost_df[[
    "drg_code", "drg_description", "service_line", "total_discharges",
    "avg_covered_charges", "avg_medicare_payments", "avg_total_payments",
    "charge_to_payment_ratio", "total_national_cost"
]]

cost_path = EXPORTS_DIR / "cost_by_service_line.csv"
cost_df.to_csv(cost_path, index=False)
print(f"cost_by_service_line.csv       — {len(cost_df):,} rows")


# ── 2. readmission_by_state_and_diagnosis ─────────────────────────────────
readmission_query = """
SELECT
    r.state,
    r.measure_name,
    ROUND(AVG(r.excess_readmission_ratio), 4)                      AS avg_excess_readmission_ratio,
    ROUND(
        100.0 * SUM(CASE WHEN r.excess_readmission_ratio > 1.0 THEN 1 ELSE 0 END)
        / COUNT(*), 2
    )                                                               AS pct_hospitals_penalised,
    SUM(r.num_discharges)                                          AS total_discharges,
    ROUND(AVG(r.predicted_readmission_rate), 2)                    AS readmission_rate_pct
FROM readmissions r
WHERE r.excess_readmission_ratio IS NOT NULL
  AND r.state IS NOT NULL
GROUP BY r.state, r.measure_name
ORDER BY r.state, r.measure_name
"""

readmit_df = pd.read_sql_query(readmission_query, conn)

# National average per diagnosis
national_avg = (
    readmit_df.groupby("measure_name")["avg_excess_readmission_ratio"]
    .mean()
    .round(4)
    .rename("national_avg_ratio")
)
readmit_df = readmit_df.merge(national_avg, on="measure_name")

readmit_df["vs_national_benchmark"] = (
    readmit_df["avg_excess_readmission_ratio"] - readmit_df["national_avg_ratio"]
).round(4)

def penalty_tier(row):
    ratio = row["avg_excess_readmission_ratio"]
    if ratio >= 1.05:
        return "Critical"
    elif ratio >= 1.02:
        return "High"
    elif ratio >= 1.00:
        return "Penalised"
    else:
        return "Within Threshold"

readmit_df["penalty_tier"] = readmit_df.apply(penalty_tier, axis=1)

readmit_df["above_benchmark"] = readmit_df["avg_excess_readmission_ratio"].apply(
    lambda r: "Above Benchmark" if r > 1.0 else "Within Benchmark"
)

measure_name_map = {
    "READM-30-HF-HRRP":       "Heart Failure",
    "READM-30-AMI-HRRP":      "Heart Attack (AMI)",
    "READM-30-COPD-HRRP":     "COPD",
    "READM-30-CABG-HRRP":     "CABG (Bypass Surgery)",
    "READM-30-PN-HRRP":       "Pneumonia",
    "READM-30-HIP-KNEE-HRRP": "Hip & Knee Replacement",
}
readmit_df["measure_name"] = readmit_df["measure_name"].map(measure_name_map).fillna(readmit_df["measure_name"])

readmit_path = EXPORTS_DIR / "readmission_by_state_and_diagnosis.csv"
readmit_df.to_csv(readmit_path, index=False)
print(f"readmission_by_state_and_diagnosis.csv — {len(readmit_df):,} rows")


# ── 3. facility_priority_matrix ───────────────────────────────────────────
facility_query = """
WITH readm_agg AS (
    SELECT
        facility_name,
        facility_id,
        state,
        ROUND(AVG(excess_readmission_ratio), 4)                   AS avg_excess_readmission_ratio,
        SUM(CASE WHEN excess_readmission_ratio > 1.0 THEN 1 ELSE 0 END)
                                                                   AS diagnoses_penalised
    FROM readmissions
    WHERE excess_readmission_ratio IS NOT NULL
    GROUP BY facility_id, facility_name, state
),
cost_agg AS (
    SELECT
        provider_id,
        ROUND(AVG(avg_medicare_payment), 2)                       AS avg_medicare_payment
    FROM inpatient_costs
    GROUP BY provider_id
)
SELECT
    r.facility_name,
    r.facility_id,
    r.state,
    h.hospital_type,
    h.hospital_ownership                                           AS ownership,
    r.avg_excess_readmission_ratio,
    r.diagnoses_penalised,
    c.avg_medicare_payment
FROM readm_agg r
LEFT JOIN hospitals h
    ON r.facility_id = h.provider_id
LEFT JOIN cost_agg c
    ON r.facility_id = c.provider_id
"""

facility_df = pd.read_sql_query(facility_query, conn)

# National average medicare payment
national_avg_payment = facility_df["avg_medicare_payment"].mean()
facility_df["cost_vs_national_pct"] = (
    (facility_df["avg_medicare_payment"] - national_avg_payment)
    / national_avg_payment * 100
).round(2)

# Priority score: weighted sum of readmission ratio + diagnoses penalised + cost premium
facility_df["priority_score"] = (
    facility_df["avg_excess_readmission_ratio"].fillna(1.0) * 40
    + facility_df["diagnoses_penalised"].fillna(0) * 10
    + facility_df["cost_vs_national_pct"].fillna(0).clip(lower=0) * 0.1
).round(2)

# Estimated penalty exposure: ~$500 per excess readmission point above threshold
# simplified proxy: (ratio - 1.0) * avg_payment * 10 (representing discharge volume proxy)
facility_df["estimated_penalty_exposure"] = (
    (facility_df["avg_excess_readmission_ratio"].clip(lower=1.0) - 1.0)
    * facility_df["avg_medicare_payment"].fillna(0)
    * facility_df["diagnoses_penalised"].fillna(0)
    * 100
).round(0)

def priority_tier(score):
    if score >= 55:
        return "Critical"
    elif score >= 48:
        return "High"
    elif score >= 42:
        return "Penalised"
    else:
        return "Within Threshold"

facility_df["priority_tier"] = facility_df["priority_score"].apply(priority_tier)

facility_df = facility_df[[
    "facility_name", "facility_id", "state", "hospital_type", "ownership",
    "avg_excess_readmission_ratio", "diagnoses_penalised", "avg_medicare_payment",
    "cost_vs_national_pct", "priority_score", "priority_tier",
    "estimated_penalty_exposure"
]]

facility_path = EXPORTS_DIR / "facility_priority_matrix.csv"
facility_df.to_csv(facility_path, index=False)
print(f"facility_priority_matrix.csv   — {len(facility_df):,} rows")


# ── Preview ────────────────────────────────────────────────────────────────
conn.close()
print("\n--- cost_by_service_line (first 3 rows) ---")
print(cost_df.head(3).to_string(index=False))

print("\n--- readmission_by_state_and_diagnosis (first 3 rows) ---")
print(readmit_df.head(3).to_string(index=False))

print("\n--- facility_priority_matrix (first 3 rows) ---")
print(facility_df.head(3).to_string(index=False))

print("\nAll exports complete.")
