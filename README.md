# WC 2026 Prediction Model

A statistical model for predicting the 2026 FIFA World Cup, built in a single Jupyter notebook (`wc2026_prediction.ipynb`). The pipeline goes from raw data scraping all the way to tournament simulation and match-by-match validation against live results.

## How it works

### Data sources (Sections 1–2)

- **Group draw** — scraped from Wikipedia (48 teams, 12 groups)
- **Squad lists** — player club affiliations for all 48 national teams
- **Domestic league results** — match results from 18 leagues (Premier League, La Liga, Serie A, Bundesliga, Ligue 1, and more) used to fit Poisson attack/defense coefficients per club
- **Club ELO ratings** — from clubelo.com, used to calibrate cross-league comparisons
- **National team ELO** — from eloratings.net, used as a team-level strength signal
- **Historical World Cup results** (2010–2022) — used to calibrate the final model

### Model (Sections 3–5)

Three parallel approaches estimate each national team's expected goals in a match:

| Approach | Method |
|---|---|
| **A1 — League average** | Maps each team to its dominant domestic league and uses that league's average attack/defense |
| **A2 — Squad weighted** | Aggregates individual player club coefficients weighted by squad composition |
| **A3 — ELO only** | Uses national team ELO rating as the sole strength signal |

All three approaches share a **cross-league calibration** fitted on historical World Cup results via Poisson GLM, which normalises for league quality differences using the ELO gap between teams.

After the model is fitted, national team ELOs are updated in real time as group-stage matches are played (Section 5.5, K=30).

### Tournament simulation (Section 6)

Monte Carlo simulation (10,000 runs) of the full tournament:
- Group stage: each team plays 3 matches, points determine qualification plus best 8 third-place teams
- Knockout rounds follow the official FIFA 2026 bracket structure (R32 → R16 → QF → SF → Final)
- Knockout draws resolved with 50/50 penalties
- Win probabilities reported as averages across the three approaches

### Outputs

- **Section 7** — Win probability table for all 48 teams across the three approaches, with bar charts and Spearman rank correlation between approaches
- **Section 8** (`predict_match`)— Per-match prediction: expected goals, win/draw/loss probabilities, scoreline heatmaps and top-5 most likely scores for each approach and their average
- **Section 9** — Most likely bracket: for every slot in every knockout round, the most probable matchup and each team's chance of advancing
- **Section 10** — Team journey: probability of a single team reaching and exiting each stage
- **Section 11** — Live validation: compares model predictions against actual group-stage results, reporting accuracy, Brier score and log-loss per match with a chart

## Repository structure

```
wc2026_prediction.ipynb   ← main notebook (run top to bottom)
requirements.txt
data/
  groups.csv              ← 48 teams + group assignments + dominant league
  squads.csv              ← player→club mappings
  club_elo.csv            ← club ELO ratings
  league_results.csv      ← domestic match results
  coefficients.csv        ← fitted Poisson attack/defense per club
  team_coefficients.csv   ← national team coefficients (all approaches)
  historical_wc.csv       ← WC 2010–2022 results for calibration
  wc2026_results.png      ← win probability chart
  wc2026_validation.png   ← live validation chart
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
jupyter lab wc2026_prediction.ipynb
```

Run the cells top to bottom. Scraping cells (Sections 1–2) hit Wikipedia and clubelo.com and can take a few minutes; the pre-scraped CSVs in `data/` let you skip straight to Section 2 if you prefer.

## Live results

Group-stage results are added to `WC2026_RESULTS` in Section 5.5. Rerunning that cell updates all national team ELOs before any simulation or match prediction.
