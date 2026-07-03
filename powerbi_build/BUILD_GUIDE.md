# Premier League Dashboard — Build Guide

Everything needed to build the .pbix in Power BI Desktop. Budget ~45-60 min
(slightly more than the base spec since this covers 3 seasons + club colours
+ all 3 pages).

## Files in this folder
- `Matches.csv` — cleaned match-level fact table, 1,140 rows (3 seasons x 380 matches), real results from football-data.co.uk
- `TeamColours.csv` — Team -> Hex mapping for the 24 teams that appeared across the 3 seasons
- `PowerQuery_M.txt` — M code for the Seasons and TeamMatches queries
- `DAX_Measures.txt` — all measures, grouped by page
- `theme.json` — Power BI theme (import via View > Themes > Browse for themes)

## Data provenance (for your CV bullet / dissertation credibility)
Source: football-data.co.uk, free public match-result archive, seasons
2022-23, 2023-24, 2024-25 (E0 = Premier League). Cleaned via a Python/pandas
script (`prep_matches.py`) that strips ~90 betting-odds columns down to the
7 fields needed, normalises team naming across seasons, and derives
Matchweek from chronological match order. Your original uploaded Excel file
turned out to contain synthetic/generated season-aggregate figures (no
match dates, and goal totals didn't reconcile against real results even
though points did) — not suitable as a source, so it was not used in the
final model. Worth knowing in case you're asked about it in an interview.

## Build steps

1. **Power BI Desktop > Get Data > Text/CSV** — load `Matches.csv`. Keep
   default query name "Matches".
2. **Get Data > Text/CSV** — load `TeamColours.csv`. Keep default name
   "TeamColours".
3. In Power Query Editor, **Home > New Source > Blank Query**, open
   **Advanced Editor**, paste the `Seasons` M code from `PowerQuery_M.txt`.
4. Another **Blank Query**, paste the `TeamMatches` M code. This is your
   core fact table (one row per team per match, with Result/Points derived).
5. **Close & Apply**.
6. **Model view**: create relationships
   - `TeamMatches[Season]` -> `Seasons[Season]` (many-to-one)
   - `TeamMatches[Team]` -> `TeamColours[Team]` (many-to-one)
7. **Modeling > New Table**, name it `_Measures`, formula `_Measures = ROW("x", 0)`.
   Paste all measures from `DAX_Measures.txt` into this table (New Measure,
   one at a time, or paste the DAX into the formula bar for each).
8. Add the small **"Top N" table** (Enter Data): column `Top N Value` with
   rows 4, 6, 8, 10, 20 — needed for the `Top N Flag` measure on Page 3.
9. **View > Themes > Browse for themes**, import `theme.json`.

## Page-by-page layout

### Page 1 — League Table (Overview)
- Table/matrix visual, one row per team: columns `League Position`, `Team`,
  `Matches Played`, `Wins`, `Draws`, `Losses`, `Goals For`, `Goals Against`,
  `Goal Difference`, `Total Points`. Sort by `League Position` ascending.
- Conditional formatting on `League Position`: background colour scale
  or, for the club-colour polish, add `TeamColours[PrimaryColour]` as a
  "Field value" colour on the Team column background.
- KPI cards: `Current Matchweek`, `Top Scorer Team`, `Best Defence Team`.
- Slicer: `Season` (single-select, default to 2024-25).

### Page 2 — Team Deep Dive
- Slicer: `Team` (single-select) + `Season` (single-select).
- Line chart: X = `Matchweek`, Y = `Cumulative Points` and
  `Cumulative Points (Prior Season)` as two series — this is the
  "this season vs last season" comparison. Note: 2022-23 has no prior
  season in this model, so the second line will be blank when 2022-23
  is selected — expected.
- Bar chart: X = `Matchweek`, Y = `Goals For` / `Goals Against`.
- Card/text visual: `Form (Last 5)`.
- Clustered bar: Home vs Away Wins/Draws/Losses (use `IsHome` as legend,
  `Result` on axis, count of rows as value).
- Radar "Team Profile" (6 axes: Attack, Defence, Home Form, Away Form,
  Clean Sheets, Win Rate — each min-max scaled 0-100 within the season,
  Defence and other lower-is-better metrics inverted). Power BI has no
  stock radar visual: get the free "Radar Chart" from AppSource
  (Insert > More visuals > From AppSource, publisher: Microsoft). Feed it
  measures like
  `Attack Score = DIVIDE([Goals For] - MINX(ALLSELECTED(TeamMatches[Team]), [Goals For]), MAXX(ALLSELECTED(TeamMatches[Team]), [Goals For]) - MINX(ALLSELECTED(TeamMatches[Team]), [Goals For])) * 100`
  (same pattern per metric; for Defence swap MIN/MAX to invert). The HTML
  version (dashboard.html, Team Deep Dive page) shows the target look:
  team in club colour vs dashed league-average overlay.

### Page 3 — League-Wide Trends
- Scatter: X = `Goals For`, Y = `Goals Against`, size = `Total Points`,
  legend = `Team` (colour by `TeamColours[PrimaryColour]` for club-colour
  polish). Filter to one `Season` via the Page 1 slicer (sync slicers
  via Format > Edit interactions, or add a local Season slicer).
- Multi-line: X = `Matchweek`, Y = `Cumulative Points`, legend = `Team`,
  filtered by `Top N Flag = 1` (visual-level filter) with the `Top N`
  slicer set to 6 by default.

## Formatting
- Keep default Segoe UI font.
- Club colours applied via `TeamColours` table merged/related to
  `TeamMatches[Team]` — used as "Field value" colouring on Team/legend
  fields per visual, not hardcoded per-visual.

## What's left to do manually
Power BI Desktop's `.pbix` is a binary format — this can't be generated
for you. Everything above is copy-paste-ready M/DAX; the visual placement
and formatting is manual point-and-click in Desktop.
