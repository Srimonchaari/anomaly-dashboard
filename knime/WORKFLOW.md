# KNIME Workflow — Machine Anomaly Detection

## Overview

This KNIME workflow is the ETL backbone of the dashboard.
It reads raw sensor data, computes Z-scores, flags anomalies, and writes the result file that the Streamlit dashboard reads.

The workflow runs **once per data refresh** (e.g. each shift).
The dashboard reads the output — no reprocessing needed until new data arrives.

---

## Workflow Nodes (in order)

| Step | Node | What it does |
|------|------|--------------|
| 1 | **CSV Reader** | Loads `ai4i2020.csv` — 10,000 rows, 14 columns |
| 2 | **Column Filter** | Keeps 9 columns: 4 sensors, Product ID, Type, Tool wear, Machine failure, 5 failure type flags |
| 3 | **Math Formula ×4** | Z-score per sensor: `(value − mean) / std dev`. One node per sensor (Air temp, Process temp, Speed, Torque) |
| 4 | **Rule Engine** | `Z > 3 → CRITICAL`, `Z > 2 → WARNING`, else `NORMAL`. Writes Status column. |
| 5 | **CSV Writer** | Writes `knime_anomaly_results.csv` to `/data/`. Dashboard reads this file. |

---

## Z-Score Parameters (computed from dataset)

| Sensor | Mean (μ) | Std Dev (σ) |
|--------|----------|-------------|
| Air temperature [K] | 300.005 | 2.000 |
| Process temperature [K] | 310.006 | 1.484 |
| Rotational speed [rpm] | 1538.78 | 179.28 |
| Torque [Nm] | 39.987 | 9.969 |

These values are computed from the full 10,000-row dataset and hardcoded into the Math Formula nodes so the workflow is self-contained.

---

## How to Run (for a non-technical colleague)

1. Download KNIME Analytics Platform free from [knime.com](https://www.knime.com/downloads)
2. Open KNIME and import the `.knwf` workflow file via **File → Import KNIME Workflow**
3. In the **CSV Reader** node: double-click, update the file path to your new sensor CSV
4. Press the green **Play** button (top toolbar)
5. KNIME writes `knime_anomaly_results.csv` to the `/data/` folder
6. Reload the dashboard — it reads the new file automatically

**Total time after first setup: under 5 minutes.**

---

## To Swap in New Data

The input CSV must have these columns (exact names):

```
UDI, Product ID, Type,
Air temperature [K], Process temperature [K],
Rotational speed [rpm], Torque [Nm], Tool wear [min],
Machine failure, TWF, HDF, PWF, OSF, RNF
```

If column names differ from your MES/SAP export, use a **Column Rename** node before the Column Filter.

---

## Why KNIME (not Python)?

- **No code required** — any colleague can open, inspect, and adjust the workflow
- **Visual** — each step is a visible node; the data flow is readable at a glance
- **Reproducible** — same input always produces same output
- **Citizen Developer ready** — a non-technical user can change the threshold (Rule Engine node) without understanding Python
