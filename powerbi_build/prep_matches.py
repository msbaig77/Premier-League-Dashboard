"""
Cleans raw football-data.co.uk season CSVs into a single Matches fact table
for the Premier League Power BI dashboard.

Input:  ../data_raw/E0_2223.csv, E0_2324.csv, E0_2425.csv
Output: Matches.csv  (Season, MatchDate, Matchweek, HomeTeam, AwayTeam, HomeGoals, AwayGoals)
"""

import pandas as pd
from pathlib import Path

RAW_DIR = Path(__file__).resolve().parent.parent / "data_raw"
OUT_DIR = Path(__file__).resolve().parent

SEASONS = {
    "2022-23": "E0_2223.csv",
    "2023-24": "E0_2324.csv",
    "2024-25": "E0_2425.csv",
}

# Team name normalisation: football-data.co.uk naming -> canonical short names
# used consistently across all three seasons for joins/colour-mapping.
TEAM_NAME_MAP = {
    "Man United": "Manchester United",
    "Man Utd": "Manchester United",
    "Man City": "Manchester City",
    "Nott'm Forest": "Nottingham Forest",
    "Newcastle": "Newcastle United",
    "Leicester": "Leicester City",
    "Leeds": "Leeds United",
    "Tottenham": "Tottenham Hotspur",
    "Wolves": "Wolverhampton Wanderers",
    "West Ham": "West Ham United",
    "Brighton": "Brighton & Hove Albion",
    "Sheffield United": "Sheffield United",
    "Ipswich": "Ipswich Town",
    "Luton": "Luton Town",
}


def normalise_team(name: str) -> str:
    return TEAM_NAME_MAP.get(name, name)


def load_season(season: str, filename: str) -> pd.DataFrame:
    df = pd.read_csv(RAW_DIR / filename, usecols=["Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG"])
    df = df.dropna(subset=["Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG"])
    df["MatchDate"] = pd.to_datetime(df["Date"], format="%d/%m/%Y")
    df["Season"] = season
    df["HomeTeam"] = df["HomeTeam"].map(normalise_team)
    df["AwayTeam"] = df["AwayTeam"].map(normalise_team)
    df["HomeGoals"] = df["FTHG"].astype(int)
    df["AwayGoals"] = df["FTAG"].astype(int)
    df = df.sort_values("MatchDate").reset_index(drop=True)

    # Matchweek: assign by chronological match order per season.
    # PL plays 10 fixtures per matchweek (20 teams / 2); round-robin order
    # from football-data.co.uk is already chronological, so integer-divide.
    df["Matchweek"] = (df.index // 10) + 1

    return df[["Season", "MatchDate", "Matchweek", "HomeTeam", "AwayTeam", "HomeGoals", "AwayGoals"]]


def main():
    frames = [load_season(season, fname) for season, fname in SEASONS.items()]
    matches = pd.concat(frames, ignore_index=True)

    out_path = OUT_DIR / "Matches.csv"
    matches.to_csv(out_path, index=False)

    print(f"Wrote {len(matches)} matches to {out_path}")
    for season in SEASONS:
        n = len(matches[matches["Season"] == season])
        teams = matches[matches["Season"] == season]["HomeTeam"].nunique()
        print(f"  {season}: {n} matches, {teams} home teams, matchweeks {matches[matches['Season']==season]['Matchweek'].min()}-{matches[matches['Season']==season]['Matchweek'].max()}")


if __name__ == "__main__":
    main()
