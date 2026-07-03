"""Cross-checks computed 2024-25 standings from Matches.csv against the
user's uploaded PL_2024_25_Dashboard_Data.xlsx 'Standings' sheet."""

import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

matches = pd.read_csv(BASE / "powerbi_build" / "Matches.csv")
m = matches[matches["Season"] == "2024-25"].copy()

home = m.rename(columns={"HomeTeam": "Team", "AwayTeam": "Opponent", "HomeGoals": "GF", "AwayGoals": "GA"})
away = m.rename(columns={"AwayTeam": "Team", "HomeTeam": "Opponent", "AwayGoals": "GF", "HomeGoals": "GA"})
team_matches = pd.concat([home, away], ignore_index=True)

def result(row):
    if row["GF"] > row["GA"]:
        return "W"
    if row["GF"] < row["GA"]:
        return "L"
    return "D"

team_matches["Result"] = team_matches.apply(result, axis=1)
team_matches["Points"] = team_matches["Result"].map({"W": 3, "D": 1, "L": 0})

standings = team_matches.groupby("Team").agg(
    W=("Result", lambda s: (s == "W").sum()),
    D=("Result", lambda s: (s == "D").sum()),
    L=("Result", lambda s: (s == "L").sum()),
    GF=("GF", "sum"),
    GA=("GA", "sum"),
    Pts=("Points", "sum"),
).reset_index()
standings["GD"] = standings["GF"] - standings["GA"]
standings = standings.sort_values(["Pts", "GD"], ascending=False).reset_index(drop=True)
standings["Pos"] = standings.index + 1

excel = pd.read_excel(BASE / "PL_2024_25_Dashboard_Data.xlsx", sheet_name="Standings", header=3)
excel = excel[["Pos", "Team", "W", "D", "L", "GF", "GA", "GD", "Pts"]]

merged = standings.merge(excel, on="Team", suffixes=("_computed", "_excel"))

mismatches = merged[
    (merged["Pts_computed"] != merged["Pts_excel"]) |
    (merged["GF_computed"] != merged["GF_excel"]) |
    (merged["GA_computed"] != merged["GA_excel"])
]

print(f"Teams matched by name: {len(merged)} / 20")
missing_in_computed = set(excel["Team"]) - set(standings["Team"])
missing_in_excel = set(standings["Team"]) - set(excel["Team"])
print(f"In Excel but not matched: {missing_in_computed}")
print(f"Computed but not matched: {missing_in_excel}")
print()
if mismatches.empty:
    print("VALIDATION PASSED: All matched teams' Pts/GF/GA agree exactly.")
else:
    print("MISMATCHES FOUND:")
    print(mismatches[["Team", "Pts_computed", "Pts_excel", "GF_computed", "GF_excel", "GA_computed", "GA_excel"]].to_string(index=False))
