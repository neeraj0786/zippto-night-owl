"""Data quality: each issue, rows affected, the fix, and counts before and after."""
import duckdb, pathlib
con = duckdb.connect('zippto.duckdb', read_only=True)
q = lambda sql: con.execute(sql).fetchone()[0]
rows = [
 ('Rows in the raw export', q("SELECT count(*) FROM raw_orders"), '', ''),
 ('Duplicate orders (same order_id; copies differ in city spelling and timestamp format)', q("SELECT count(*) - count(DISTINCT order_id) FROM raw_orders"), 'kept the first row per order_id', q("SELECT count(*) FROM dedup")),
 ('City spelled 13 ways (Bangalore, BLR, Bombay, Gurgaon, Hyd, trailing spaces...)', q("SELECT count(*) FROM dedup WHERE trim(city) NOT IN ('Bengaluru','Mumbai','Gurugram','Hyderabad')"), 'mapped to 4 canonical cities', q("SELECT count(DISTINCT city) FROM norm")),
 ('Timestamps in UTC (legacy_pos rows end in Z) mixed with IST', q("SELECT count(*) FROM dedup WHERE created_at LIKE '%Z'"), 'converted to IST (+5:30) before hour banding', q("SELECT count(*) FROM orders WHERE hour_ist < 4")),
 ('Refunds stored as separate negative rows (order_id-R)', q("SELECT count(*) FROM norm WHERE status='REFUNDED'"), 'netted onto the original order', q("SELECT count(*) FROM orders WHERE refund_amount < 0")),
 ('Test orders (C_TEST_QA, gmv 1.0, is_test)', q("SELECT count(*) FROM norm WHERE is_test='true' OR customer_id='C_TEST_QA'"), 'removed', 0),
 ('Clean orders (all statuses)', q("SELECT count(*) FROM orders"), '', ''),
 ('Delivered orders used for economics', q("SELECT count(*) FROM delivered"), '', ''),
]
misband = q("""SELECT count(*) FROM dedup WHERE created_at LIKE '%Z'
  AND ((hour(strptime(replace(created_at,'Z',''),'%Y-%m-%dT%H:%M:%S')) < 4) <> (hour(strptime(replace(created_at,'Z',''),'%Y-%m-%dT%H:%M:%S') + INTERVAL 330 MINUTE) < 4))""")
out = ['| Issue | Rows affected | Fix | After |', '|---|---|---|---|'] + [f'| {a} | {b:,} | {c} | {d if d == "" else f"{d:,}"} |' for a, b, c, d in rows]
out.append(f'\nWithout the timezone fix, {misband:,} orders would land in the wrong side of the 00:00-04:00 night band.')
pathlib.Path('results/quality.md').write_text('\n'.join(out) + '\n'); print('\n'.join(out))
