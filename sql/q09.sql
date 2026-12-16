-- Q9 Refund rate (refunds / GMV) night vs day since launch.
SELECT CASE WHEN hour_ist < 4 THEN 'night' ELSE 'day' END band, round(-100.0 * sum(refund_amount) / sum(gmv), 2) refund_rate_pct
FROM delivered WHERE post_launch GROUP BY 1 ORDER BY 1 DESC;
