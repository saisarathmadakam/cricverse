# src/ml_model.py — FINAL Match Winner Prediction

import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report
import pickle
import warnings
warnings.filterwarnings('ignore')

DB_URL = "postgresql://postgres:saisarath@localhost:5432/cricverse"
engine = create_engine(DB_URL)

print("🤖 CricVerse ML — Match Winner Prediction")
print("=" * 50)

matches = pd.read_sql("SELECT * FROM matches", engine)
deliveries = pd.read_sql("SELECT * FROM deliveries", engine)
print(f"✅ Loaded {len(matches)} matches")
print(f"✅ Loaded {len(deliveries)} deliveries")

print("\n⚙️ Engineering features...")

# Fix season — extract first year as integer (handles '2020/21' -> 2020)
matches['season_num'] = matches['season'].astype(str).str.slice(0,4).astype(int)

# Team win rates
team_wins = matches[matches['winner'].notna()].groupby('winner').size()
team_matches = pd.concat([matches['team1'], matches['team2']]).value_counts()
team_winrate = (team_wins / team_matches).fillna(0)

# Powerplay runs per match (first innings)
powerplay = deliveries[deliveries['over'] <= 6].groupby(
    ['match_id','batting_team']
)['total_runs'].sum().reset_index()
powerplay.columns = ['match_id','batting_team','pp_runs']

inning1_teams = deliveries[deliveries['inning']==1][
    ['match_id','batting_team']
].drop_duplicates()
pp_innings1 = powerplay.merge(inning1_teams, on=['match_id','batting_team'])
pp_innings1 = pp_innings1[['match_id','pp_runs']]
pp_innings1.columns = ['match_id','team1_pp_runs']

# Build feature dataframe
df = matches.copy()
df = df[df['winner'].notna()]

le_team = LabelEncoder()
all_teams = pd.concat([df['team1'], df['team2'], df['winner']]).dropna().unique()
le_team.fit(all_teams)

df['team1_enc'] = le_team.transform(df['team1'])
df['team2_enc'] = le_team.transform(df['team2'])
df['toss_winner_enc'] = le_team.transform(df['toss_winner'])
df['toss_dec_enc'] = (df['toss_decision']=='bat').astype(int)
df['team1_winrate'] = df['team1'].map(team_winrate).fillna(0)
df['team2_winrate'] = df['team2'].map(team_winrate).fillna(0)
df['toss_advantage'] = (df['toss_winner']==df['team1']).astype(int)
df['season_feat'] = df['season_num']

df = df.merge(pp_innings1, on='match_id', how='left')
df['team1_pp_runs'] = df['team1_pp_runs'].fillna(0)

df['target'] = (df['winner']==df['team1']).astype(int)

features = ['team1_enc','team2_enc','toss_winner_enc','toss_dec_enc',
            'team1_winrate','team2_winrate','toss_advantage',
            'season_feat','team1_pp_runs']

X = df[features]
y = df['target']
print(f"✅ Features ready: {X.shape}")

print("\n🤖 Training Random Forest model...")
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
model = RandomForestClassifier(n_estimators=200, max_depth=10, random_state=42)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)
print(f"✅ Model trained! Accuracy: {accuracy*100:.1f}%")
print(classification_report(y_test, y_pred, target_names=['Team2 Wins','Team1 Wins']))

imp_df = pd.DataFrame({'feature':features,'importance':model.feature_importances_}).sort_values('importance', ascending=False)
print("\n🔍 Feature Importance:")
print(imp_df.to_string(index=False))

with open('src/model.pkl','wb') as f: pickle.dump(model, f)
with open('src/label_encoder.pkl','wb') as f: pickle.dump(le_team, f)
with open('src/team_winrate.pkl','wb') as f: pickle.dump(team_winrate, f)
print("\n✅ Model saved!")

def predict_winner(team1, team2, toss_winner, toss_decision, season=2024):
    t1e = le_team.transform([team1])[0]
    t2e = le_team.transform([team2])[0]
    twe = le_team.transform([toss_winner])[0]
    tde = 1 if toss_decision=='bat' else 0
    t1w = team_winrate.get(team1, 0)
    t2w = team_winrate.get(team2, 0)
    tadv = 1 if toss_winner==team1 else 0
    prob = model.predict_proba([[t1e,t2e,twe,tde,t1w,t2w,tadv,season,0]])[0]
    predicted = team1 if prob[1] > prob[0] else team2
    print(f"  {team1} vs {team2} | Toss: {toss_winner} ({toss_decision})")
    print(f"  🏆 Winner: {predicted} | {team1}: {prob[1]*100:.1f}% | {team2}: {prob[0]*100:.1f}%")

print("\n🏏 Test — RCB vs CSK:")
predict_winner("Royal Challengers Bangalore", "Chennai Super Kings", "Royal Challengers Bangalore", "bat")

print("\n" + "=" * 50)
print("✅ ML Model Complete!")