-- Contribution margin per delivered order, post launch.
-- Net revenue = 22% of (GMV + refund - discount) + delivery fee.
-- Costs: rider cost by IST hour, packaging 7, night store cost 2300 per night-enabled store per night,
-- spread over that store-night's orders (store-nights with no orders still cost money: added to the total).
CREATE OR REPLACE TABLE store_nights AS
SELECT store_id, CAST(ts_ist AS DATE) d, count(*) n FROM delivered WHERE post_launch AND hour_ist < 4 GROUP BY 1, 2;
CREATE OR REPLACE TABLE margin AS
SELECT o.*, 0.22 * (o.gmv + o.refund_amount - o.discount) + o.delivery_fee AS net_revenue,
  c.rider_cost_per_order AS rider_cost, 7.0 AS packaging_cost,
  CASE WHEN o.hour_ist < 4 THEN 2300.0 / sn.n ELSE 0 END AS store_cost
FROM delivered o JOIN cost_rider c ON c.hour = o.hour_ist
LEFT JOIN store_nights sn ON sn.store_id = o.store_id AND sn.d = CAST(o.ts_ist AS DATE) AND o.hour_ist < 4
WHERE o.post_launch;
CREATE OR REPLACE TABLE margin AS SELECT *, net_revenue - rider_cost - packaging_cost - store_cost AS cm FROM margin;
-- Idle store-night cost: 16 night stores x 56 nights x 2300, minus what was allocated.
CREATE OR REPLACE TABLE idle AS
SELECT (SELECT count(*) FROM stores WHERE night_enabled) * 56 * 2300.0 - (SELECT sum(store_cost) FROM margin) AS idle_cost;
