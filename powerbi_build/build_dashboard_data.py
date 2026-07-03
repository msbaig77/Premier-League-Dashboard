"""
Computes all dashboard aggregates from Matches.csv and writes dashboard_data.json
for the HTML/Chart.js version. Mirrors the Power BI DAX logic exactly:
standings, cumulative points by matchweek, form (last 5), home/away splits,
goals per matchweek.
"""

import json
import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent

matches = pd.read_csv(BASE / "Matches.csv")
colours = pd.read_csv(BASE / "TeamColours.csv").set_index("Team")

home = matches.rename(columns={"HomeTeam": "Team", "AwayTeam": "Opponent",
                               "HomeGoals": "GoalsFor", "AwayGoals": "GoalsAgainst"})
home["IsHome"] = True
away = matches.rename(columns={"AwayTeam": "Team", "HomeTeam": "Opponent",
                               "AwayGoals": "GoalsFor", "HomeGoals": "GoalsAgainst"})
away["IsHome"] = False
tm = pd.concat([home, away], ignore_index=True)
tm["Result"] = tm.apply(lambda r: "W" if r.GoalsFor > r.GoalsAgainst
                        else ("L" if r.GoalsFor < r.GoalsAgainst else "D"), axis=1)
tm["Points"] = tm["Result"].map({"W": 3, "D": 1, "L": 0})
tm["MatchDate"] = pd.to_datetime(tm["MatchDate"])

out = {"seasons": sorted(matches["Season"].unique()), "colours": {}, "data": {}}

for team, row in colours.iterrows():
    out["colours"][team] = {"primary": row["PrimaryColour"], "secondary": row["SecondaryColour"]}

for season in out["seasons"]:
    s = tm[tm["Season"] == season]

    # --- Standings ---
    agg = s.groupby("Team").agg(
        MP=("Result", "size"),
        W=("Result", lambda x: int((x == "W").sum())),
        D=("Result", lambda x: int((x == "D").sum())),
        L=("Result", lambda x: int((x == "L").sum())),
        GF=("GoalsFor", "sum"), GA=("GoalsAgainst", "sum"),
        Pts=("Points", "sum"),
    ).reset_index()
    agg["GD"] = agg["GF"] - agg["GA"]
    agg = agg.sort_values(["Pts", "GD", "GF"], ascending=False).reset_index(drop=True)
    agg["Pos"] = agg.index + 1

    # Zone assignment: 1-4 UCL, 5 UEL, 6 UECL, 18-20 REL, rest mid
    def zone(pos):
        if pos <= 4: return "UCL"
        if pos == 5: return "UEL"
        if pos == 6: return "UECL"
        if pos >= 18: return "REL"
        return "MID"

    agg["WinPct"] = (agg["W"] / agg["MP"] * 100).round(1)
    agg["Zone"] = agg["Pos"].apply(zone)
    standings = agg[["Pos", "Team", "MP", "W", "D", "L", "GF", "GA", "GD", "Pts", "WinPct", "Zone"]].to_dict("records")

    # --- Cumulative points per team per matchweek ---
    cum = {}
    for team in agg["Team"]:
        t = s[s["Team"] == team].sort_values(["Matchweek", "MatchDate"])
        # a team can appear twice in a derived matchweek if fixtures were
        # rescheduled; take cumulative sum by match order then index by 1..38
        pts = t["Points"].cumsum().tolist()
        cum[team] = pts

    # --- Form: last 5 (table display) + all-time (deep dive), most recent first ---
    form = {}
    formAll = {}
    for team in agg["Team"]:
        t = s[s["Team"] == team].sort_values("MatchDate", ascending=False)
        form[team] = "".join(t["Result"].head(5).tolist())
        formAll[team] = "".join(t["Result"].tolist())

    # --- Home/Away W-D-L split ---
    ha = {}
    for team in agg["Team"]:
        t = s[s["Team"] == team]
        ha[team] = {
            "home": [int((t[t.IsHome].Result == r).sum()) for r in ("W", "D", "L")],
            "away": [int((t[~t.IsHome].Result == r).sum()) for r in ("W", "D", "L")],
        }

    # --- Goals per matchweek per team ---
    gpm = {}
    for team in agg["Team"]:
        t = s[s["Team"] == team].sort_values(["Matchweek", "MatchDate"])
        gpm[team] = {"gf": t["GoalsFor"].tolist(), "ga": t["GoalsAgainst"].tolist()}

    # --- Scatter data (GF vs GA, size Pts) ---
    scatter = agg[["Team", "GF", "GA", "Pts"]].to_dict("records")

    # --- Radar profile: 6 metrics per team, min-max normalized 0-100 within season ---
    radar_raw = {}
    for team in agg["Team"]:
        t = s[s["Team"] == team]
        r = agg[agg["Team"] == team].iloc[0]
        radar_raw[team] = {
            "Attack": int(r["GF"]),
            "Defence": int(r["GA"]),                      # inverted below (lower = better)
            "Home Form": int(t[t.IsHome]["Points"].sum()),
            "Away Form": int(t[~t.IsHome]["Points"].sum()),
            "Clean Sheets": int((t["GoalsAgainst"] == 0).sum()),
            "Win Rate": float(r["W"] / r["MP"]),
        }
    radar = {}
    metrics = ["Attack", "Defence", "Home Form", "Away Form", "Clean Sheets", "Win Rate"]
    inverted = {"Defence"}
    for metric in metrics:
        vals = [radar_raw[t][metric] for t in radar_raw]
        lo, hi = min(vals), max(vals)
        span = (hi - lo) or 1
        for team in radar_raw:
            v = radar_raw[team][metric]
            score = (hi - v) / span * 100 if metric in inverted else (v - lo) / span * 100
            radar.setdefault(team, {})[metric] = round(score, 1)
    radar_avg = {m: round(sum(radar[t][m] for t in radar) / len(radar), 1) for m in metrics}

    out["data"][season] = {
        "standings": standings,
        "cumulative": cum,
        "form": form,
        "formAll": formAll,
        "homeAway": ha,
        "goalsPerMW": gpm,
        "scatter": scatter,
        "radar": radar,
        "radarAvg": radar_avg,
        "radarRaw": radar_raw,
        "kpi": {
            "matchweek": int(s["Matchweek"].max()),
            "topScorer": agg.loc[agg["GF"].idxmax(), "Team"],
            "topScorerGF": int(agg["GF"].max()),
            "bestDefence": agg.loc[agg["GA"].idxmin(), "Team"],
            "bestDefenceGA": int(agg["GA"].min()),
            "totalGoals": int(s[s.IsHome]["GoalsFor"].sum() + s[s.IsHome]["GoalsAgainst"].sum()),
        },
    }

with open(BASE / "dashboard_data.json", "w") as f:
    json.dump(out, f)

print(f"Wrote dashboard_data.json — seasons: {out['seasons']}")
for season in out["seasons"]:
    k = out["data"][season]["kpi"]
    print(f"  {season}: champion={out['data'][season]['standings'][0]['Team']} "
          f"({out['data'][season]['standings'][0]['Pts']} pts), total goals={k['totalGoals']}")
