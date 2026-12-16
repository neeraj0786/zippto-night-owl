-- Q8 Night repeat rate: share of night customers with 2+ night orders since launch.
SELECT round(100.0 * avg(CASE WHEN n >= 2 THEN 1 ELSE 0 END), 1) repeat_pct
FROM (SELECT customer_id, count(*) n FROM delivered WHERE post_launch AND hour_ist < 4 GROUP BY 1);
