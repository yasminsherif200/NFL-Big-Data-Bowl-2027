# NFL Big Data Bowl 2027 — Combine Tracking to NFL Route Speed

[![Live Dashboard](https://img.shields.io/badge/Live%20Dashboard-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://nfl-game-prediction.streamlit.app/)
[![Data Docs](https://img.shields.io/badge/Data%20Documentation-GitHub%20Pages-013369?logo=github&logoColor=white)](https://abdelhaleem1.github.io/nfl-big-data-bowl-2027-docs/)
[![Competition](https://img.shields.io/badge/Kaggle-NFL%20Big%20Data%20Bowl%202027-20BEFF?logo=kaggle&logoColor=white)](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/overview)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](#getting-started)

**Does frame-by-frame tracking from the NFL Scouting Combine 40-yard dash reveal speed traits that the official stopwatch misses?**

This repository contains the end-to-end exploratory data analysis, feature engineering, cross-draft-class modeling, Kaggle write-ups, and an interactive Streamlit dashboard built for the **NFL Big Data Bowl 2027**.

- **Live Web App:** [https://nfl-game-prediction.streamlit.app/](https://nfl-game-prediction.streamlit.app/)
- **Data Documentation:** [https://abdelhaleem1.github.io/nfl-big-data-bowl-2027-docs/](https://abdelhaleem1.github.io/nfl-big-data-bowl-2027-docs/)

---

## Core Question & Key Findings

Two wide receivers can post identical 40-yard dash times while accelerating and sustaining top speed very differently. Using **2023–2025 draft classes** (107 Combine WRs → **68 study receivers** with complete official times, clean sprint tracking, and ≥5 eligible rookie regular-season routes across **13,574 routes**), we tested whether **tracked late-sprint speed** (median sensor speed between 25 and 35 yards) improves predictions of rookie NFL route speed beyond the official stopwatch.

### Headline Results (Leave-One-Draft-Class-Out Validation)

Each model is trained on two draft classes and evaluated on the unseen third class (2023, 2024, and 2025). The target is each receiver's median **route-type-adjusted 95th-percentile route speed** (yd/s relative to the route-type mean).

| Model | Inputs | Pooled Held-Out MAE (yd/s) | Pooled RMSE (yd/s) |
|---|---|---:|---:|
| Training median (baseline) | None | 0.244 | 0.295 |
| 40 time only | Official 40 time | 0.232 | 0.287 |
| 40 time + 10-yard split | Official 40 + 10-yd split | 0.234 | 0.289 |
| **40 time + tracked late speed** | **Official 40 + 25–35 yd speed** | **0.214** | **0.273** |
| Both times + tracked late speed | Official 40 + split + 25–35 yd speed | 0.214 | 0.275 |
| All dash features *(Ridge/linear app model)* | 7 Combine dash features | 0.222 | — |

- **7.8% MAE reduction:** Adding tracked late-dash speed to the official 40-yard time lowered pooled held-out MAE from **0.232 to 0.214 yd/s** (95% paired bootstrap CI: **−0.032 to −0.004 yd/s**).
- **Consistent across every draft class:** The two-feature model outperformed 40-time-only in all three held-out classes — **2023** (0.217 vs. 0.239), **2024** (0.222 vs. 0.237), and **2025** (0.200 vs. 0.217 yd/s).
- **Simpler generalized better:** At N = 68 receivers, the compact two-feature model (`forty` + `late_dash_speed`) beat the 7-feature model (0.214 vs. 0.222 yd/s).
- **Go-route companion study:** Restricting strictly to vertical go routes (64 WRs, 2,730 routes; train 2023–2024, test 2025) showed the same pattern, reducing held-out MAE by **9.7%** (0.276 → 0.249 yd/s; 95% CI: −0.050 to −0.004 yd/s). See [`kaggle submissions/Kaggle_Writeup.md`](kaggle%20submissions/Kaggle_Writeup.md) and [`kaggle submissions/WR_40yard_writeup.md`](kaggle%20submissions/WR_40yard_writeup.md).

<p align="center">
  <img src="kaggle%20submissions/figures/03_mae_by_model.png" alt="Held-out MAE by model across draft classes" width="56.4%" />&nbsp;
  <img src="kaggle%20submissions/figures/02_heldout_residuals.png" alt="Held-out late-speed residual vs route-speed residual" width="41.6%" />
</p>
<p align="center">
  <em>Left: held-out MAE by model (bars = pooled, dots = 2023–2025 classes). Right: held-out late-speed residual vs. route-speed residual (r = 0.35).</em>
</p>

---

## Interactive Web Dashboard

Explore the full analysis, heatmaps, and live model predictions at **[nfl-game-prediction.streamlit.app](https://nfl-game-prediction.streamlit.app/)**.

The dashboard (`dashboard/app.py`) reads pre-aggregated tables from `dashboard/data/` and serialized models from `models/` for sub-second loading, features an NFL-themed design with a **Light / Dark mode toggle** and colour-blind-safe palettes, and includes **8 sections**:

1. **Overview** — Dataset scale, research question, and headline results.
2. **Data quality** — Combine test coverage, career exposure by draft class, and key audit checks.
3. **Combine profile** — Draft status, 40-yard time distributions by position, college conferences, and drill library.
4. **Drill heatmap** — Position-group density heatmaps for every Combine drill plus single-player path traces.
5. **Game heatmap** — Real NFL field density heatmaps by position group and season, plus single-play route traces.
6. **In-game movement** — Route frequencies, defensive coverage types, alignments, receiver separation, and cushion.
7. **Model results** — Leave-one-class-out errors, feature effects, and Combine vs. NFL speed scatter plots.
8. **Try the model** — Interactive predictor that takes Combine dash inputs, outputs relative route speed, translates it into expected speed on any chosen route (`GO`, `POST`, `CROSS`, `SLANT`, etc.), compares against the stopwatch-only model, and flags out-of-range inputs.

A lightweight standalone predictor app is also available in [`demo/app.py`](demo/app.py).

---

## Dataset & Schema Documentation

For a full table-by-table reference, column definitions, and data notes, see the dedicated documentation site:

> **[NFL Big Data Bowl 2027 — Data Documentation](https://abdelhaleem1.github.io/nfl-big-data-bowl-2027-docs/)**

The complete entity-relationship diagram (all columns and keys across tables) is also defined in [`ERD.puml`](ERD.puml).

| Competition Table | Rows | Category |
|---|---:|---|
| `players.csv` | 510 | Reference |
| `combine_results.csv` | 510 | Reference |
| `player_career_successes.csv` | 510 | Reference |
| `games.csv` | 1,002 | Reference |
| `player_play.csv` | 339,841 | Play data |
| `combine_tracking.csv` | 463,189 | Combine tracking |
| `game_tracking_2023.csv` | 3,665,443 | Game tracking |
| `game_tracking_2024.csv` | 7,827,944 | Game tracking |
| `game_tracking_2025.csv` | 11,160,903 | Game tracking |

*Raw Kaggle CSVs are excluded from version control (`.gitignore`); only lightweight derived dashboard tables (`dashboard/data/`) and trained model artifacts (`models/`) are tracked in the repo.*

---

## Repository Structure

```text
NFL-Big-Data-Bowl-2027/
├── dashboard/                         # Main 8-page Streamlit dashboard (deployed live)
│   ├── app.py                         # Streamlit entry point
│   ├── style.py                       # Shared NFL theme, light/dark tokens & chart helpers
│   ├── prepare_data.py                # Builds dashboard/data/ from raw CSVs and models/
│   ├── requirements.txt               # Dashboard dependencies
│   ├── README.md                      # Dashboard-specific documentation
│   └── data/                          # Precomputed CSV & Parquet tables for fast loading
├── demo/                              # Minimal standalone route-speed predictor app
│   ├── app.py
│   ├── requirements.txt
│   └── README.md
├── model training/                    # Modeling & evaluation notebooks
│   ├── WR_40yard_analysis.ipynb       # Main statistical study, LOCO validation, bootstrap & figures
│   ├── WR_40yard_ML_route_speed.ipynb # ML experiments predicting route speed from dash features
│   └── train_route_speed_model.ipynb  # Exports serialized .pkl models & metadata into models/
├── models/                            # Trained scikit-learn models & evaluation metadata
│   ├── route_speed_40_time.pkl
│   ├── route_speed_40_time_late_speed.pkl
│   ├── route_speed_all_features.pkl
│   ├── metadata.json
│   └── *.csv                          # Study receivers, dash attempts, route speeds & fold errors
├── kaggle submissions/                # Final write-ups, submission notebooks & publication figures
│   ├── WR_40yard_writeup.md           # Full route-speed study write-up
│   ├── WR_40yard_writeup.ipynb
│   ├── Kaggle_Writeup.md              # Go-route focused write-up
│   ├── NFL_Big_Data_Bowl_2027.ipynb
│   └── figures/                       # Generated analysis plots
├── _build_game_tracks.py              # Fast helper script to rebuild dashboard/data/game_tracks.parquet
├── ERD.puml                           # PlantUML entity-relationship diagram of competition tables
├── players.ipynb                      # File-level EDA & data audit notebooks (9 tables)
├── combine_results.ipynb
├── combine_tracking.ipynb
├── games.ipynb
├── player_career_successes.ipynb
├── player_play.ipynb
├── game_tracking_2023.ipynb
├── game_tracking_2024.ipynb
└── Game tracking 2025.ipynb
```

---

## Getting Started

### 1. Run the Dashboard Locally

The precomputed tables in `dashboard/data/` and models in `models/` are already included, so you can launch the dashboard immediately without downloading the raw Kaggle CSVs:

```bash
git clone https://github.com/yasminsherif200/NFL-Big-Data-Bowl-2027.git
cd NFL-Big-Data-Bowl-2027

pip install -r dashboard/requirements.txt pyarrow
streamlit run dashboard/app.py
```

*(You can also open the repository directly in GitHub Codespaces / VS Code Dev Containers via `.devcontainer/devcontainer.json`, which forwards port `8501` automatically.)*

### 2. Run the Standalone Model Demo

```bash
pip install -r demo/requirements.txt
streamlit run demo/app.py
```

### 3. Reproduce Models & Dashboard Tables from Raw Data

If you have downloaded the official Kaggle competition CSVs into a `data/` folder at the project root:

1. Run [`model training/WR_40yard_analysis.ipynb`](model%20training/WR_40yard_analysis.ipynb) to reproduce the cleaning, feature engineering, leave-one-class-out tests, bootstrap intervals, and write-up figures.
2. Run [`model training/train_route_speed_model.ipynb`](model%20training/train_route_speed_model.ipynb) to retrain and export the `.pkl` files and `metadata.json` into `models/`.
3. Run `python dashboard/prepare_data.py` to rebuild the derived tables in `dashboard/data/` (or `python _build_game_tracks.py` to refresh only `game_tracks.parquet`).

---

## Methodology Summary & Caveats

- **Combine late-sprint speed:** Within each validated 40-yard dash attempt (0.1 s cadence, artifact/jump screened), cumulative path distance is computed from the first frame; late speed is the median sensor speed between **25 and 35 yards**, aggregated via median across a player's attempts.
- **Rookie NFL route speed:** Restricted to each receiver's **rookie regular season** (equal observation window across 2023–2025 classes), wide or slot alignment, no motion at snap, and non-nullified plays. For every route with 26 clean frames (snap through 2.5 s), we take the **95th-percentile speed**, subtract the route-type mean (`GO`, `POST`, `CROSS`, `IN`, `OUT`, `HITCH`, `SLANT`, `CORNER`, `FLAT`, `SCREEN`), and take the player's median.
- **Scope & limitations:**
  - Findings apply specifically to **wide receivers** and the **40-yard dash**; they should not be extrapolated to other positions or drills without separate validation.
  - Route speed measures **in-game movement**, not receiving production (targets, separation, and yards also depend on role, coverage, and play design).
  - Sample size is modest (**68 receivers** across three draft classes), so estimates should be used as a scouting tiebreaker alongside film rather than a standalone grade.
