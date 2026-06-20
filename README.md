# Machine Anomaly Detection Dashboard

> Automated sensor anomaly detection for industrial machines — built with KNIME (ETL) and Streamlit (dashboard), deployed on Fly.io.

[![Live Demo](https://img.shields.io/badge/Live%20Demo-anomaly--dashboard.fly.dev-2563eb?style=flat-square)](https://anomaly-dashboard.fly.dev)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io)
[![KNIME](https://img.shields.io/badge/KNIME-ETL%20Workflow-FDD000?style=flat-square)](https://knime.com)
[![Deployed on Fly.io](https://img.shields.io/badge/Deployed%20on-Fly.io-8B5CF6?style=flat-square)](https://fly.io)

---

## What This Project Does

Plant machines produce sensor data every minute — temperature, rotational speed, torque.
Engineers currently find problems by checking spreadsheets manually. That is slow and reactive.

This project automates anomaly detection using a 5-node KNIME workflow and visualises the results in a bilingual (DE/EN) Streamlit dashboard with live email alerting.

**No manual checking. No code knowledge needed to operate it. Any colleague can run it.**

---

## Live Demo

**[anomaly-dashboard.fly.dev](https://anomaly-dashboard.fly.dev)**

- Switch between German and English with the button in the top-right corner
- Tab 1 — The Analysis: 9 charts, KPI tiles, live alert button
- Tab 2 — How I Built It: maps each feature to a concrete job requirement
- Tab 3 — Power Platform: maps each chart and pipeline step to its Power BI / Power Automate equivalent

---

## Key Features

| Feature | Details |
|---------|---------|
| ETL Pipeline | 5-node KNIME workflow: CSV in → Z-score → flag → CSV out |
| Anomaly Detection | 3-sigma statistical control chart — no ML, no black box |
| 9 Visualisations | Time-series, control chart, Pareto, heatmap, scatter, box plot, histogram, KPI tiles, alert table |
| Live RPA Alert | Sends real email to shift supervisor when threshold is crossed |
| Bilingual | Full DE/EN toggle — all labels, captions, chart titles |
| Deployed | Docker container on Fly.io (Frankfurt region), HTTPS, auto-sleep |

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    DATA FLOW                            │
│                                                         │
│  ai4i2020.csv                                           │
│  (10,000 rows)                                          │
│       │                                                 │
│       ▼                                                 │
│  ┌─────────────────────────────┐                        │
│  │     KNIME Workflow (ETL)    │                        │
│  │  CSV Reader                 │                        │
│  │  → Column Filter            │                        │
│  │  → Math Formula ×4          │  ← Z-score per sensor  │
│  │  → Rule Engine              │  ← CRITICAL/WARNING    │
│  │  → CSV Writer               │                        │
│  └──────────────┬──────────────┘                        │
│                 │                                       │
│                 ▼                                       │
│  knime_anomaly_results.csv                              │
│                 │                                       │
│                 ▼                                       │
│  ┌─────────────────────────────┐                        │
│  │   Streamlit Dashboard       │                        │
│  │   app.py                    │                        │
│  │   ├── Tab 1: Analysis       │                        │
│  │   ├── Tab 2: Competencies   │                        │
│  │   └── Tab 3: Power Platform │                        │
│  └──────────────┬──────────────┘                        │
│                 │                                       │
│                 ▼                                       │
│  Fly.io (Docker, Frankfurt, HTTPS)                      │
└─────────────────────────────────────────────────────────┘
```

**Anomaly detection logic:**

```
Z = (sensor reading − historical mean) / standard deviation

Z > 3  →  CRITICAL  (red)
Z > 2  →  WARNING   (orange)
Z ≤ 2  →  NORMAL    (green)
```

Any engineer can read and adjust this rule in the KNIME Rule Engine node — no code required.

---

## Dataset

**[AI4I 2020 Predictive Maintenance Dataset](https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset)**
UCI Machine Learning Repository — CC BY 4.0

| Property | Value |
|----------|-------|
| Rows | 10,000 |
| Sensors | Air temp (K), Process temp (K), Rotational speed (rpm), Torque (Nm) |
| Confirmed failures | 336 |
| Failure types | TWF, HDF, PWF, OSF, RNF |

**Why this dataset:** Free, realistic, labelled failures (results verifiable), small enough for KNIME with no extra infrastructure, matches real Bosch plant floor sensor structure.

---

## Project Structure

```
anomaly-dashboard/
│
├── app.py                        # Main Streamlit application (913 lines)
│   ├── T = {"EN": ..., "DE": ...}   # All UI strings — bilingual translation dict
│   ├── CSS block                     # Light theme, pill badges, fixed footer
│   ├── Data loading                  # Reads knime_anomaly_results.csv
│   ├── Header + language toggle
│   ├── Tab 1 — The Analysis
│   │   ├── 3 context cards (problem / dataset / method)
│   │   ├── KNIME node strip (5 nodes visualised)
│   │   ├── KPI tiles (total, anomaly rate, critical, failures)
│   │   ├── Filters (status, machine type, sensor)
│   │   ├── Time-series scatter chart
│   │   ├── Control chart (3-sigma bands)
│   │   ├── Speed vs Torque scatter
│   │   ├── Air temp vs Process temp scatter
│   │   ├── Pareto chart (failure types)
│   │   ├── Correlation heatmap (5×5)
│   │   ├── Box plot (sensor values by failure type)
│   │   ├── Tool wear histogram (stacked by status)
│   │   ├── Alert table (sorted by Z-score)
│   │   └── Live RPA alert (real email via Gmail SMTP)
│   ├── Tab 2 — How I Built It
│   │   ├── 5 competency cards (JD requirement → proof)
│   │   └── Citizen Developer Guide (5-step non-technical walkthrough)
│   └── Tab 3 — Power Platform
│       └── 5 tool cards (Power Automate / SharePoint / Power BI / Power Apps / KNIME)
│
├── knime/
│   └── WORKFLOW.md               # Node-by-node KNIME workflow documentation
│
├── data/
│   ├── knime_anomaly_results.csv # Output of KNIME workflow — dashboard reads this
│   └── anomaly_results.csv       # Preprocessed fallback (Python-generated)
│
├── .streamlit/
│   └── config.toml               # Light theme, primary colour #2563eb
│
├── Dockerfile                    # Python 3.11-slim, exposes port 8501
├── fly.toml                      # Fly.io config — Frankfurt region, 512 MB
├── requirements.txt              # streamlit, pandas, plotly, numpy, python-dotenv
└── README.md                     # This file
```

---

## Tech Stack

| Layer | Technology | Why |
|-------|-----------|-----|
| ETL | KNIME Analytics Platform | Visual, no-code, citizen developer friendly |
| Dashboard | Streamlit 1.35 | Fast to build, Python-native, easy to deploy |
| Charts | Plotly 5.22 | Interactive, light theme, Power BI equivalent charts |
| Data | Pandas 2.2 | Standard dataframe operations |
| Email alerts | Python `smtplib` + Gmail SMTP | Live RPA demo without external dependencies |
| Deployment | Fly.io (Docker) | Free tier, auto-sleep, HTTPS, Frankfurt region |
| Theme | Streamlit light theme + custom CSS | Clean, minimal, interview-ready |

---

## Local Setup

### Prerequisites

- Python 3.11+
- pip

### Run locally

```bash
# Clone the repo
git clone https://github.com/Srimonchaari/anomaly-dashboard.git
cd anomaly-dashboard

# Install dependencies
pip install -r requirements.txt

# Run the dashboard
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501)

### Environment variables (for live email alerts)

Create a `.env` file in the project root:

```env
GMAIL_USER=your.email@gmail.com
GMAIL_APP_PASSWORD=xxxx xxxx xxxx xxxx
```

To generate a Gmail App Password: Google Account → Security → 2-Step Verification → App Passwords.

If `.env` is not present, the dashboard runs normally — only the email alert button will fail silently.

---

## Deployment (Fly.io)

```bash
# Install flyctl
brew install flyctl

# Authenticate
flyctl auth login

# Deploy
flyctl deploy

# Set secrets for email alerts
flyctl secrets set GMAIL_USER=your@email.com
flyctl secrets set GMAIL_APP_PASSWORD="xxxx xxxx xxxx xxxx"
```

The `fly.toml` is already configured:
- Region: Frankfurt (`fra`)
- Memory: 512 MB shared CPU
- Auto-stop when idle, auto-start on request
- Force HTTPS

---

## KNIME Workflow

See [knime/WORKFLOW.md](knime/WORKFLOW.md) for full node documentation.

**Quick summary:**

```
CSV Reader → Column Filter → Math Formula ×4 → Rule Engine → CSV Writer
```

To update with new sensor data:
1. Open `anomaly_detection.knwf` in KNIME
2. Update the file path in the CSV Reader node
3. Press the green Play button
4. Reload the dashboard

**Time for a non-technical colleague after one walkthrough: under 5 minutes.**

---

## How This Maps to Power Platform

| This project | Power Platform equivalent |
|---|---|
| KNIME workflow | Power Automate + Dataflows |
| CSV Reader node | SharePoint List connector |
| Rule Engine node | Power Automate Condition step |
| Email alert button | Power Automate cloud flow (trigger → condition → send email) |
| Streamlit dashboard | Power BI report |
| KPI tiles | Power BI Card visuals |
| Control chart | Power BI Line chart + reference lines |
| Pareto chart | Power BI Bar + Line combo |
| Heatmap | Power BI Matrix visual |

---

## Visualisations

| Chart | What it shows | Why it matters |
|-------|--------------|----------------|
| Time-series scatter | All 10,000 readings over time, coloured by status | Spot when anomalies started appearing |
| Control chart | Readings with ±2σ / ±3σ bands | Standard SPC chart used in manufacturing QA |
| Speed vs Torque scatter | Relationship between two key sensors | Speed and torque are inversely correlated (−0.88) |
| Air vs Process temp scatter | Temperature sensor relationship | Both temps rise together (+0.88) |
| Pareto chart | Failure type counts + cumulative % | Identify which failure type causes most downtime |
| Correlation heatmap | 5×5 Pearson correlation matrix | Root-cause analysis starting point |
| Box plot | Sensor spread per failure type | Which failures push sensors furthest from normal |
| Tool wear histogram | Readings stacked by status vs tool age | Most failures cluster at 200–240 min wear |
| Alert table | All readings above 2σ sorted by Z-score | Immediate action list for shift supervisor |

---

## About the Dataset

The [AI4I 2020 Predictive Maintenance Dataset](https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset) is a publicly available synthetic dataset that reflects real industrial machine behaviour. It was created by researchers at the UCI Machine Learning Repository and is licensed under CC BY 4.0.

The dataset includes five failure modes:
- **TWF** — Tool Wear Failure
- **HDF** — Heat Dissipation Failure
- **PWF** — Power Failure
- **OSF** — Overstrain Failure
- **RNF** — Random Failure

---

## Author

**Srimonchaari Padmanabhan Babu**
Working Student AI Engineer @ Bosch Reutlingen
M.Sc. Artificial Intelligence — BTU Cottbus-Senftenberg

---

## License

Dataset: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — AI4I 2020, UCI ML Repository
Code: MIT
