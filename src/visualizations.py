# src/visualizations.py — CricVerse Charts

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from sqlalchemy import create_engine

# ⚠️ Replace YOUR_PASSWORD
DB_URL = "postgresql://postgres:saisarath@localhost:5432/cricverse"
engine = create_engine(DB_URL)

print("🏏 Building CricVerse Charts...")

# ─────────────────────────────────
# CHART 1 — Top 10 Batsmen Bar Chart
# ─────────────────────────────────
query = """
    SELECT striker as player,
           SUM(batsman_runs) as total_runs,
           SUM(CASE WHEN batsman_runs = 4 THEN 1 ELSE 0 END) as fours,
           SUM(CASE WHEN batsman_runs = 6 THEN 1 ELSE 0 END) as sixes
    FROM deliveries
    GROUP BY striker
    HAVING COUNT(*) > 100
    ORDER BY total_runs DESC
    LIMIT 10
"""
df = pd.read_sql(query, engine)

fig1 = px.bar(df, x='player', y='total_runs',
              title='🏏 Top 10 IPL Run Scorers',
              color='total_runs',
              color_continuous_scale='Greens',
              text='total_runs')
fig1.update_traces(textposition='outside')
fig1.update_layout(xaxis_tickangle=-30)
fig1.write_html("dashboard/chart1_top_batsmen.html")
print("✅ Chart 1 saved: dashboard/chart1_top_batsmen.html")

# ─────────────────────────────────
# CHART 2 — Top 10 Bowlers
# ─────────────────────────────────
query = """
    SELECT bowler as player,
           SUM(CASE WHEN is_wicket = TRUE THEN 1 ELSE 0 END) as wickets,
           ROUND(SUM(total_runs) * 6.0 / COUNT(*), 2) as economy
    FROM deliveries
    GROUP BY bowler
    HAVING SUM(CASE WHEN is_wicket = TRUE THEN 1 ELSE 0 END) > 10
    ORDER BY wickets DESC
    LIMIT 10
"""
df2 = pd.read_sql(query, engine)

fig2 = px.bar(df2, x='player', y='wickets',
              title='🎯 Top 10 IPL Wicket Takers',
              color='economy',
              color_continuous_scale='Reds',
              text='wickets')
fig2.update_traces(textposition='outside')
fig2.update_layout(xaxis_tickangle=-30)
fig2.write_html("dashboard/chart2_top_bowlers.html")
print("✅ Chart 2 saved: dashboard/chart2_top_bowlers.html")

# ─────────────────────────────────
# CHART 3 — Team Wins Pie Chart
# ─────────────────────────────────
query = """
    SELECT winner as team, COUNT(*) as wins
    FROM matches
    WHERE winner IS NOT NULL AND winner != ''
    GROUP BY winner
    ORDER BY wins DESC
    LIMIT 8
"""
df3 = pd.read_sql(query, engine)

fig3 = px.pie(df3, values='wins', names='team',
              title='🏆 IPL Wins by Team',
              color_discrete_sequence=px.colors.qualitative.Set3)
fig3.write_html("dashboard/chart3_team_wins.html")
print("✅ Chart 3 saved: dashboard/chart3_team_wins.html")

# ─────────────────────────────────
# CHART 4 — Toss Impact
# ─────────────────────────────────
query = """
    SELECT toss_decision,
           COUNT(*) as total_matches,
           SUM(CASE WHEN toss_winner = winner THEN 1 ELSE 0 END) as toss_winner_won,
           ROUND(SUM(CASE WHEN toss_winner = winner THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) as win_pct
    FROM matches
    WHERE winner IS NOT NULL
    GROUP BY toss_decision
"""
df4 = pd.read_sql(query, engine)

fig4 = px.bar(df4, x='toss_decision', y='win_pct',
              title='🪙 Toss Impact — Win % After Winning Toss',
              color='toss_decision',
              text='win_pct',
              color_discrete_sequence=['#2ecc71', '#e74c3c'])
fig4.update_traces(textposition='outside')
fig4.write_html("dashboard/chart4_toss_impact.html")
print("✅ Chart 4 saved: dashboard/chart4_toss_impact.html")

# ─────────────────────────────────
# CHART 5 — Over by Over Run Rate
# ─────────────────────────────────
query = """
    SELECT over,
           ROUND(AVG(over_runs), 2) as avg_runs
    FROM (
        SELECT match_id, innings, over,
               SUM(total_runs) as over_runs
        FROM deliveries
        GROUP BY match_id, innings, over
    ) o
    GROUP BY over
    ORDER BY over
"""
df5 = pd.read_sql(query, engine)

fig5 = px.line(df5, x='over', y='avg_runs',
               title='📈 Average Runs Per Over (All IPL Matches)',
               markers=True,
               color_discrete_sequence=['#3498db'])
fig5.add_vrect(x0=0, x1=6, fillcolor='green', opacity=0.1,
               annotation_text='Powerplay')
fig5.add_vrect(x0=16, x1=20, fillcolor='red', opacity=0.1,
               annotation_text='Death Overs')
fig5.write_html("dashboard/chart5_over_runrate.html")
print("✅ Chart 5 saved: dashboard/chart5_over_runrate.html")

# ─────────────────────────────────
# CHART 6 — Fours vs Sixes by Team
# ─────────────────────────────────
query = """
    SELECT batting_team as team,
           SUM(CASE WHEN batsman_runs = 4 THEN 1 ELSE 0 END) as fours,
           SUM(CASE WHEN batsman_runs = 6 THEN 1 ELSE 0 END) as sixes
    FROM deliveries
    GROUP BY batting_team
    ORDER BY sixes DESC
    LIMIT 10
"""
df6 = pd.read_sql(query, engine)

fig6 = go.Figure(data=[
    go.Bar(name='Fours', x=df6['team'], y=df6['fours'],
           marker_color='#3498db'),
    go.Bar(name='Sixes', x=df6['team'], y=df6['sixes'],
           marker_color='#e74c3c')
])
fig6.update_layout(title='💥 Fours vs Sixes by Team',
                   barmode='group')
fig6.write_html("dashboard/chart6_fours_sixes.html")
print("✅ Chart 6 saved: dashboard/chart6_fours_sixes.html")

print("\n" + "=" * 50)
print("✅ All 6 charts saved to dashboard/ folder!")
print("📂 Open any .html file in browser to see chart!")
print("=" * 50)