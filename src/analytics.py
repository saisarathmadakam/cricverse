# src/analytics.py — CricVerse Analytics (Real Dataset)

import pandas as pd
from sqlalchemy import create_engine, text

DB_URL = "postgresql://postgres:saisarath@localhost:5432/cricverse"
engine = create_engine(DB_URL)

print("🏏 CricVerse Analytics Engine")
print("=" * 50)

with engine.connect() as conn:

    print("\n📊 DASHBOARD KPIs")
    print("-" * 30)

    total_matches = conn.execute(text("SELECT COUNT(*) FROM matches")).scalar()
    print(f"  Total Matches  : {total_matches}")

    total_runs = conn.execute(text("SELECT SUM(batsman_runs) FROM deliveries")).scalar()
    print(f"  Total Runs     : {int(total_runs):,}")

    total_wickets = conn.execute(text("SELECT COUNT(*) FROM deliveries WHERE player_dismissed IS NOT NULL AND player_dismissed != ''")).scalar()
    print(f"  Total Wickets  : {total_wickets:,}")

    total_players = conn.execute(text("SELECT COUNT(DISTINCT batsman) FROM deliveries")).scalar()
    print(f"  Unique Batsmen : {total_players}")

print("\n🏏 TOP 10 IPL BATSMEN")
print("-" * 30)
query = """
    SELECT batsman as player,
           COUNT(*) as balls_faced,
           SUM(batsman_runs) as total_runs,
           ROUND(SUM(batsman_runs)*100.0/COUNT(*), 2) as strike_rate,
           SUM(CASE WHEN batsman_runs=4 THEN 1 ELSE 0 END) as fours,
           SUM(CASE WHEN batsman_runs=6 THEN 1 ELSE 0 END) as sixes
    FROM deliveries
    GROUP BY batsman
    HAVING COUNT(*) > 200
    ORDER BY total_runs DESC
    LIMIT 10
"""
df = pd.read_sql(query, engine)
print(df.to_string(index=False))

print("\n🎯 TOP 10 BOWLERS")
print("-" * 30)
query = """
    SELECT bowler as player,
           COUNT(*) as balls_bowled,
           SUM(CASE WHEN player_dismissed IS NOT NULL 
               AND player_dismissed != '' THEN 1 ELSE 0 END) as wickets,
           ROUND(SUM(total_runs)*6.0/COUNT(*), 2) as economy
    FROM deliveries
    GROUP BY bowler
    HAVING SUM(CASE WHEN player_dismissed IS NOT NULL 
               AND player_dismissed != '' THEN 1 ELSE 0 END) > 20
    ORDER BY wickets DESC
    LIMIT 10
"""
df = pd.read_sql(query, engine)
print(df.to_string(index=False))

print("\n🏆 TEAM WINS")
print("-" * 30)
query = """
    SELECT winner as team, COUNT(*) as wins
    FROM matches
    WHERE winner IS NOT NULL AND winner != ''
    GROUP BY winner
    ORDER BY wins DESC
    LIMIT 10
"""
df = pd.read_sql(query, engine)
print(df.to_string(index=False))

print("\n🪙 TOSS IMPACT")
print("-" * 30)
query = """
    SELECT toss_decision,
           COUNT(*) as matches,
           ROUND(SUM(CASE WHEN toss_winner=winner 
                 THEN 1 ELSE 0 END)*100.0/COUNT(*),1) as win_pct
    FROM matches
    WHERE winner IS NOT NULL
    GROUP BY toss_decision
"""
df = pd.read_sql(query, engine)
print(df.to_string(index=False))

print("\n✅ Analytics Complete!")