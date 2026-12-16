-- Zippto Night Owl: cleaning. Every fix is counted in analysis/quality.py.
-- 1. Duplicates: the export repeats ~1% of orders, and the copies are not byte-identical (city
--    spelling and timestamp format differ), so SELECT DISTINCT misses most. Dedupe on order_id.
-- 2. City spellings: Bangalore/BLR/bengaluru -> Bengaluru, Bombay -> Mumbai, Gurgaon -> Gurugram, Hyd -> Hyderabad.
-- 3. Timestamps: legacy_pos rows are UTC ("...Z"); app rows are IST. Everything is converted to IST
--    BEFORE hour banding, otherwise 00:00-04:00 IST orders land in the 18:30-22:30 band.
-- 4. Refunds are separate rows (order_id + '-R', negative gmv): netted onto the original order.
-- 5. Test orders (is_test, customer C_TEST_QA, gmv 1.0): removed.
CREATE OR REPLACE TABLE raw_orders AS SELECT * FROM read_csv_auto('data/orders.csv', all_varchar=true);
CREATE OR REPLACE TABLE dedup AS
SELECT * EXCLUDE (rn) FROM (SELECT *, row_number() OVER (PARTITION BY order_id ORDER BY created_at) rn FROM raw_orders) WHERE rn = 1;
CREATE OR REPLACE TABLE norm AS
SELECT order_id, customer_id, store_id, rider_id,
  CASE lower(trim(city))
    WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru' WHEN 'bengaluru' THEN 'Bengaluru'
    WHEN 'bombay' THEN 'Mumbai' WHEN 'mumbai' THEN 'Mumbai'
    WHEN 'gurgaon' THEN 'Gurugram' WHEN 'gurugram' THEN 'Gurugram'
    WHEN 'hyd' THEN 'Hyderabad' WHEN 'hyderabad' THEN 'Hyderabad' END AS city,
  CASE WHEN created_at LIKE '%Z'
       THEN strptime(replace(created_at, 'Z', ''), '%Y-%m-%dT%H:%M:%S') + INTERVAL 330 MINUTE
       ELSE strptime(created_at, '%Y-%m-%d %H:%M:%S') END AS ts_ist,
  source_system, status, CAST(gmv AS DOUBLE) gmv, CAST(discount AS DOUBLE) discount,
  CAST(delivery_fee AS DOUBLE) delivery_fee, promo_code, CAST(promised_minutes AS INT) promised_minutes,
  TRY_CAST(delivered_minutes AS DOUBLE) delivered_minutes, is_test
FROM dedup;
CREATE OR REPLACE TABLE refunds AS
SELECT replace(order_id, '-R', '') AS order_id, sum(gmv) AS refund_amount FROM norm WHERE status = 'REFUNDED' GROUP BY 1;
CREATE OR REPLACE TABLE orders AS
SELECT n.*, coalesce(r.refund_amount, 0) AS refund_amount,
  hour(n.ts_ist) AS hour_ist,
  CASE WHEN hour(n.ts_ist) < 4 THEN 'night (00-04)' WHEN hour(n.ts_ist) < 6 THEN 'early (04-06)' ELSE 'day (06-24)' END AS hour_band,
  1 + date_diff('day', DATE '2026-08-03', CAST(n.ts_ist AS DATE)) // 7 AS week,
  n.ts_ist >= TIMESTAMP '2026-09-28 00:00:00' AS post_launch
FROM norm n LEFT JOIN refunds r USING (order_id)
WHERE n.status <> 'REFUNDED' AND n.is_test <> 'true' AND n.customer_id <> 'C_TEST_QA' AND n.order_id NOT LIKE 'T%';
CREATE OR REPLACE TABLE delivered AS SELECT * FROM orders WHERE status = 'DELIVERED';
CREATE OR REPLACE TABLE cost_rider AS SELECT * FROM read_csv_auto('data/cost_rider_by_hour.csv');
CREATE OR REPLACE TABLE stores AS SELECT * FROM read_csv_auto('data/stores.csv');
CREATE OR REPLACE TABLE exp AS SELECT * FROM read_csv_auto('data/experiment_assignment.csv');
