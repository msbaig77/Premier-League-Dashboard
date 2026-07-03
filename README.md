# Premier League Statistics Dashboard

An end-to-end data analytics project: sourcing, cleaning, modelling and visualising three seasons
of Premier League match data (2022-23 to 2024-25), delivered as both an **interactive HTML/Chart.js
dashboard** and a **Power BI report**.

![League Table](powerbi_build/screenshots/1_league_table.png)

## Highlights

- **1,140 real matches** across three seasons, sourced from [football-data.co.uk](https://www.football-data.co.uk/englandm.php) (public match-result archive)
- **Python/pandas ETL** — strips ~90 raw betting-odds columns down to a 7-field match fact table, normalises team naming across seasons, derives matchweeks
- **Computed, not static** — standings, form, cumulative points and every other figure are derived from match-level rows (validated against published final tables)
- **Two implementations of the same model**: a self-contained HTML/Chart.js dashboard and a Power BI report using equivalent DAX measures

## Dashboard pages

| Page | Contents |
|---|---|
| **League Table** | Season slicer, KPI cards (Champions, Top Scorer, Best Defence, Total Goals), full standings with European/relegation zone markers |
| **Team Deep Dive** | Cumulative points vs prior season, goals per matchweek, 6-axis team profile radar vs league average, home/away record, last-5 form |
| **League-Wide Trends** | Attack-vs-defence bubble scatter (bubble size = points), top-N points progression race |

![Team Deep Dive](powerbi_build/screenshots/2_team_deep_dive.png)
![League-Wide Trends](powerbi_build/screenshots/3_league_trends.png)

## Project structure

```
powerbi_build/
├── prep_matches.py            # ETL: raw season CSVs -> Matches.csv (pandas)
├── validate_2425.py           # cross-checks computed standings vs reference data
├── Matches.csv                # cleaned match fact table (1,140 rows)
├── TeamColours.csv            # club colour dimension (Team -> hex)
├── build_dashboard_data.py    # computes all dashboard aggregates -> dashboard_data.json
├── build_html.py              # injects data into template -> dashboard.html
├── dashboard_template.html    # HTML/Chart.js dashboard source
├── dashboard.html             # final self-contained interactive dashboard
├── pbix_mockup.html           # Power BI report design template (all 3 pages)
├── PowerQuery_M.txt           # Power Query M code (TeamMatches fact table)
├── DAX_Measures.txt           # all DAX measures incl. season-over-season logic
├── theme.json                 # Power BI theme
├── BUILD_GUIDE.md             # step-by-step Power BI Desktop build instructions
└── screenshots/               # rendered dashboard captures
data_raw/                      # raw source CSVs (football-data.co.uk)
```

## Running it

```bash
cd powerbi_build
python prep_matches.py           # rebuild Matches.csv from raw season files
python build_dashboard_data.py   # recompute aggregates
python build_html.py             # regenerate dashboard.html
```

Then open `dashboard.html` in a browser — it is fully self-contained (only Chart.js loads from CDN).

For the Power BI version, follow `powerbi_build/BUILD_GUIDE.md`: load `Matches.csv` and
`TeamColours.csv`, paste in the Power Query M and DAX from the text files, and arrange visuals
per `pbix_mockup.html`.

## Data model

```
Matches (1 row per fixture)
   └─ unpivoted to ->  TeamMatches (1 row per team per match)
                          ├── Season   -> Seasons (dimension, ordered)
                          └── Team     -> TeamColours (dimension)
```

Points, results, standings, form and league positions are all computed from `TeamMatches` —
nothing is hardcoded.

## Tech

Python (pandas) · Power BI (Power Query M, DAX) · JavaScript (Chart.js 4) · HTML/CSS
