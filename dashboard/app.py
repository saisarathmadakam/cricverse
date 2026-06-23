# dashboard/app.py — CricVerse FINAL Dashboard

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sqlalchemy import create_engine
import pickle
import warnings
warnings.filterwarnings('ignore')

st.set_page_config(page_title="CricVerse Analytics", page_icon="🏏", layout="wide")

st.markdown("""
<style>
.metric-label { color: #888 !important; }
div[data-testid="stMetricValue"] { color: #00d4aa !important; }
.section-title {
    font-size: 20px; font-weight: 600; color: #00d4aa;
    border-left: 4px solid #00d4aa; padding-left: 12px; margin: 18px 0 12px 0;
}
</style>
""", unsafe_allow_html=True)

GREEN, RED, BLUE = '#00d4aa', '#ff6b6b', '#4d96ff'
COLORS = ['#00d4aa','#ff6b6b','#ffd93d','#6bcb77','#4d96ff','#ff9f43','#a29bfe','#fd79a8']

@st.cache_resource
def get_engine():
    return create_engine("postgresql://postgres:saisarath@localhost:5432/cricverse")

@st.cache_resource
def load_model():
    try:
        m = pickle.load(open('src/model.pkl','rb'))
        le = pickle.load(open('src/label_encoder.pkl','rb'))
        wr = pickle.load(open('src/team_winrate.pkl','rb'))
        return m, le, wr
    except:
        return None, None, None

engine = get_engine()
model, le_team, team_winrate = load_model()

def q(sql):
    return pd.read_sql(sql, engine)

# ── SIDEBAR ──
with st.sidebar:
    st.markdown("<h1 style='color:#00d4aa'>🏏 CricVerse</h1>", unsafe_allow_html=True)
    st.caption("Cricket Intelligence Platform")
    st.markdown("---")
    page = st.selectbox("Navigate to", [
        "🏠 Home Dashboard", "🏏 Player Analytics", "⚔️ Player Comparison",
        "🎯 Bowler vs Batsman", "🏆 Team Analytics", "🪙 Match Analytics",
        "🏟️ Venue Analytics", "📅 Season Analysis", "🤖 Match Prediction",
        "⭐ Fantasy Optimizer",
    ])
    st.markdown("---")
    st.caption("Python · PostgreSQL · Streamlit · ML\nIPL Data 2008–2026")

# ══════════════════ HOME ══════════════════
if page == "🏠 Home Dashboard":
    st.markdown("<h1 style='text-align:center;color:#00d4aa'>🏏 CricVerse Analytics</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center;color:#888'>IPL Intelligence Platform · 2008–2026</p>", unsafe_allow_html=True)
    st.markdown("---")

    tm = q("SELECT COUNT(*) c FROM matches")['c'][0]
    tr = q("SELECT SUM(batsman_runs) c FROM deliveries")['c'][0]
    tw = q("SELECT COUNT(*) c FROM deliveries WHERE wicket_flag=1")['c'][0]
    tp = q("SELECT COUNT(DISTINCT batsman) c FROM deliveries")['c'][0]
    ts = q("SELECT COUNT(DISTINCT season) c FROM matches")['c'][0]
    t6 = q("SELECT COUNT(*) c FROM deliveries WHERE batsman_runs=6")['c'][0]

    c1,c2,c3,c4,c5,c6 = st.columns(6)
    c1.metric("🏏 Matches", f"{tm:,}")
    c2.metric("🏃 Runs", f"{int(tr):,}")
    c3.metric("🎯 Wickets", f"{tw:,}")
    c4.metric("👤 Players", f"{tp:,}")
    c5.metric("📅 Seasons", f"{ts:,}")
    c6.metric("💥 Sixes", f"{int(t6):,}")
    st.markdown("---")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="section-title">🏏 Top 10 Run Scorers</div>', unsafe_allow_html=True)
        df = q("""SELECT batsman, SUM(batsman_runs) runs
                  FROM deliveries GROUP BY batsman
                  HAVING COUNT(*)>200 ORDER BY runs DESC LIMIT 10""")
        fig = px.bar(df, x='runs', y='batsman', orientation='h',
                     color='runs', color_continuous_scale='Teal', text='runs')
        fig.update_traces(textposition='outside')
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                           font_color='white', height=400, showlegend=False,
                           coloraxis_showscale=False, yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<div class="section-title">🎯 Top 10 Wicket Takers</div>', unsafe_allow_html=True)
        df2 = q("""SELECT bowler, SUM(wicket_flag) wickets,
                   ROUND(SUM(total_runs)*6.0/COUNT(*),2) economy
                   FROM deliveries GROUP BY bowler
                   HAVING SUM(wicket_flag)>30 ORDER BY wickets DESC LIMIT 10""")
        fig2 = px.bar(df2, x='wickets', y='bowler', orientation='h',
                      color='economy', color_continuous_scale='RdYlGn_r', text='wickets')
        fig2.update_traces(textposition='outside')
        fig2.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                            font_color='white', height=400, showlegend=False,
                            yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown('<div class="section-title">📈 Run Rate Over-by-Over</div>', unsafe_allow_html=True)
    df5 = q("""SELECT "over", ROUND(AVG(over_runs),2) avg_runs FROM
               (SELECT match_id, inning, "over", SUM(total_runs) over_runs
                FROM deliveries GROUP BY match_id, inning, "over") o
               GROUP BY "over" ORDER BY "over" """)
    fig5 = go.Figure(go.Scatter(x=df5['over'], y=df5['avg_runs'], mode='lines+markers',
                                 line=dict(color=GREEN,width=3), fill='tozeroy',
                                 fillcolor='rgba(0,212,170,0.1)'))
    fig5.add_vrect(x0=0,x1=6, fillcolor='rgba(77,150,255,0.08)', annotation_text="Powerplay")
    fig5.add_vrect(x0=16,x1=20, fillcolor='rgba(255,107,107,0.08)', annotation_text="Death")
    fig5.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                        font_color='white', height=320, xaxis_title='Over', yaxis_title='Avg Runs')
    st.plotly_chart(fig5, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        st.markdown('<div class="section-title">🏆 Most IPL Wins</div>', unsafe_allow_html=True)
        df3 = q("""SELECT winner, COUNT(*) wins FROM matches
                   WHERE winner IS NOT NULL GROUP BY winner
                   ORDER BY wins DESC LIMIT 8""")
        fig3 = px.pie(df3, values='wins', names='winner', color_discrete_sequence=COLORS, hole=0.4)
        fig3.update_traces(textposition='inside', textinfo='percent+label')
        fig3.update_layout(paper_bgcolor='rgba(0,0,0,0)', font_color='white', height=350, showlegend=False)
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        st.markdown('<div class="section-title">💥 Sixes & Fours by Team</div>', unsafe_allow_html=True)
        df4 = q("""SELECT batting_team,
                   SUM(CASE WHEN batsman_runs=6 THEN 1 ELSE 0 END) sixes,
                   SUM(CASE WHEN batsman_runs=4 THEN 1 ELSE 0 END) fours
                   FROM deliveries GROUP BY batting_team ORDER BY sixes DESC LIMIT 8""")
        fig4 = go.Figure([go.Bar(name='Sixes', x=df4['batting_team'], y=df4['sixes'], marker_color=GREEN),
                           go.Bar(name='Fours', x=df4['batting_team'], y=df4['fours'], marker_color=BLUE)])
        fig4.update_layout(barmode='group', plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                            font_color='white', height=350, xaxis_tickangle=-30,
                            legend=dict(font=dict(color='white')))
        st.plotly_chart(fig4, use_container_width=True)

# ══════════════════ PLAYER ANALYTICS ══════════════════
elif page == "🏏 Player Analytics":
    st.markdown('<h2 style="color:#00d4aa">🏏 Player Analytics</h2>', unsafe_allow_html=True)
    players = q("SELECT DISTINCT batsman FROM deliveries ORDER BY batsman")['batsman'].tolist()
    player = st.selectbox("🔍 Search Player", players)

    if player:
        s = q(f"""SELECT COUNT(*) balls, SUM(batsman_runs) runs,
                  ROUND(SUM(batsman_runs)*100.0/COUNT(*),2) sr,
                  SUM(CASE WHEN batsman_runs=4 THEN 1 ELSE 0 END) fours,
                  SUM(CASE WHEN batsman_runs=6 THEN 1 ELSE 0 END) sixes,
                  COUNT(DISTINCT match_id) matches
                  FROM deliveries WHERE batsman='{player}'""").iloc[0]

        c1,c2,c3,c4,c5,c6 = st.columns(6)
        c1.metric("Runs", f"{int(s['runs'] or 0):,}")
        c2.metric("Balls", f"{int(s['balls'] or 0):,}")
        c3.metric("Strike Rate", f"{float(s['sr'] or 0):.1f}")
        c4.metric("4s", int(s['fours'] or 0))
        c5.metric("6s", int(s['sixes'] or 0))
        c6.metric("Matches", int(s['matches'] or 0))
        st.markdown("---")

        col1, col2 = st.columns(2)
        with col1:
            st.markdown('<div class="section-title">Run Distribution</div>', unsafe_allow_html=True)
            dd = q(f"""SELECT batsman_runs runs, COUNT(*) cnt FROM deliveries
                       WHERE batsman='{player}' GROUP BY batsman_runs ORDER BY batsman_runs""")
            fig = px.bar(dd, x='runs', y='cnt', color='runs', color_continuous_scale='Teal', text='cnt')
            fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                               font_color='white', height=320, showlegend=False, coloraxis_showscale=False)
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.markdown('<div class="section-title">Runs vs Each Team</div>', unsafe_allow_html=True)
            dv = q(f"""SELECT bowling_team, SUM(batsman_runs) runs,
                       ROUND(SUM(batsman_runs)*100.0/COUNT(*),2) sr
                       FROM deliveries WHERE batsman='{player}'
                       GROUP BY bowling_team ORDER BY runs DESC""")
            fig2 = px.bar(dv, x='runs', y='bowling_team', orientation='h',
                          color='sr', color_continuous_scale='RdYlGn', text='runs')
            fig2.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                               font_color='white', height=320, yaxis={'categoryorder':'total ascending'})
            st.plotly_chart(fig2, use_container_width=True)

        st.markdown('<div class="section-title">Season-wise Performance</div>', unsafe_allow_html=True)
        ds = q(f"""SELECT m.season, SUM(d.batsman_runs) runs,
                   ROUND(SUM(d.batsman_runs)*100.0/COUNT(*),2) sr
                   FROM deliveries d JOIN matches m ON d.match_id=m.match_id
                   WHERE d.batsman='{player}' GROUP BY m.season ORDER BY m.season""")
        figs = go.Figure()
        figs.add_trace(go.Bar(x=ds['season'], y=ds['runs'], name='Runs', marker_color=GREEN))
        figs.add_trace(go.Scatter(x=ds['season'], y=ds['sr'], name='Strike Rate', yaxis='y2',
                                   line=dict(color=RED,width=2), marker=dict(size=6)))
        figs.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                            font_color='white', height=320,
                            yaxis2=dict(overlaying='y', side='right', showgrid=False),
                            legend=dict(font=dict(color='white')))
        st.plotly_chart(figs, use_container_width=True)

# ══════════════════ PLAYER COMPARISON ══════════════════
elif page == "⚔️ Player Comparison":
    st.markdown('<h2 style="color:#00d4aa">⚔️ Player Comparison</h2>', unsafe_allow_html=True)
    players = q("SELECT DISTINCT batsman FROM deliveries ORDER BY batsman")['batsman'].tolist()
    col1, col2 = st.columns(2)
    with col1:
        p1 = st.selectbox("Player 1", players, index=players.index('V Kohli') if 'V Kohli' in players else 0)
    with col2:
        p2 = st.selectbox("Player 2", players, index=players.index('RG Sharma') if 'RG Sharma' in players else 1)

    def stats(p):
        return q(f"""SELECT SUM(batsman_runs) runs, COUNT(*) balls,
                     ROUND(SUM(batsman_runs)*100.0/COUNT(*),2) sr,
                     SUM(CASE WHEN batsman_runs=4 THEN 1 ELSE 0 END) fours,
                     SUM(CASE WHEN batsman_runs=6 THEN 1 ELSE 0 END) sixes,
                     COUNT(DISTINCT match_id) matches
                     FROM deliveries WHERE batsman='{p}'""").iloc[0]

    s1, s2 = stats(p1), stats(p2)
    comp = pd.DataFrame({
        'Metric': ['Runs','Balls','Strike Rate','Fours','Sixes','Matches'],
        p1: [int(s1['runs'] or 0), int(s1['balls'] or 0), float(s1['sr'] or 0),
             int(s1['fours'] or 0), int(s1['sixes'] or 0), int(s1['matches'] or 0)],
        p2: [int(s2['runs'] or 0), int(s2['balls'] or 0), float(s2['sr'] or 0),
             int(s2['fours'] or 0), int(s2['sixes'] or 0), int(s2['matches'] or 0)]
    })
    st.dataframe(comp, use_container_width=True, hide_index=True)

    col1, col2 = st.columns(2)
    with col1:
        cats = ['Runs/100','Strike Rate','Fours','Sixes','Matches']
        v1 = [int(s1['runs'] or 0)//100, float(s1['sr'] or 0), int(s1['fours'] or 0), int(s1['sixes'] or 0), int(s1['matches'] or 0)]
        v2 = [int(s2['runs'] or 0)//100, float(s2['sr'] or 0), int(s2['fours'] or 0), int(s2['sixes'] or 0), int(s2['matches'] or 0)]
        fig = go.Figure()
        fig.add_trace(go.Scatterpolar(r=v1, theta=cats, fill='toself', name=p1, line_color=GREEN))
        fig.add_trace(go.Scatterpolar(r=v2, theta=cats, fill='toself', name=p2, line_color=RED))
        fig.update_layout(polar=dict(bgcolor='rgba(0,0,0,0)', radialaxis=dict(visible=True,color='#555')),
                           paper_bgcolor='rgba(0,0,0,0)', font_color='white', height=380,
                           legend=dict(font=dict(color='white')))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        metrics = ['Runs/100','Fours','Sixes','Matches']
        v1 = [int(s1['runs'] or 0)//100, int(s1['fours'] or 0), int(s1['sixes'] or 0), int(s1['matches'] or 0)]
        v2 = [int(s2['runs'] or 0)//100, int(s2['fours'] or 0), int(s2['sixes'] or 0), int(s2['matches'] or 0)]
        fig2 = go.Figure([go.Bar(name=p1, x=metrics, y=v1, marker_color=GREEN),
                           go.Bar(name=p2, x=metrics, y=v2, marker_color=RED)])
        fig2.update_layout(barmode='group', plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                            font_color='white', height=380, legend=dict(font=dict(color='white')))
        st.plotly_chart(fig2, use_container_width=True)

# ══════════════════ BOWLER VS BATSMAN ══════════════════
elif page == "🎯 Bowler vs Batsman":
    st.markdown('<h2 style="color:#00d4aa">🎯 Bowler vs Batsman</h2>', unsafe_allow_html=True)
    players = q("SELECT DISTINCT batsman FROM deliveries ORDER BY batsman")['batsman'].tolist()
    bowlers = q("SELECT DISTINCT bowler FROM deliveries ORDER BY bowler")['bowler'].tolist()
    col1, col2 = st.columns(2)
    with col1: batsman = st.selectbox("🏏 Batsman", players)
    with col2: bowler = st.selectbox("🎯 Bowler", bowlers)

    h = q(f"""SELECT COUNT(*) balls, SUM(batsman_runs) runs,
              ROUND(SUM(batsman_runs)*100.0/COUNT(*),2) sr,
              SUM(CASE WHEN batsman_runs=4 THEN 1 ELSE 0 END) fours,
              SUM(CASE WHEN batsman_runs=6 THEN 1 ELSE 0 END) sixes,
              SUM(wicket_flag) dismissals
              FROM deliveries WHERE batsman='{batsman}' AND bowler='{bowler}'""").iloc[0]

    st.markdown(f"### ⚔️ {batsman} vs {bowler}")
    c1,c2,c3,c4,c5,c6 = st.columns(6)
    c1.metric("Balls", int(h['balls'] or 0))
    c2.metric("Runs", int(h['runs'] or 0))
    c3.metric("SR", float(h['sr'] or 0))
    c4.metric("4s", int(h['fours'] or 0))
    c5.metric("6s", int(h['sixes'] or 0))
    c6.metric("Dismissals", int(h['dismissals'] or 0))

    if int(h['balls'] or 0) > 0:
        bb = q(f"""SELECT batsman_runs runs, COUNT(*) cnt FROM deliveries
                   WHERE batsman='{batsman}' AND bowler='{bowler}'
                   GROUP BY batsman_runs ORDER BY batsman_runs""")
        fig = px.bar(bb, x='runs', y='cnt', color='runs', color_continuous_scale='RdYlGn', text='cnt')
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                           font_color='white', height=350, showlegend=False, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("These two haven't faced each other in the dataset.")

# ══════════════════ TEAM ANALYTICS ══════════════════
elif page == "🏆 Team Analytics":
    st.markdown('<h2 style="color:#00d4aa">🏆 Team Analytics</h2>', unsafe_allow_html=True)
    teams = q("SELECT DISTINCT winner FROM matches WHERE winner IS NOT NULL ORDER BY winner")['winner'].tolist()
    team = st.selectbox("🏆 Select Team", teams)

    if team:
        ts = q(f"""SELECT COUNT(*) total, SUM(CASE WHEN winner='{team}' THEN 1 ELSE 0 END) wins
                   FROM matches WHERE team1='{team}' OR team2='{team}'""").iloc[0]
        total, wins = int(ts['total'] or 0), int(ts['wins'] or 0)
        losses = total - wins
        winpct = round(wins/total*100,1) if total else 0

        c1,c2,c3,c4 = st.columns(4)
        c1.metric("Matches", total); c2.metric("Wins", wins)
        c3.metric("Losses", losses); c4.metric("Win %", f"{winpct}%")
        st.markdown("---")

        col1, col2 = st.columns(2)
        with col1:
            fig = go.Figure([go.Pie(labels=['Wins','Losses'], values=[wins,losses], hole=0.5,
                                     marker_colors=[GREEN,RED])])
            fig.update_layout(title=f'{team} Win/Loss', paper_bgcolor='rgba(0,0,0,0)',
                               font_color='white', height=320, legend=dict(font=dict(color='white')))
            st.plotly_chart(fig, use_container_width=True)
        with col2:
            sw = q(f"""SELECT season, COUNT(*) wins FROM matches
                       WHERE winner='{team}' GROUP BY season ORDER BY season""")
            fig2 = px.bar(sw, x='season', y='wins', color='wins', color_continuous_scale='Teal', text='wins')
            fig2.update_layout(title=f'{team} Wins per Season', plot_bgcolor='rgba(0,0,0,0)',
                                paper_bgcolor='rgba(0,0,0,0)', font_color='white', height=320,
                                showlegend=False, coloraxis_showscale=False)
            st.plotly_chart(fig2, use_container_width=True)

# ══════════════════ MATCH ANALYTICS ══════════════════
elif page == "🪙 Match Analytics":
    st.markdown('<h2 style="color:#00d4aa">🪙 Match & Toss Analytics</h2>', unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        dt = q("""SELECT toss_decision, COUNT(*) matches,
                  ROUND(SUM(CASE WHEN toss_winner=winner THEN 1 ELSE 0 END)*100.0/COUNT(*),1) win_pct
                  FROM matches WHERE winner IS NOT NULL AND toss_winner IS NOT NULL
                  GROUP BY toss_decision""")
        fig = px.bar(dt, x='toss_decision', y='win_pct', color='toss_decision', text='win_pct',
                     color_discrete_map={'bat':GREEN,'field':RED})
        fig.update_traces(textposition='outside')
        fig.update_layout(title='Win % After Winning Toss', plot_bgcolor='rgba(0,0,0,0)',
                           paper_bgcolor='rgba(0,0,0,0)', font_color='white', height=350, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        dtd = q("""SELECT toss_decision, COUNT(*) cnt FROM matches
                   WHERE toss_decision IS NOT NULL GROUP BY toss_decision""")
        fig2 = go.Figure([go.Pie(labels=dtd['toss_decision'], values=dtd['cnt'], hole=0.4,
                                  marker_colors=[GREEN,BLUE])])
        fig2.update_layout(title='Bat vs Field Decision', paper_bgcolor='rgba(0,0,0,0)',
                            font_color='white', height=350, legend=dict(font=dict(color='white')))
        st.plotly_chart(fig2, use_container_width=True)

# ══════════════════ VENUE ANALYTICS ══════════════════
elif page == "🏟️ Venue Analytics":
    st.markdown('<h2 style="color:#00d4aa">🏟️ Venue Analytics</h2>', unsafe_allow_html=True)
    dv = q("""SELECT venue, COUNT(*) matches, ROUND(AVG(inning_runs),2) avg_score FROM
              (SELECT m.venue, d.match_id, d.inning, SUM(d.total_runs) inning_runs
               FROM deliveries d JOIN matches m ON d.match_id=m.match_id
               GROUP BY m.venue, d.match_id, d.inning) v
              GROUP BY venue HAVING COUNT(*)>5 ORDER BY avg_score DESC LIMIT 12""")
    fig = px.bar(dv, x='avg_score', y='venue', orientation='h', color='avg_score',
                 color_continuous_scale='Teal', text='avg_score', title='Average Score by Venue')
    fig.update_traces(textposition='outside')
    fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                       font_color='white', height=500, showlegend=False, coloraxis_showscale=False,
                       yaxis={'categoryorder':'total ascending'})
    st.plotly_chart(fig, use_container_width=True)

    fig2 = px.bar(dv, x='venue', y='matches', title='Matches Played per Venue',
                  color='matches', color_continuous_scale='Purples', text='matches')
    fig2.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                        font_color='white', height=350, xaxis_tickangle=-40,
                        showlegend=False, coloraxis_showscale=False)
    st.plotly_chart(fig2, use_container_width=True)

# ══════════════════ SEASON ANALYSIS ══════════════════
elif page == "📅 Season Analysis":
    st.markdown('<h2 style="color:#00d4aa">📅 IPL Season-wise Analysis</h2>', unsafe_allow_html=True)
    ds = q("""SELECT m.season, COUNT(DISTINCT m.match_id) matches,
              SUM(d.batsman_runs) total_runs,
              ROUND(SUM(d.batsman_runs)*1.0/COUNT(DISTINCT m.match_id),0) runs_per_match
              FROM matches m JOIN deliveries d ON m.match_id=d.match_id
              GROUP BY m.season ORDER BY m.season""")
    col1, col2 = st.columns(2)
    with col1:
        fig = px.line(ds, x='season', y='total_runs', title='Total Runs Per Season',
                      markers=True, color_discrete_sequence=[GREEN])
        fig.update_traces(line_width=3, marker_size=8)
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                           font_color='white', height=320, xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig2 = px.bar(ds, x='season', y='runs_per_match', title='Avg Runs Per Match',
                      color='runs_per_match', color_continuous_scale='Teal', text='runs_per_match')
        fig2.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                            font_color='white', height=320, showlegend=False,
                            coloraxis_showscale=False, xaxis_tickangle=-45)
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown('<div class="section-title">🏆 IPL Champions by Season</div>', unsafe_allow_html=True)
    st.caption("Champion = winner of the last recorded match (by date) in each season. The most recent season may be incomplete if the dataset predates the final.")
    champ = q("""SELECT DISTINCT ON (season) season, winner, match_date
                 FROM matches WHERE winner IS NOT NULL
                 ORDER BY season, match_date DESC""")
    champ.columns = ['Season','Champion (or latest result)','Last Match Date']
    st.dataframe(champ, use_container_width=True, hide_index=True)

# ══════════════════ ML PREDICTION ══════════════════
elif page == "🤖 Match Prediction":
    st.markdown('<h2 style="color:#00d4aa">🤖 ML Match Winner Prediction</h2>', unsafe_allow_html=True)
    st.caption("Random Forest model trained on IPL historical data")

    if model is None:
        st.error("Model not found. Run: python src/ml_model.py")
    else:
        teams = sorted(list(le_team.classes_))
        col1, col2, col3 = st.columns(3)
        with col1: team1 = st.selectbox("Team 1", teams)
        with col2: team2 = st.selectbox("Team 2", [t for t in teams if t != team1])
        with col3: season = st.slider("Season", 2008, 2026, 2024)
        col4, col5 = st.columns(2)
        with col4: toss_winner = st.selectbox("Toss Winner", [team1, team2])
        with col5: toss_decision = st.selectbox("Toss Decision", ["bat","field"])

        if st.button("🤖 Predict Winner!", type="primary", use_container_width=True):
            try:
                t1e = le_team.transform([team1])[0]
                t2e = le_team.transform([team2])[0]
                twe = le_team.transform([toss_winner])[0]
                tde = 1 if toss_decision=='bat' else 0
                t1w = team_winrate.get(team1, 0)
                t2w = team_winrate.get(team2, 0)
                tadv = 1 if toss_winner==team1 else 0
                prob = model.predict_proba([[t1e,t2e,twe,tde,t1w,t2w,tadv,season,0]])[0]
                p1p, p2p = prob[1]*100, prob[0]*100
                predicted = team1 if p1p > p2p else team2
                st.markdown("---")
                st.success(f"🏆 **{predicted}** wins — {max(p1p,p2p):.1f}% confidence")
                fig = go.Figure(go.Bar(x=[team1,team2], y=[p1p,p2p],
                                        marker_color=[GREEN if p1p>p2p else RED, RED if p1p>p2p else GREEN],
                                        text=[f"{p1p:.1f}%",f"{p2p:.1f}%"], textposition='outside',
                                        textfont=dict(color='white',size=16)))
                fig.update_layout(title='Win Probability', plot_bgcolor='rgba(0,0,0,0)',
                                   paper_bgcolor='rgba(0,0,0,0)', font_color='white', height=350,
                                   yaxis_range=[0,110], showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
            except Exception as e:
                st.error(f"Error: {e}")

# ══════════════════ FANTASY OPTIMIZER ══════════════════
elif page == "⭐ Fantasy Optimizer":
    st.markdown('<h2 style="color:#00d4aa">⭐ Dream11 Fantasy Optimizer</h2>', unsafe_allow_html=True)
    teams = q("SELECT DISTINCT batting_team FROM deliveries ORDER BY batting_team")['batting_team'].tolist()
    col1, col2 = st.columns(2)
    with col1: team_a = st.selectbox("Team A", teams)
    with col2: team_b = st.selectbox("Team B", [t for t in teams if t != team_a])

    if st.button("⚡ Generate Best XI", type="primary", use_container_width=True):
        db = q(f"""SELECT batsman, batting_team, SUM(batsman_runs) runs,
                   ROUND(SUM(batsman_runs)*100.0/COUNT(*),1) sr,
                   SUM(CASE WHEN batsman_runs=6 THEN 1 ELSE 0 END) sixes
                   FROM deliveries WHERE batting_team IN ('{team_a}','{team_b}')
                   GROUP BY batsman, batting_team HAVING COUNT(*)>30
                   ORDER BY runs DESC LIMIT 15""")
        db['fantasy_score'] = (db['runs']*0.5 + db['sixes']*2 + db['sr']*0.1).round(1)

        dbo = q(f"""SELECT bowler, bowling_team, SUM(wicket_flag) wickets,
                    ROUND(SUM(total_runs)*6.0/COUNT(*),2) economy
                    FROM deliveries WHERE bowling_team IN ('{team_a}','{team_b}')
                    GROUP BY bowler, bowling_team HAVING COUNT(*)>30
                    ORDER BY wickets DESC LIMIT 10""")
        dbo['fantasy_score'] = (dbo['wickets']*10 + (8-dbo['economy'].clip(upper=8))*2).round(1)

        top_bat = db.nlargest(1,'fantasy_score').iloc[0]
        top_bowl = dbo.nlargest(1,'fantasy_score').iloc[0]
        col1, col2 = st.columns(2)
        col1.success(f"👑 Captain: {top_bat['batsman']} ({top_bat['batting_team']}) — {int(top_bat['runs'])} runs")
        col2.info(f"🥈 Vice Captain: {top_bowl['bowler']} ({top_bowl['bowling_team']}) — {int(top_bowl['wickets'])} wickets")

        st.markdown("---")
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("### 🏏 Top Batsmen")
            st.dataframe(db[['batsman','batting_team','runs','sr','sixes','fantasy_score']].head(8),
                         use_container_width=True, hide_index=True)
        with col2:
            st.markdown("### 🎯 Top Bowlers")
            st.dataframe(dbo[['bowler','bowling_team','wickets','economy','fantasy_score']].head(6),
                         use_container_width=True, hide_index=True)

        fig = px.bar(db.head(10), x='fantasy_score', y='batsman', orientation='h',
                     color='batting_team', color_discrete_sequence=COLORS, title='Fantasy Scores')
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                           font_color='white', height=380, yaxis={'categoryorder':'total ascending'},
                           legend=dict(font=dict(color='white')))
        st.plotly_chart(fig, use_container_width=True)

st.markdown("""<div style='text-align:center;padding:25px 0 10px;color:#555;font-size:12px'>
🏏 CricVerse Analytics v3.0 | Python + PostgreSQL + Streamlit + ML | IPL 2008–2026</div>""", unsafe_allow_html=True)