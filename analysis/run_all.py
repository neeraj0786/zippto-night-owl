"""Runs the cleaning, margin and the 12 questions with DuckDB; writes results/answers.md and aggregates for the dashboard."""
import duckdb, pathlib, json
con = duckdb.connect('zippto.duckdb')
for f in ['sql/00_clean.sql', 'sql/01_margin.sql']:
    con.execute(pathlib.Path(f).read_text())
out = ['| Q | Question | Answer |', '|---|---|---|']
answers = {}
for i in range(1, 13):
    sql = pathlib.Path(f'sql/q{i:02d}.sql').read_text()
    title = sql.splitlines()[0].lstrip('- ')
    rows = con.execute(sql).fetchall()
    answers[f'Q{i}'] = rows
    out.append(f'| {i} | {title.split(chr(32), 1)[1]} | {"; ".join(", ".join(str(v) for v in r) for r in rows)} |')
pathlib.Path('results').mkdir(exist_ok=True)
pathlib.Path('results/answers.md').write_text('\n'.join(out) + '\n')
json.dump({k: [list(map(str, r)) for r in v] for k, v in answers.items()}, open('results/answers.json', 'w'), indent=1)
# dashboard aggregates: city x hour band x week x group (small enough to ship with the app)
con.execute("""COPY (SELECT o.city, o.hour_band, o.week, e.experiment_group, o.store_id,
  count(*) orders, sum(o.gmv) gmv, sum(o.gmv + o.refund_amount) net_gmv,
  sum(CASE WHEN o.delivered_minutes <= o.promised_minutes THEN 1 ELSE 0 END) on_time,
  count(DISTINCT o.customer_id) customers,
  sum(m.cm) cm, count(m.cm) cm_orders
  FROM delivered o JOIN exp e USING (customer_id) LEFT JOIN margin m USING (order_id)
  GROUP BY ALL) TO 'dashboard/agg.csv' (HEADER)""")
con.execute("""COPY (SELECT customer_id, city, hour_band, week, count(*) n FROM delivered GROUP BY ALL) TO 'dashboard/cust_week.csv' (HEADER)""")
print('\n'.join(out))
