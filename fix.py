f = open('dashboard/app.py', 'r', encoding='utf-8')
c = f.read()
f.close()

# Fix innings
c = c.replace('d.innings', 'd.inning')
c = c.replace('GROUP BY match_id, innings', 'GROUP BY match_id, inning')
c = c.replace('match_id, innings,', 'match_id, inning,')

# Fix winner column
c = c.replace("AND winner!=''", '')
c = c.replace("winner!=''", 'winner IS NOT NULL')

# Fix id column
c = c.replace('WHERE id IN', 'WHERE match_id IN')
c = c.replace('SELECT MAX(id)', 'SELECT MAX(match_id)')

# Fix None values in h2h
c = c.replace(
    "c2.metric(\"Runs\", int(df_h2h['runs']))",
    "c2.metric(\"Runs\", int(df_h2h['runs'] or 0))"
)
c = c.replace(
    "c3.metric(\"SR\", float(df_h2h['sr']))",
    "c3.metric(\"SR\", float(df_h2h['sr'] or 0))"
)
c = c.replace(
    "c1.metric(\"Balls\", int(df_h2h['balls']))",
    "c1.metric(\"Balls\", int(df_h2h['balls'] or 0))"
)
c = c.replace(
    "c4.metric(\"4s\", int(df_h2h['fours']))",
    "c4.metric(\"4s\", int(df_h2h['fours'] or 0))"
)
c = c.replace(
    "c5.metric(\"6s\", int(df_h2h['sixes']))",
    "c5.metric(\"6s\", int(df_h2h['sixes'] or 0))"
)
c = c.replace(
    "c6.metric(\"Dismissals\", int(df_h2h['dismissals']))",
    "c6.metric(\"Dismissals\", int(df_h2h['dismissals'] or 0))"
)

f = open('dashboard/app.py', 'w', encoding='utf-8')
f.write(c)
f.close()
print('All fixes applied successfully!')