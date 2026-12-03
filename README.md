# Sixth Man Advantage — Compatibility-Based Substitution Dashboard

USC Sports Data Analytics Competition submission: an interactive coaching decision tool that evaluates **1-to-5 player bench substitutions** by **Substitution Advantage** (proposed lineup Projected Net Rating minus active lineup Projected Net Rating, per 100 possessions) given the active teammates, opposing five, and game context.

## Data Boundary & Compliance

- **Organizer-provided data only:** Built exclusively from the provided NBA play-by-play CSVs (`2024-2025_combined_stats.csv` and `2025-2026_combined_stats.csv`). No external APIs, scraping, or secondary player ratings are used.
- **Per-game starter vs. reserve rule:** Players in a game's Opening Lineup (`period == 1`, `remaining_time == "0:12:00"`) are starters for that game; all other participants are identified as reserves/substitutes.
- **Score reconciliation:** `2,643 / 2,643` games (`100.0%`) reconcile with `0` point discrepancy between reconstructed possessions and final game scores (`527,387` total possessions; `525,644` valid non-technical possessions modeled).

## Analytical Framework & Validation

- **Chronological whole-game splits (ADR-0003):**
  - **Train:** `2,110` games (`2024-10-22` to `2026-02-08`, `210`-day recency half-life)
  - **Validation:** `272` games (`2026-02-09` to `2026-03-21`)
  - **Held-out Test:** `261` games (`2026-03-22` to `2026-06-13`, including Play-In & Playoffs/Finals)
  - Final dashboard coefficients are fit through `2026-03-21` (`2,382` games) with `30` whole-game block-bootstrap resamples so Playoff/Finals Decision Moments remain out-of-sample.
- **3-Layer Ridge Regression Ablation:**
  1. **Layer 1 (Individual + Context):** `Val RMSE 1.185022` | `Test MAE 1.122884`
  2. **Layer 2 (+ Teammate Pairs):** `Val RMSE 1.185020` | `Test MAE 1.122803` — **Retained**
  3. **Layer 3a (+ Exact `player × player`):** `Val RMSE 1.185023` — **Rejected** (degraded validation error)
  4. **Layer 3b (+ `player × opponent defensive style`):** `Val RMSE 1.185000` | `Test MAE 1.122746` — **Selected**
- **Win-Probability Leverage:** Calibrated logistic model on chronological splits (`Test AUC 0.882`, `Test Brier 0.143`) surfaced strictly as a contextual stakes indicator, separate from Substitution Advantage.

## Repository Layout

```text
├── pipeline/          # Offline Python ingestion, possessions, heatmaps, moments, Ridge ablation & JSON export
├── tests/             # Python unit & pipeline verification tests (unittest)
├── web/               # Next.js 15 + TypeScript + Tailwind dark-arena dashboard (Vercel-ready)
│   └── public/data/   # Compact precomputed JSON artifacts (model, rosters, heatmaps, moments, validation)
├── docs/              # Architecture Decision Records (ADRs), FRAMEWORK.md, DATA_CONTRACT.md
├── GLOSSARY.md        # Canonical domain vocabulary
└── requirements.txt   # Pinned Python dependencies
```

## Reproducing the Pipeline & Running Locally

### 1. Python Data & Modeling Pipeline

Place `2024-2025_combined_stats.csv` and `2025-2026_combined_stats.csv` in `../CSVs/` relative to the repository root, then:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Run unit & cache verification tests
python -m unittest discover -s tests -v

# Re-run full ingestion, possession reconstruction, ablation, and JSON export
python -m pipeline.run_all
```

### 2. Interactive Web Dashboard (`web/`)

```bash
cd web
npm install
npm test        # Client-side scoring engine & profile tests
npm run lint
npm run build
npm run dev     # http://localhost:3000
```

For Vercel deployment, set the **Root Directory** to `web`.
