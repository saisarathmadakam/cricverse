# src/load_data.py — BULLETPROOF FINAL VERSION

import pandas as pd
from sqlalchemy import create_engine
import os

DB_URL = "postgresql://postgres:saisarath@localhost:5432/cricverse"
engine = create_engine(DB_URL)
DATA_PATH = "data/raw/"

print("🏏 Loading CricVerse Real IPL Data (Final)")
print("=" * 50)

# ── TEAMS ──
teams = pd.read_csv(os.path.join(DATA_PATH, "teams_data.csv"))
teams.to_sql("teams", engine, if_exists="replace", index=False)
team_map = dict(zip(teams['team_id'], teams['team_name']))
print(f"✅ teams: {len(teams)} rows")

# ── MATCHES ──
matches = pd.read_csv(os.path.join(DATA_PATH, "matches.csv"))
matches['winner'] = matches['match_winner'].map(team_map)
matches['team1'] = matches['team1'].map(team_map)
matches['team2'] = matches['team2'].map(team_map)
matches['toss_winner'] = matches['toss_winner'].map(team_map)
matches['match_date'] = pd.to_datetime(matches['match_date'])
matches.to_sql("matches", engine, if_exists="replace", index=False)
print(f"✅ matches: {len(matches)} rows")

# ── DELIVERIES — rename raw columns to standard names FIRST ──
deliveries = pd.read_csv(os.path.join(DATA_PATH, "deliveries.csv"))
deliveries = deliveries.rename(columns={
    'batter': 'batsman',
    'batter_runs': 'batsman_runs',
    'team_batting': 'batting_team',
    'team_bowling': 'bowling_team',
    'over_number': 'over',
    'ball_number': 'ball',
    'player_out': 'player_dismissed',
    'wicket_kind': 'dismissal_kind',
    'innings': 'inning'
})

# Now map team IDs to real names
deliveries['batting_team'] = deliveries['batting_team'].map(team_map)
deliveries['bowling_team'] = deliveries['bowling_team'].map(team_map)

# Convert is_wicket boolean to a clean wicket flag column (1/0) for easy SQL
deliveries['wicket_flag'] = deliveries['is_wicket'].astype(int)

deliveries.to_sql("deliveries", engine, if_exists="replace", index=False)
print(f"✅ deliveries: {len(deliveries)} rows")

# ── PLAYERS ──
players = pd.read_csv(os.path.join(DATA_PATH, "players.csv"))
players.to_sql("players", engine, if_exists="replace", index=False)
print(f"✅ players: {len(players)} rows")

print("=" * 50)

print("\n🏆 TOP 5 RUN SCORERS:")
print(pd.read_sql("""
    SELECT batsman, SUM(batsman_runs) runs
    FROM deliveries GROUP BY batsman
    ORDER BY runs DESC LIMIT 5
""", engine).to_string(index=False))

print("\n🏆 IPL CHAMPIONS BY SEASON (real match_date based):")
df_champ = pd.read_sql("""
    SELECT DISTINCT ON (season) season, winner, match_date
    FROM matches WHERE winner IS NOT NULL
    ORDER BY season, match_date DESC
""", engine)
print(df_champ.to_string(index=False))

print("\n✅ ALL DATA LOADED CORRECTLY!")