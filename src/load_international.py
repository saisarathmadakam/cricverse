# src/load_international.py — Load from cache + fast batch insert

import pandas as pd
from sqlalchemy import create_engine
import os

DB_URL = "postgresql://postgres:saisarath@localhost:5432/cricverse"
engine = create_engine(DB_URL)

MATCHES_CACHE = "data/raw/intl_matches_parsed.csv"
DELIVERIES_CACHE = "data/raw/intl_deliveries_parsed.csv"

print("📦 Loading from cached CSVs (no re-parsing needed)...")
df_matches = pd.read_csv(MATCHES_CACHE)
df_deliveries = pd.read_csv(DELIVERIES_CACHE)
print(f"✅ Loaded {len(df_matches):,} matches, {len(df_deliveries):,} deliveries from cache")

# ── Save matches (small, fast) ──
print("\n⏳ Saving intl_matches to database...")
df_matches.to_sql("intl_matches", engine, if_exists="replace", index=False)
print("✅ intl_matches saved")

# ── Save deliveries in visible batches (no method='multi' — that was hanging) ──
print("\n⏳ Saving intl_deliveries to database in batches...")
n = len(df_deliveries)
batch_size = 100_000
num_batches = (n // batch_size) + 1

for i in range(num_batches):
    start = i * batch_size
    end = min(start + batch_size, n)
    if start >= n:
        break
    batch = df_deliveries.iloc[start:end]
    batch.to_sql(
        "intl_deliveries", engine,
        if_exists="replace" if i == 0 else "append",
        index=False
    )
    print(f"   ... saved rows {start:,} to {end:,} ({end/n*100:.1f}%)")

print("✅ intl_deliveries saved")

print("\n🏆 TOP 5 ALL-FORMAT RUN SCORERS:")
print(pd.read_sql("""
    SELECT batsman, SUM(batsman_runs) runs
    FROM intl_deliveries GROUP BY batsman
    ORDER BY runs DESC LIMIT 5
""", engine).to_string(index=False))

print("\n✅ International module loaded!")