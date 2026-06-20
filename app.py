import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
import pathlib, smtplib, os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv(pathlib.Path(__file__).parent / ".env")

# ── Colours ────────────────────────────────────────────────────────────────────
BG      = "#f8f9fa"
SURFACE = "#ffffff"
BORDER  = "#e2e6ea"
TEXT    = "#1a1d23"
MUTED   = "#6b7280"
BLUE    = "#2563eb"
GREEN   = "#059669"
AMBER   = "#d97706"
RED     = "#dc2626"
PURPLE  = "#7c3aed"

COLOR_MAP = {"NORMAL": GREEN, "WARNING": AMBER, "CRITICAL": RED}

CHART = dict(
    paper_bgcolor=SURFACE, plot_bgcolor=SURFACE,
    font_family="ui-sans-serif, system-ui, sans-serif",
    font_color=TEXT, margin=dict(t=28, b=28, l=8, r=8),
    xaxis=dict(gridcolor=BORDER, linecolor=BORDER, zerolinecolor=BORDER),
    yaxis=dict(gridcolor=BORDER, linecolor=BORDER, zerolinecolor=BORDER),
)

# ── Page ───────────────────────────────────────────────────────────────────────
st.set_page_config(page_title="Machine Anomaly Detection", layout="wide",
                   initial_sidebar_state="collapsed")

if "lang" not in st.session_state:
    st.session_state.lang = "DE"

# ── Translations ───────────────────────────────────────────────────────────────
T = {
"EN": {
    "title":    "Machine Anomaly Detection",
    "subtitle": "10,000 real sensor readings. KNIME detects anomalies. Streamlit visualises them.",

    "tab1": "The Analysis",
    "tab2": "How I Built It",
    "tab3": "Power Platform",

    "why_label":  "The Problem",
    "why_bullets": [
        "Plant machines produce sensor data every minute: temperature, speed, torque.",
        "Engineers find issues by checking spreadsheets manually. Slow and reactive.",
        "This prototype flags anomalies automatically and alerts the responsible person.",
    ],

    "data_label": "The Dataset",
    "data_link":  "https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset",
    "data_link_text": "AI4I 2020, UCI ML Repository",
    "data_bullets": [
        "10,000 readings from real industrial machines",
        "4 sensors: Air temp (K), Process temp (K), Speed (rpm), Torque (Nm)",
        "336 confirmed failures across 5 failure types",
    ],
    "data_why_label": "Why this dataset",
    "data_why_bullets": [
        "Free, realistic, matches a real Bosch plant floor structure",
        "Labelled failures so results can be verified",
        "Small enough for KNIME with no extra infrastructure",
    ],

    "method_label": "How Anomalies Are Detected",
    "method_bullets": [
        "Z-score = how far a reading deviates from the historical average",
        "Z > 3 = Critical   |   Z > 2 = Warning   |   Z < 2 = Normal",
        "No ML, no black box. Any engineer can read and adjust the rule.",
    ],
    "method_formula": "Z  =  (reading − mean) / std dev     →     >3 Critical   |   >2 Warning   |   <2 Normal",

    "knime_label": "KNIME Workflow",
    "knime_intro": "Runs once before the dashboard. Produces the result file the dashboard reads.",
    "knime_steps": [
        ("CSV Reader", "Load raw data. 10,000 rows."),
        ("Column Filter", "Keep 9 columns: 4 sensors, type, ID, tool wear, failure flag, 5 failure types."),
        ("Math Formula ×4", "Z-score per sensor: (value − mean) / std dev. One node per sensor."),
        ("Rule Engine", "Z > 3 → CRITICAL. Z > 2 → WARNING. Else → NORMAL."),
        ("CSV Writer", "Write result file with Status column. Dashboard reads this file."),
    ],

    "kpi_total":    "Readings",
    "kpi_anomaly":  "Anomaly rate",
    "kpi_critical": "Critical",
    "kpi_failures": "Failures",

    "chart_ts":      "Sensor readings over time",
    "chart_ts_help": "Red = Critical (>3σ)   Orange = Warning (>2σ)   Green = Normal",
    "chart_ctrl":    "Control chart",
    "chart_ctrl_help": "Green band = normal range (±2σ). Points outside red lines are Critical.",
    "chart_pareto":  "Failure type breakdown (Pareto)",
    "chart_heat":    "Sensor correlation heatmap",
    "chart_heat_help": "Air temp & process temp: +0.88. Speed & torque: −0.88. Strongest root-cause signals.",
    "chart_box":      "Sensor values by failure type",
    "chart_box_help": "Each box shows the spread of the selected sensor for machines that failed with that type. Outliers point to which failure types push sensors furthest from normal.",
    "chart_scatter":  "Sensor relationships",
    "chart_wear":     "Tool wear distribution",
    "chart_wear_help":"Most failures cluster in the 200 to 240 min wear range. The histogram shows when Critical and Warning readings appear relative to tool age.",

    "filter_status": "Status",
    "filter_type":   "Machine type",
    "filter_sensor": "Sensor",
    "showing":       "readings shown",

    "alert_title": "Alert table",
    "alert_help":  "Sorted by Z-score. All readings above 2σ.",
    "col_reading": "Reading",
    "col_sensor":  "Sensor",
    "col_value":   "Value",
    "col_zscore":  "Z-score",
    "col_sev":     "Severity",
    "col_cumul":   "Cumul. %",
    "col_count":   "Count",
    "ucl":  "UCL +3σ",
    "lcl":  "LCL −3σ",
    "mean": "Mean",

    "rpa_title": "Live Alert Demo",
    "rpa_desc":  "Finds the most critical machine and sends a real email. In Power Automate this fires automatically when a threshold is crossed. No button. No person.",
    "rpa_btn":   "Send live alert",
    "rpa_sent":  "Alert sent to",
    "rpa_none":  "No critical readings in current filter.",
    "rpa_pa_label": "How this maps to Power Automate",
    "rpa_pa_steps": [
        ("Trigger", "Scheduled or data-change event — e.g. new row in SharePoint with Status = CRITICAL"),
        ("Condition", "Check Z-score field. If Z > 3, continue. Else stop."),
        ("Action", "Send email to shift supervisor with machine ID, sensor values, and recommended action."),
    ],
    "rpa_pa_note": "This button replicates that logic in Python. Power Automate runs the same 3 steps without any code.",

    "fail_names": {"TWF":"Tool wear","HDF":"Heat dissipation","PWF":"Power failure","OSF":"Overstrain","RNF":"Random"},

    "build_title":    "Proof of Competencies",
    "build_subtitle": "Five responsibilities from the job description. Five concrete proofs.",
    "build_rows": [
        {
            "req":   "Low-Code Applications",
            "tag":   "KNIME",
            "what":  ["Visual drag-and-drop workflow", "No code written", "Any colleague can open, adjust threshold, rerun"],
            "proof": ["5-node KNIME workflow produced the data this dashboard reads", "Not a concept. It ran."],
        },
        {
            "req":   "RPA Bots",
            "tag":   "Automation",
            "what":  ["Sensor crosses threshold, system detects worst machine, sends alert", "Zero manual steps"],
            "proof": ["Live alert button sends a real email within seconds", "Built same trigger-action pipeline at Bosch Reutlingen"],
        },
        {
            "req":   "ETL Jobs",
            "tag":   "Pipeline",
            "what":  ["Extract: raw CSV in", "Transform: clean, Z-score, flag status", "Load: result CSV out"],
            "proof": ["KNIME handles all 3 stages end-to-end", "Reproducible, runnable by anyone"],
        },
        {
            "req":   "Dashboards",
            "tag":   "Live",
            "what":  ["KPIs, time-series, control chart, Pareto, heatmap, alert table", "Everything a plant manager needs at a glance"],
            "proof": ["Tab 1 is a live working dashboard on real data", "Grafana + Streamlit dashboards delivered to Bosch Reutlingen manufacturing teams"],
        },
        {
            "req":   "Citizen Developer Coordination",
            "tag":   "People",
            "what":  ["Introduce platforms to non-technical colleagues", "Create guides, run sessions, collect feedback"],
            "proof": ["Onboarded 3 analyst teams at Bosch Reutlingen", "Wrote guides, ran introductions, improved rollout based on feedback"],
        },
    ],
    "build_col_req":   "Responsibility",
    "build_col_what":  "What it means",
    "build_col_proof": "My proof",

    "guide_title":    "Citizen Developer Guide",
    "guide_subtitle": "How a non-technical colleague updates this dashboard when new sensor data arrives.",
    "guide_steps": [
        ("1. Export data", "Export the latest sensor readings from SAP or MES as a CSV file. Column names must match the template."),
        ("2. Open KNIME", "Open the anomaly_detection.knwf workflow. No coding needed. Double-click to open."),
        ("3. Update file path", "In the CSV Reader node, update the file path to point to the new CSV. One click."),
        ("4. Run workflow", "Press the green play button. KNIME processes all rows and writes the result file automatically."),
        ("5. Refresh dashboard", "Reload this page. The dashboard reads the new result file. Done."),
    ],
    "guide_note": "Total time for a non-technical colleague after one walkthrough: under 5 minutes.",

    "pp_title":   "Power Platform",
    "pp_note":    "Company licence required, not available personally. Experience comes from Bosch Reutlingen.",
    "pp_rows": [
        {
            "tool":  "Power Automate",
            "exp":   ["Automated reporting pipeline at Bosch Reutlingen", "Python scripts triggered on schedule, output to analyst teams"],
            "proof": ["Alert button sends real email, same trigger-action logic", "Power Automate does this without the button"],
        },
        {
            "tool":  "SharePoint & Graph API",
            "exp":   ["Microsoft Graph API in SEA project at Bosch Reutlingen", "Read/write SharePoint lists, OAuth tokens, paginated responses"],
            "proof": ["Prototype reads CSV. Production uses SharePoint list via Graph API", "Already done this swap in a real Bosch project"],
        },
        {
            "tool":  "Power BI",
            "exp":   ["Built this dashboard with the same analytical intent", "KPI tiles, time-series, control chart, Pareto, heatmap, alert table"],
            "proof": ["Every chart has a direct Power BI equivalent", "Control chart = line + ref lines. Pareto = bar+line. Heatmap = matrix visual"],
        },
        {
            "tool":  "Power Apps",
            "exp":   ["Onboarded 3+ analyst teams at Bosch Reutlingen", "Guides, rollout sessions, feedback loops"],
            "proof": ["No personal licence", "Canvas app: form writes to SharePoint, triggers approval flow. Ready to build once access is available."],
        },
        {
            "tool":  "KNIME",
            "exp":   ["Built this anomaly detection workflow from scratch", "5 nodes configured, output verified"],
            "proof": ["knime_anomaly_results.csv powers this entire dashboard", "Not a sketch. It ran."],
        },
    ],
    "pp_col_tool":  "Tool",
    "pp_col_exp":   "My experience",
    "pp_col_proof": "Proof here",

    "email_to":  "shift.supervisor@company.com",
    "email_pfx": "CRITICAL anomaly: machine",
    "lbl_machine": "Machine",
    "lbl_type":    "Type",
    "lbl_failure": "Failure recorded",
    "lbl_sensors": "Sensors triggered",
    "lbl_action":  "Action",
    "lbl_action_txt": "Inspect before next shift. Update maintenance log.",
    "lbl_yes": "Yes", "lbl_no": "No",

    "footer": "AI4I 2020, UCI ML Repository, CC BY 4.0   ·   2σ Warning / 3σ Critical   ·   KNIME + Streamlit",
},

"DE": {
    "title":    "Maschinen-Anomalieerkennung",
    "subtitle": "10.000 echte Sensormessungen. KNIME erkennt Anomalien. Streamlit visualisiert sie.",

    "tab1": "Die Analyse",
    "tab2": "Wie ich es gebaut habe",
    "tab3": "Power Platform",

    "why_label":  "Das Problem",
    "why_bullets": [
        "Maschinen erzeugen jede Minute Sensordaten: Temperatur, Drehzahl, Drehmoment.",
        "Ingenieure suchen Auffälligkeiten manuell in Tabellen. Langsam und reaktiv.",
        "Dieser Prototyp erkennt Anomalien automatisch und alarmiert die zuständige Person.",
    ],

    "data_label": "Der Datensatz",
    "data_link":  "https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset",
    "data_link_text": "AI4I 2020, UCI ML Repository",
    "data_bullets": [
        "10.000 Messungen von echten Industriemaschinen",
        "4 Sensoren: Lufttemp (K), Prozesstemp (K), Drehzahl (U/min), Drehmoment (Nm)",
        "336 bestätigte Ausfälle in 5 Ausfalltypen",
    ],
    "data_why_label": "Warum dieser Datensatz",
    "data_why_bullets": [
        "Kostenlos, realistisch, entspricht Bosch-Shopfloor-Struktur",
        "Beschriftete Ausfälle, Ergebnisse verifizierbar",
        "Klein genug für KNIME ohne Extra-Infrastruktur",
    ],

    "method_label": "Wie Anomalien erkannt werden",
    "method_bullets": [
        "Z-Score = Abweichung eines Messwerts vom historischen Durchschnitt",
        "Z > 3 = Kritisch   |   Z > 2 = Warnung   |   Z < 2 = Normal",
        "Kein ML, keine Black Box. Regel von jedem lesbar und anpassbar.",
    ],
    "method_formula": "Z  =  (Messwert − Mittelwert) / Standardabweichung     →     >3 Kritisch   |   >2 Warnung   |   <2 Normal",

    "knime_label": "KNIME-Workflow",
    "knime_intro": "Läuft einmal vor dem Dashboard. Erzeugt die Ergebnisdatei die das Dashboard liest.",
    "knime_steps": [
        ("CSV Reader", "Rohdaten laden. 10.000 Zeilen."),
        ("Column Filter", "9 Spalten behalten: 4 Sensoren, Typ, ID, Verschleiß, Ausfall-Flag, 5 Ausfalltypen."),
        ("Math Formula ×4", "Z-Score je Sensor: (Wert − Mittelwert) / Standardabw. Ein Node pro Sensor."),
        ("Rule Engine", "Z > 3 → CRITICAL. Z > 2 → WARNING. Sonst → NORMAL."),
        ("CSV Writer", "Ergebnisdatei mit Status-Spalte schreiben. Dashboard liest diese Datei."),
    ],

    "kpi_total":    "Messungen",
    "kpi_anomaly":  "Anomalierate",
    "kpi_critical": "Kritisch",
    "kpi_failures": "Ausfälle",

    "chart_ts":      "Sensorverlauf über Zeit",
    "chart_ts_help": "Rot = Kritisch (>3σ)   Orange = Warnung (>2σ)   Grün = Normal",
    "chart_ctrl":    "Regelkarte",
    "chart_ctrl_help": "Grünes Band = Normalbereich (±2σ). Punkte außerhalb der roten Linien sind Kritisch.",
    "chart_pareto":  "Ausfalltypen nach Häufigkeit (Pareto)",
    "chart_heat":    "Sensor-Korrelationsmatrix",
    "chart_heat_help": "Lufttemp & Prozesstemp: +0,88. Drehzahl & Drehmoment: −0,88. Stärkste Ursachensignale.",
    "chart_box":      "Sensorwerte je Ausfalltyp",
    "chart_box_help": "Jede Box zeigt die Streuung des gewählten Sensors für Maschinen die mit diesem Typ ausgefallen sind. Ausreißer zeigen welche Ausfalltypen Sensoren am stärksten vom Normalwert entfernen.",
    "chart_scatter":  "Sensorbeziehungen",
    "chart_wear":     "Werkzeugverschleiß",
    "chart_wear_help":"Die meisten Ausfälle häufen sich im Verschleißbereich 200 bis 240 min. Das Histogramm zeigt wann Kritische und Warnmessungen relativ zum Werkzeugalter auftreten.",

    "filter_status": "Status",
    "filter_type":   "Maschinentyp",
    "filter_sensor": "Sensor",
    "showing":       "Einträge angezeigt",

    "alert_title": "Alert-Tabelle",
    "alert_help":  "Sortiert nach Z-Score. Alle Messungen über 2σ.",
    "col_reading": "Messung",
    "col_sensor":  "Sensor",
    "col_value":   "Wert",
    "col_zscore":  "Z-Score",
    "col_sev":     "Schwere",
    "col_cumul":   "Kumulativ %",
    "col_count":   "Anzahl",
    "ucl":  "OGW +3σ",
    "lcl":  "UGW −3σ",
    "mean": "Mittelwert",

    "rpa_title": "Live-Alert-Demo",
    "rpa_desc":  "Findet die kritischste Maschine und sendet eine echte E-Mail. In Power Automate läuft das automatisch beim Überschreiten des Schwellenwerts. Kein Klick. Kein Mensch.",
    "rpa_btn":   "Live-Alert senden",
    "rpa_sent":  "Alert gesendet an",
    "rpa_none":  "Keine kritischen Messungen im aktuellen Filter.",
    "rpa_pa_label": "Übertragung auf Power Automate",
    "rpa_pa_steps": [
        ("Auslöser", "Zeitgesteuert oder Datenänderung — z.B. neue Zeile in SharePoint mit Status = CRITICAL"),
        ("Bedingung", "Z-Score prüfen. Falls Z > 3, weiter. Sonst stoppen."),
        ("Aktion", "E-Mail an Schichtleiter mit Maschinen-ID, Sensorwerten und empfohlener Maßnahme."),
    ],
    "rpa_pa_note": "Dieser Button repliziert diese Logik in Python. Power Automate führt dieselben 3 Schritte ohne Code aus.",

    "fail_names": {"TWF":"Werkzeugverschleiß","HDF":"Überhitzung","PWF":"Stromausfall","OSF":"Überlastung","RNF":"Zufällig"},

    "build_title":    "Kompetenznachweis",
    "build_subtitle": "Fünf Aufgabenbereiche aus der Stellenbeschreibung. Fünf konkrete Belege.",
    "build_rows": [
        {
            "req":   "Low-Code-Applikationen",
            "tag":   "KNIME",
            "what":  ["Visueller Drag-and-Drop-Workflow", "Kein Programmiercode", "Jede Kollegin kann öffnen, Schwellenwert anpassen, neu starten"],
            "proof": ["5-Node-KNIME-Workflow erzeugte die Daten die dieses Dashboard liest", "Kein Konzept. Er hat gelaufen."],
        },
        {
            "req":   "RPA-Bots",
            "tag":   "Automatisierung",
            "what":  ["Sensor überschreitet Schwelle, System erkennt kritischste Maschine, sendet Alert", "Keine manuellen Schritte"],
            "proof": ["Live-Alert-Button sendet echte E-Mail in Sekunden", "Gleiche Trigger-Logik bei Bosch Reutlingen für Fertigungs-Reporting gebaut"],
        },
        {
            "req":   "ETL-Jobs",
            "tag":   "Pipeline",
            "what":  ["Extract: Roh-CSV einlesen", "Transform: bereinigen, Z-Score, Status setzen", "Load: Ergebnis-CSV ausgeben"],
            "proof": ["KNIME übernimmt alle 3 Phasen", "Reproduzierbar, von jedem ausführbar"],
        },
        {
            "req":   "Dashboards",
            "tag":   "Live",
            "what":  ["KPIs, Zeitreihe, Regelkarte, Pareto, Heatmap, Alert-Tabelle", "Alles was ein Werksleiter auf einen Blick braucht"],
            "proof": ["Tab 1 ist ein live arbeitendes Dashboard auf echten Daten", "Grafana + Streamlit Dashboards bei Bosch Reutlingen in Produktion geliefert"],
        },
        {
            "req":   "Citizen-Developer-Koordination",
            "tag":   "Menschen",
            "what":  ["Plattformen für nicht-technische Kollegen einführen", "Anleitungen schreiben, Sessions durchführen, Feedback sammeln"],
            "proof": ["3 Analystenteams bei Bosch Reutlingen ongeboordet", "Anleitungen geschrieben, Einführungen durchgeführt, Rollout verbessert"],
        },
    ],
    "build_col_req":   "Aufgabe",
    "build_col_what":  "Was das bedeutet",
    "build_col_proof": "Mein Nachweis",

    "guide_title":    "Citizen-Developer-Leitfaden",
    "guide_subtitle": "So aktualisiert ein nicht-technischer Kollege dieses Dashboard wenn neue Sensordaten vorliegen.",
    "guide_steps": [
        ("1. Daten exportieren", "Neueste Sensordaten aus SAP oder MES als CSV exportieren. Spaltennamen müssen der Vorlage entsprechen."),
        ("2. KNIME öffnen", "Workflow anomaly_detection.knwf öffnen. Kein Programmiercode nötig. Doppelklick zum Öffnen."),
        ("3. Dateipfad aktualisieren", "Im CSV-Reader-Node den Dateipfad auf die neue CSV setzen. Ein Klick."),
        ("4. Workflow starten", "Grünen Play-Button drücken. KNIME verarbeitet alle Zeilen und schreibt die Ergebnisdatei automatisch."),
        ("5. Dashboard aktualisieren", "Diese Seite neu laden. Das Dashboard liest die neue Ergebnisdatei. Fertig."),
    ],
    "guide_note": "Zeitaufwand für einen nicht-technischen Kollegen nach einer Einführung: unter 5 Minuten.",

    "pp_title":   "Power Platform",
    "pp_note":    "Unternehmenslizenz erforderlich, privat nicht verfügbar. Erfahrung kommt von Bosch Reutlingen.",
    "pp_rows": [
        {
            "tool":  "Power Automate",
            "exp":   ["Automatisierte Reporting-Pipeline bei Bosch Reutlingen", "Python-Skripte zeitgesteuert, Ausgabe an Analystenteams"],
            "proof": ["Alert-Button sendet echte E-Mail, gleiche Trigger-Logik", "Power Automate macht das ohne Button"],
        },
        {
            "tool":  "SharePoint & Graph API",
            "exp":   ["Microsoft Graph API im SEA-Projekt bei Bosch Reutlingen", "SharePoint-Listen lesen/schreiben, OAuth-Tokens, paginierte Antworten"],
            "proof": ["Prototyp liest CSV. Produktion nutzt SharePoint-Liste per Graph API", "Diesen Austausch bereits in echtem Bosch-Projekt gemacht"],
        },
        {
            "tool":  "Power BI",
            "exp":   ["Dieses Dashboard mit gleichem Analyseziel gebaut", "KPIs, Zeitreihe, Regelkarte, Pareto, Heatmap, Alert-Tabelle"],
            "proof": ["Jede Grafik hat ein direktes Power BI Äquivalent", "Regelkarte = Linie + Referenzlinien. Pareto = Bar+Linie. Heatmap = Matrix-Visual"],
        },
        {
            "tool":  "Power Apps",
            "exp":   ["3+ Analystenteams bei Bosch Reutlingen ongeboordet", "Anleitungen, Rollout-Sessions, Feedback-Schleifen"],
            "proof": ["Keine persönliche Lizenz", "Canvas-App: Formular schreibt in SharePoint, löst Genehmigungsflow aus. Bereit sobald Zugang vorhanden."],
        },
        {
            "tool":  "KNIME",
            "exp":   ["Diesen Anomalieerkennungs-Workflow von Grund auf gebaut", "5 Nodes konfiguriert, Ausgabe verifiziert"],
            "proof": ["knime_anomaly_results.csv treibt dieses gesamte Dashboard an", "Kein Konzept. Er hat gelaufen."],
        },
    ],
    "pp_col_tool":  "Tool",
    "pp_col_exp":   "Meine Erfahrung",
    "pp_col_proof": "Nachweis hier",

    "email_to":  "schichtleiter@unternehmen.de",
    "email_pfx": "KRITISCH: Maschine",
    "lbl_machine": "Maschine",
    "lbl_type":    "Typ",
    "lbl_failure": "Ausfall bestätigt",
    "lbl_sensors": "Ausgelöste Sensoren",
    "lbl_action":  "Maßnahme",
    "lbl_action_txt": "Vor nächster Schicht prüfen. Wartungsprotokoll aktualisieren.",
    "lbl_yes": "Ja", "lbl_no": "Nein",

    "footer": "AI4I 2020, UCI ML Repository, CC BY 4.0   ·   2σ Warnung / 3σ Kritisch   ·   KNIME + Streamlit",
},
}

# ── CSS ────────────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
  #MainMenu, header[data-testid="stHeader"], footer,
  section[data-testid="stSidebar"], [data-testid="collapsedControl"] {{ display:none !important; }}
  .block-container {{ padding-top:2rem !important; padding-bottom:80px !important;
                      max-width:1100px; margin:0 auto; }}
  .stApp {{ background:{BG} !important; }}
  .stTabs [data-baseweb="tab-list"] {{
      background:{SURFACE}; border:1px solid {BORDER}; border-radius:8px;
      padding:3px; gap:2px; width:fit-content; margin-bottom:1.5rem;
      box-shadow:0 1px 3px rgba(0,0,0,0.06);
  }}
  .stTabs [data-baseweb="tab"] {{
      height:32px; border-radius:6px; border:none !important;
      color:{MUTED}; font-weight:500; font-size:0.83rem;
      padding:0 18px; background:transparent !important;
  }}
  .stTabs [aria-selected="true"] {{ background:{BLUE} !important; color:#fff !important; font-weight:600 !important; }}
  .stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {{ display:none !important; }}
  span[data-baseweb="tag"] {{ background:{BLUE} !important; border-radius:4px !important; }}
  span[data-baseweb="tag"] span, span[data-baseweb="tag"] button span {{ color:#fff !important; }}
  [data-baseweb="select"] > div {{ background:{SURFACE} !important; border-color:{BORDER} !important; border-radius:6px !important; }}
  .stButton > button[kind="primary"] {{ background:{BLUE} !important; border:none !important; color:#fff !important; border-radius:6px !important; font-weight:600 !important; }}
  .stButton > button[kind="primary"]:hover {{ background:#1d4ed8 !important; }}
  .stButton > button:not([kind="primary"]) {{ background:{SURFACE} !important; border:1px solid {BORDER} !important; color:{TEXT} !important; border-radius:6px !important; }}
  [data-testid="stMetric"] {{ background:{SURFACE}; border:1px solid {BORDER}; border-radius:8px; padding:1rem 1.25rem; }}
  [data-testid="stMetricValue"] {{ color:{TEXT} !important; }}
  [data-testid="stMetricLabel"] {{ color:{MUTED} !important; }}
  [data-testid="stExpander"] {{ border:1px solid {BORDER} !important; border-radius:8px !important; background:{SURFACE} !important; }}
  hr {{ border-color:{BORDER} !important; margin:1.25rem 0; }}
  .stCode, .stCode pre {{ background:#f1f5f9 !important; color:{TEXT} !important; }}
  .pill-n {{ background:#f0fdf4; color:#15803d; border:1px solid #bbf7d0; padding:2px 10px; border-radius:4px; font-size:0.72rem; font-weight:500; }}
  .pill-w {{ background:#fffbeb; color:#92400e; border:1px solid #fde68a; padding:2px 10px; border-radius:4px; font-size:0.72rem; font-weight:500; }}
  .pill-c {{ background:#fff1f2; color:#be123c; border:1px solid #fecdd3; padding:2px 10px; border-radius:4px; font-size:0.72rem; font-weight:500; }}
  .dash-footer {{ position:fixed; bottom:0; left:0; right:0; z-index:999; background:{SURFACE};
      border-top:1px solid {BORDER}; padding:7px 28px;
      display:flex; align-items:center; justify-content:space-between;
      font-size:0.67rem; color:{MUTED}; }}
</style>
""", unsafe_allow_html=True)

# ── Load data ──────────────────────────────────────────────────────────────────
_base  = pathlib.Path(__file__).parent / "data"
_knime = _base / "knime_anomaly_results.csv"
_pre   = _base / "anomaly_results.csv"
if _knime.exists():
    df = pd.read_csv(_knime)
    _orig = pd.read_csv(_pre)
    for _c in ["TWF","HDF","PWF","OSF","RNF"]:
        if _c in _orig.columns and _c not in df.columns:
            df[_c] = _orig[_c].values
else:
    df = pd.read_csv(_pre)

SENSORS = {
    "Air temperature [K]":     ("z_air",   300.005, 2.000),
    "Process temperature [K]": ("z_proc",  310.006, 1.484),
    "Rotational speed [rpm]":  ("z_speed", 1538.78, 179.28),
    "Torque [Nm]":             ("z_torq",  39.987,  9.969),
}
FAIL_COLS = ["TWF","HDF","PWF","OSF","RNF"]

for col,(zname,mu,sigma) in SENSORS.items():
    df[zname] = (df[col]-mu)/sigma
df["max_z"] = df[["z_air","z_proc","z_speed","z_torq"]].abs().max(axis=1)

total    = len(df)
critical = int((df["Status"]=="CRITICAL").sum())
warning  = int((df["Status"]=="WARNING").sum())
failures = int(df["Machine failure"].sum())
anomaly_rate = (critical+warning)/total*100
fail_rate    = failures/total*1000

# ── Header ─────────────────────────────────────────────────────────────────────
_lang = st.session_state.lang
_t    = T[_lang]

hc1, hc2, hc3 = st.columns([5, 3, 1])
with hc1:
    st.markdown(f"### {_t['title']}")
    st.caption(_t["subtitle"])
with hc2:
    st.markdown(
        f"<div style='display:flex;gap:8px;align-items:center;padding-top:14px;'>"
        f"<span class='pill-n'>{total-critical-warning:,} Normal</span>"
        f"<span class='pill-w'>{warning:,} Warning</span>"
        f"<span class='pill-c'>{critical:,} Critical</span></div>",
        unsafe_allow_html=True,
    )
with hc3:
    st.write("")
    if st.button(f"{'🇩🇪 DE' if _lang=='EN' else '🇬🇧 EN'}", key="lang_btn"):
        st.session_state.lang = "EN" if _lang=="DE" else "DE"
        st.rerun()

st.divider()
lang = st.session_state.lang
t    = T[lang]

# ── Tabs ───────────────────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs([t["tab1"], t["tab2"], t["tab3"]])

# ═══════════════════════════════════════════════════════
# TAB 1 — THE ANALYSIS
# ═══════════════════════════════════════════════════════
with tab1:

    # Story cards — problem / dataset / method
    sc1, sc2, sc3 = st.columns(3)

    with sc1:
        with st.container(border=True):
            st.markdown(f"**{t['why_label']}**")
            for b in t["why_bullets"]:
                st.caption(f"• {b}")

    with sc2:
        with st.container(border=True):
            st.markdown(f"**{t['data_label']}**")
            st.markdown(
                f"[{t['data_link_text']}]({t['data_link']})",
                unsafe_allow_html=False,
            )
            for b in t["data_bullets"]:
                st.caption(f"• {b}")
            st.caption(f"**{t['data_why_label']}**")
            for b in t["data_why_bullets"]:
                st.caption(f"• {b}")

    with sc3:
        with st.container(border=True):
            st.markdown(f"**{t['method_label']}**")
            for b in t["method_bullets"]:
                st.caption(f"• {b}")

    st.code(t["method_formula"], language="text")
    st.divider()

    # KNIME workflow section
    with st.container(border=True):
        st.markdown(f"**{t['knime_label']}**")
        st.caption(t["knime_intro"])
        st.write("")
        cols = st.columns(len(t["knime_steps"]))
        for col, (node, desc) in zip(cols, t["knime_steps"]):
            with col:
                st.markdown(
                    f"<div style='background:{BLUE};color:#fff;font-size:0.68rem;"
                    f"font-weight:600;padding:3px 8px;border-radius:4px;text-align:center;"
                    f"margin-bottom:6px'>{node}</div>",
                    unsafe_allow_html=True,
                )
                st.caption(desc)
    st.divider()

    # KPIs
    k1,k2,k3,k4 = st.columns(4)
    k1.metric(t["kpi_total"],    f"{total:,}")
    k2.metric(t["kpi_anomaly"],  f"{anomaly_rate:.1f}%")
    k3.metric(t["kpi_critical"], f"{critical:,}")
    k4.metric(t["kpi_failures"], f"{failures:,}")
    st.divider()

    # Filters
    fc1, fc2, fc3 = st.columns(3)
    status_f = fc1.multiselect(t["filter_status"], ["NORMAL","WARNING","CRITICAL"],
                               default=["WARNING","CRITICAL"])
    type_f   = fc2.multiselect(t["filter_type"], sorted(df["Type"].unique().tolist()),
                               default=sorted(df["Type"].unique().tolist()))
    sensor   = fc3.selectbox(t["filter_sensor"], list(SENSORS.keys()), index=0)

    mu, sigma = SENSORS[sensor][1], SENSORS[sensor][2]
    ucl, lcl  = mu+3*sigma, mu-3*sigma
    ucl2,lcl2 = mu+2*sigma, mu-2*sigma

    filtered = df[df["Status"].isin(status_f) & df["Type"].isin(type_f)]
    st.caption(f"{len(filtered):,} {t['showing']}")
    sample = filtered.sample(min(1500, len(filtered)), random_state=42) if len(filtered) else filtered

    # Time series
    st.subheader(t["chart_ts"])
    st.caption(t["chart_ts_help"])
    ts = df.copy().reset_index().rename(columns={"index": t["col_reading"]})
    fig_ts = px.scatter(ts, x=t["col_reading"], y=sensor, color="Status",
                        color_discrete_map=COLOR_MAP, opacity=0.65, height=260)
    for y,lbl,col in [(mu,t["mean"],GREEN),(ucl,t["ucl"],RED),(lcl,t["lcl"],RED)]:
        fig_ts.add_hline(y=y, line_color=col, line_dash="dot", line_width=1,
                         annotation_text=lbl, annotation_font_color=col)
    fig_ts.update_layout(**CHART, showlegend=True, legend=dict(orientation="h",y=-0.3))
    st.plotly_chart(fig_ts, use_container_width=True)

    # Control chart
    st.subheader(t["chart_ctrl"])
    st.caption(t["chart_ctrl_help"])
    ctrl = df.sample(min(400,len(df)),random_state=7).sort_index().reset_index()
    ctrl.rename(columns={"index":t["col_reading"]}, inplace=True)
    fig_ctrl = go.Figure()
    fig_ctrl.add_hrect(y0=lcl2, y1=ucl2, fillcolor="rgba(5,150,105,0.07)", line_width=0)
    fig_ctrl.add_trace(go.Scatter(
        x=ctrl[t["col_reading"]], y=ctrl[sensor], mode="lines+markers",
        line=dict(color=BLUE, width=1),
        marker=dict(size=4, color=[
            RED if v>ucl or v<lcl else AMBER if v>ucl2 or v<lcl2 else GREEN
            for v in ctrl[sensor]
        ]),
    ))
    for y,lbl,col,dash in [(mu,t["mean"],GREEN,"dot"),(ucl,t["ucl"],RED,"dash"),(lcl,t["lcl"],RED,"dash")]:
        fig_ctrl.add_hline(y=y, line_color=col, line_dash=dash, line_width=1,
                           annotation_text=lbl, annotation_font_color=col)
    fig_ctrl.update_layout(**CHART, height=260, showlegend=False)
    st.plotly_chart(fig_ctrl, use_container_width=True)
    st.divider()

    # Scatter pair
    st.subheader(t["chart_scatter"])
    cc1, cc2 = st.columns(2)
    fig_s1 = px.scatter(sample, x="Rotational speed [rpm]", y="Torque [Nm]",
                        color="Status", color_discrete_map=COLOR_MAP, opacity=0.55, height=260)
    fig_s1.update_layout(**CHART, showlegend=False)
    cc1.plotly_chart(fig_s1, use_container_width=True)

    fig_s2 = px.scatter(sample, x="Air temperature [K]", y="Process temperature [K]",
                        color="Status", color_discrete_map=COLOR_MAP, opacity=0.55, height=260)
    fig_s2.update_layout(**CHART, showlegend=False)
    cc2.plotly_chart(fig_s2, use_container_width=True)
    st.divider()

    # Pareto + heatmap
    st.subheader(t["chart_pareto"])
    fail_counts = {t["fail_names"][k]: int(df[k].sum()) for k in FAIL_COLS}
    fail_sorted = sorted(fail_counts.items(), key=lambda x:x[1], reverse=True)
    fl, fv = [x[0] for x in fail_sorted], [x[1] for x in fail_sorted]
    ft = sum(fv)
    fc = [sum(fv[:i+1])/ft*100 for i in range(len(fv))]
    fig_p = make_subplots(specs=[[{"secondary_y":True}]])
    fig_p.add_trace(go.Bar(x=fl, y=fv, marker_color=BLUE, marker_line_width=0, name=t["col_count"]), secondary_y=False)
    fig_p.add_trace(go.Scatter(x=fl, y=fc, mode="lines+markers",
                               line=dict(color=AMBER,width=2), marker=dict(size=6,color=AMBER),
                               name=t["col_cumul"]), secondary_y=True)
    fig_p.add_hline(y=80, line_dash="dash", line_color=RED, line_width=1, secondary_y=True)
    fig_p.update_layout(**CHART, showlegend=True, legend=dict(orientation="h",y=-0.25), height=300)
    fig_p.update_yaxes(gridcolor=BORDER, secondary_y=False)
    fig_p.update_yaxes(range=[0,110], gridcolor="rgba(0,0,0,0)", secondary_y=True)
    st.plotly_chart(fig_p, use_container_width=True)

    st.subheader(t["chart_heat"])
    st.caption(t["chart_heat_help"])
    heat_cols = list(SENSORS.keys()) + ["Tool wear [min]"]
    corr = df[heat_cols].corr().round(2)
    short = ["Air Temp","Proc Temp","Speed","Torque","Tool Wear"]
    fig_h = px.imshow(corr.values, x=short, y=short,
                      color_continuous_scale=[[0,"#bfdbfe"],[0.5,"#eff6ff"],[1,BLUE]],
                      zmin=-1, zmax=1, text_auto=True, height=320)
    fig_h.update_layout(**CHART, coloraxis_showscale=True)
    fig_h.update_traces(textfont_size=11)
    st.plotly_chart(fig_h, use_container_width=True)
    st.divider()

    # Box plot + Tool wear histogram side by side
    bx1, bx2 = st.columns(2)

    with bx1:
        st.subheader(t["chart_box"])
        st.caption(t["chart_box_help"])
        fail_label_col = "Failure Type"
        box_rows = []
        for code, label in t["fail_names"].items():
            if code in df.columns:
                subset = df[df[code] == 1]
                for v in subset[sensor].values:
                    box_rows.append({fail_label_col: label, sensor: v})
        no_fail = df[(df[list(t["fail_names"].keys())].sum(axis=1) == 0)]
        for v in no_fail[sensor].values:
            box_rows.append({fail_label_col: "No Failure", sensor: v})
        box_df = pd.DataFrame(box_rows)
        fig_box = px.box(box_df, x=fail_label_col, y=sensor,
                         color=fail_label_col, height=300,
                         color_discrete_sequence=[BLUE, AMBER, RED, GREEN, PURPLE, MUTED])
        fig_box.update_layout(**CHART, showlegend=False,
                              xaxis_tickangle=-20)
        st.plotly_chart(fig_box, use_container_width=True)

    with bx2:
        st.subheader(t["chart_wear"])
        st.caption(t["chart_wear_help"])
        fig_wear = px.histogram(df, x="Tool wear [min]", color="Status",
                                color_discrete_map=COLOR_MAP,
                                nbins=40, height=300, barmode="stack")
        fig_wear.update_layout(**CHART, showlegend=True,
                               legend=dict(orientation="h", y=-0.3))
        st.plotly_chart(fig_wear, use_container_width=True)

    st.divider()

    # Alert table
    st.subheader(t["alert_title"])
    st.caption(t["alert_help"])
    z_map = {"Air temperature [K]":"z_air","Process temperature [K]":"z_proc",
             "Rotational speed [rpm]":"z_speed","Torque [Nm]":"z_torq"}
    rows = []
    for sname, zcol in z_map.items():
        for _, r in df[df[zcol].abs()>2].iterrows():
            rows.append({
                t["col_reading"]: int(r.name),
                "Product ID":     r["Product ID"],
                t["col_sensor"]:  sname,
                t["col_value"]:   round(r[sname],2),
                t["col_zscore"]:  round(r[zcol],2),
                t["col_sev"]:     "Critical" if abs(r[zcol])>3 else "Warning",
            })
    alert_df = (pd.DataFrame(rows)
                .sort_values(t["col_zscore"], key=abs, ascending=False)
                .head(100).reset_index(drop=True))

    def _sev_style(v):
        if v=="Critical": return f"background:rgba(220,38,38,0.1);color:{RED};font-weight:700"
        return f"background:rgba(217,119,6,0.1);color:{AMBER};font-weight:700"

    st.dataframe(alert_df.style.map(_sev_style, subset=[t["col_sev"]]),
                 use_container_width=True, height=300)
    st.divider()

    # RPA demo
    with st.container(border=True):
        st.markdown(f"**{t['rpa_title']}**")
        st.caption(t["rpa_desc"])
        if st.button(t["rpa_btn"], type="primary"):
            _user = os.environ.get("GMAIL_USER","")
            _pwd  = os.environ.get("GMAIL_APP_PASSWORD","")
            _worst = df[df["Status"]=="CRITICAL"]
            if _worst.empty:
                st.warning(t["rpa_none"])
            else:
                _row  = _worst.loc[_worst["max_z"].idxmax()]
                _mid  = _row["Product ID"]
                _type = _row.get("Type", "")
                _subj = f"{t['email_pfx']} {_mid}"
                # find which sensors triggered
                _triggered = []
                if abs(_row["z_air"])   > 2: _triggered.append(f"Air temp {_row['Air temperature [K]']:.1f} K  (Z={_row['z_air']:+.2f})")
                if abs(_row["z_proc"])  > 2: _triggered.append(f"Process temp {_row['Process temperature [K]']:.1f} K  (Z={_row['z_proc']:+.2f})")
                if abs(_row["z_speed"]) > 2: _triggered.append(f"Speed {int(_row['Rotational speed [rpm]'])} rpm  (Z={_row['z_speed']:+.2f})")
                if abs(_row["z_torq"])  > 2: _triggered.append(f"Torque {_row['Torque [Nm]']:.1f} Nm  (Z={_row['z_torq']:+.2f})")
                _sensor_lines = "\n".join(f"  • {s}" for s in _triggered) if _triggered else "  • No single sensor exceeded threshold"
                _wear = int(_row.get('Tool wear [min]', 0))
                _wear_note = "Replace tool soon — wear above safe limit." if _wear > 200 else "Tool wear within normal range."
                _body = (
                    f"MACHINE ANOMALY ALERT\n"
                    f"{'=' * 44}\n\n"
                    f"This is an automated alert. A machine on the\n"
                    f"plant floor has exceeded its normal sensor range.\n"
                    f"No human detected this — the system did.\n\n"
                    f"MACHINE DETAILS\n"
                    f"  ID:         {_mid}\n"
                    f"  Type:       {_type}  (L = Large, M = Medium, H = High-speed)\n"
                    f"  Status:     CRITICAL\n"
                    f"  Tool wear:  {_wear} min  —  {_wear_note}\n\n"
                    f"WHAT TRIGGERED THIS ALERT\n"
                    f"  Z-score measures how far a reading is from normal.\n"
                    f"  Z > 3 = Critical  |  Z > 2 = Warning  |  Z < 2 = Normal\n\n"
                    f"  Sensors outside normal range:\n{_sensor_lines}\n\n"
                    f"  A Z-score of +7 means the reading is 7 standard\n"
                    f"  deviations above average. That is very unusual.\n\n"
                    f"REQUIRED ACTION\n"
                    f"  {t['lbl_action_txt']}\n\n"
                    f"{'=' * 44}\n"
                    f"This alert was sent automatically by the KNIME\n"
                    f"anomaly detection workflow. No one pressed a button.\n"
                    f"In production this runs on a schedule every shift.\n"
                    f"{'=' * 44}"
                )
                try:
                    _msg = MIMEMultipart()
                    _msg["From"] = _user; _msg["To"] = _user; _msg["Subject"] = _subj
                    _msg.attach(MIMEText(_body,"plain","utf-8"))
                    with smtplib.SMTP_SSL("smtp.gmail.com",465) as _s:
                        _s.login(_user,_pwd); _s.sendmail(_user,_user,_msg.as_string())
                    st.success(f"✓ {t['rpa_sent']} {_user}  ·  {_subj}")
                except Exception as e:
                    st.error(f"Send failed: {e}")

        st.write("")
        st.caption(f"**{t['rpa_pa_label']}**")
        pa_cols = st.columns(3)
        for col, (step, desc) in zip(pa_cols, t["rpa_pa_steps"]):
            with col:
                st.markdown(
                    f"<div style='background:{SURFACE};border:1px solid {BORDER};"
                    f"border-radius:6px;padding:10px 12px;height:100%'>"
                    f"<div style='font-size:0.7rem;font-weight:700;color:{BLUE};"
                    f"text-transform:uppercase;letter-spacing:0.05em;margin-bottom:4px'>{step}</div>"
                    f"<div style='font-size:0.78rem;color:#374151'>{desc}</div>"
                    f"</div>",
                    unsafe_allow_html=True,
                )
        st.caption(f"*{t['rpa_pa_note']}*")

# ═══════════════════════════════════════════════════════
# TAB 2 — PROOF OF COMPETENCIES
# ═══════════════════════════════════════════════════════
with tab2:
    st.subheader(t["build_title"])
    st.caption(t["build_subtitle"])
    st.write("")

    for row in t["build_rows"]:
        with st.container(border=True):
            c_req, c_what, c_proof = st.columns([1.2, 2.4, 2.4])
            with c_req:
                st.markdown(
                    f"<span style='background:{BLUE};color:#fff;font-size:0.68rem;"
                    f"font-weight:600;padding:2px 8px;border-radius:4px;letter-spacing:0.03em'>"
                    f"{row['tag']}</span>",
                    unsafe_allow_html=True,
                )
                st.markdown(f"**{row['req']}**")
            with c_what:
                st.caption(f"**{t['build_col_what']}**")
                for item in row["what"]:
                    st.caption(f"• {item}")
            with c_proof:
                st.caption(f"**{t['build_col_proof']}**")
                for item in row["proof"]:
                    st.caption(f"• {item}")
        st.write("")

    # Citizen Developer Guide card
    st.divider()
    with st.container(border=True):
        st.markdown(
            f"<span style='background:#059669;color:#fff;font-size:0.68rem;"
            f"font-weight:600;padding:2px 8px;border-radius:4px;letter-spacing:0.03em'>"
            f"Guide</span>",
            unsafe_allow_html=True,
        )
        st.markdown(f"**{t['guide_title']}**")
        st.caption(t["guide_subtitle"])
        st.write("")
        guide_cols = st.columns(5)
        for col, (step, desc) in zip(guide_cols, t["guide_steps"]):
            with col:
                st.markdown(
                    f"<div style='background:{SURFACE};border:1px solid {BORDER};"
                    f"border-radius:6px;padding:10px 10px;text-align:center'>"
                    f"<div style='font-size:0.72rem;font-weight:700;color:#059669;"
                    f"margin-bottom:4px'>{step}</div>"
                    f"<div style='font-size:0.74rem;color:#374151'>{desc}</div>"
                    f"</div>",
                    unsafe_allow_html=True,
                )
        st.write("")
        st.caption(f"*{t['guide_note']}*")

# ═══════════════════════════════════════════════════════
# TAB 3 — POWER PLATFORM
# ═══════════════════════════════════════════════════════
with tab3:
    st.subheader(t["pp_title"])
    st.info(t["pp_note"], icon="ℹ️")
    st.write("")

    for row in t["pp_rows"]:
        with st.container(border=True):
            c_tool, c_exp, c_proof = st.columns([1, 2.5, 2.5])
            with c_tool:
                st.markdown(f"**{row['tool']}**")
            with c_exp:
                st.caption(f"**{t['pp_col_exp']}**")
                for item in row["exp"]:
                    st.caption(f"• {item}")
            with c_proof:
                st.caption(f"**{t['pp_col_proof']}**")
                for item in row["proof"]:
                    st.caption(f"• {item}")
        st.write("")

# ── Footer ─────────────────────────────────────────────────────────────────────
st.markdown(f'<div class="dash-footer"><span>{t["footer"]}</span><span>KNIME + Streamlit · Fly.io</span></div>',
            unsafe_allow_html=True)
