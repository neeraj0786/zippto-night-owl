-- Q3 Share of delivered orders in the 00-04 IST band since launch.
SELECT round(100.0 * avg(CASE WHEN hour_ist < 4 THEN 1 ELSE 0 END), 2) AS night_share_pct FROM delivered WHERE post_launch;
