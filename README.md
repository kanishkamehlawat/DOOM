# DOOM — BACHALO

**Cyber Defense & Counterfactual Response Simulator**  
> *"Test every response before you make it."*

Most dashboards stop at **"attack detected."** **DOOM — BACHALO** shows what happens next: it compares **4 possible responses** side by side—**Do Nothing**, **Block**, **Isolate**, and **Decoy**—showing devices saved, services lost, breach impact, and offline impact before you act.

---

## Live Links

- **Live App:** [https://doom-bachale.streamlit.app/](https://doom-bachale.streamlit.app/) ( if asleep, click "Yes, get this app back up!" (takes ~30–60s to wake))
- **Source Code:** [https://github.com/kanishkamehlawat/DOOM](https://github.com/kanishkamehlawat/DOOM)

> **Note for Reviewers:** The live app is hosted on **Streamlit Community Cloud**. If it appears asleep due to inactivity, click **"Yes, get this app back up!"** and wait **~30–60 seconds** for it to wake up. All network traffic and defensive actions inside the simulator are simulated for safe demonstration (you can also upload your own traffic logs via the CSV scanner).

---

## Key Features

1. **Hybrid Anomaly Detection (Pure-Python Isolation Forest + 3× Rule)**
   - Custom **pure-Python Isolation Forest** (zero `scikit-learn` DLL dependency) combined with a static `3×` baseline ratio check.
   - Alert threshold: **Suspicion Score `> 0.62` OR any metric `> 3×` normal**.
   - Detects both single-metric spikes (`DDoS Spike`, `Brute Force`, `Data Exfiltration`) and coordinated multi-metric shifts (`Stealth Zero-Day` that stays below `3×` on every individual metric).

2. **Weighted Dijkstra Attack Propagation**
   - Models an 8-device enterprise topology (`API Router`, `Main Server`, `Finance DB`, `Backup Node`, `Auth Gateway`, `Admin Laptop`, `User Portal`, `IoT Cam`) with per-device criticality (`1–10`) and resistance weights.
   - Computes the shortest propagation path and cost toward **`Finance DB`** and visualizes reaction-delay blast radius.

3. **4-Way Response Simulator (Counterfactual Comparison)**
   - Directly compares **Do Nothing**, **Block** (cut link), **Isolate** (disconnect node), and **Decoy** (divert traffic to a simulated honeypot).
   - Displays **Saved / Lost** device counts, **Breach Impact**, **Offline Impact**, and automatically marks the best option **`★ RECOMMENDED`**.

4. **CSV Batch Anomaly Scanner**
   - Upload any `.csv` file with columns `requests_per_sec, failed_logins, data_out_mb` (optional: `device`) to scan rows with the same hybrid detector.
   - Includes a one-click **`Download Sample CSV (30 rows)`** button and highlights anomalies that the static `3×` rule alone misses.

5. **Live Model Benchmark & Incident Export**
   - Expandable benchmark panel computed live on a held-out labeled test set (`seed 999`, separate from training).
   - Tracks operator actions in an **Incident Log** with one-click **`.txt` report export**.

6. **Interactive UI & Dual Themes**
   - 3-screen flow: **5s Load Screen** → **Feature Showcase Home** → **Command Center**.
   - Interactive HTML5 Canvas network map with hover tooltips, zone bands, kill-chain bar, and inline legend.
   - Switch anytime between **Obsidian Dark** and **Steel Mode** (matte brushed sage-titanium) with synthesized Web Audio SFX.

---

## Live Benchmark (Held-Out Test Set, `n = 240`, `seed 999`)

| Detector | Precision | Recall | F1-Score | Stealth Detected | TP / FP / FN / TN |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **DOOM Hybrid (`IF > 0.62 OR 3×`)** | 99.2% | 100.0% | **99.6%** | **30 / 30** | 120 / 1 / 0 / 119 |
| Isolation Forest alone (`> 0.62`) | 98.3% | 49.2% | 65.6% | 30 / 30 | 59 / 1 / 61 / 119 |
| Static `3×` Rule alone | 100.0% | 75.0% | 85.7% | 0 / 30 | 90 / 0 / 30 / 120 |

*(You can reproduce these numbers live inside the app under **Live Model Benchmark**.)*

---

## Tech Stack

- **Frontend / App Framework:** Streamlit (Python)
- **Graph & Pathfinding:** NetworkX (weighted Dijkstra shortest path & blast radius)
- **Anomaly Detection:** Custom pure-Python Isolation Forest (`math`, `random`)
- **Visualizations & Audio:** HTML5 Canvas (`radar_canvas.py`, `doom_figure.py`, `home_screen.py`) + Web Audio API (no external audio files)
- **Data Processing:** Python stdlib (`csv`, `io`, `datetime`)

---

## Project Structure

```text
├── app.py                  # Main Streamlit app, ML detector, simulation, CSV scanner & benchmark
├── home_screen.py          # Screen 1 (5s loader) & Screen 2 (feature showcase + theme support)
├── radar_canvas.py         # Interactive HTML5 Canvas network topology map
├── doom_figure.py          # Animated Command Center header & Web Audio synth controls
├── requirements.txt        # Minimal dependencies: streamlit, networkx
├── .streamlit/config.toml  # Base theme & minimal client toolbar config
└── assets/                 # Branding & visual assets (base64-embedded at runtime)
    ├── center_card.jpg
    ├── doom_figure.jpg
    ├── doom_logo.jpg
    └── sidebar_emblem.jpg
```

---

## Run Locally

```bash
git clone https://github.com/kanishkamehlawat/DOOM.git
cd DOOM
pip install -r requirements.txt
python -m streamlit run app.py
```

*(Using `python -m streamlit run app.py` works reliably across environments, including Windows systems where unsigned `streamlit.exe` wrappers may be blocked.)*

---

## CSV Upload Format Example

```csv
device,requests_per_sec,failed_logins,data_out_mb
API Router,98,3,10
IoT Cam,940,3,12
Auth Gateway,128,82,11
Finance DB,110,4,155
Main Server,260,8,28
```
