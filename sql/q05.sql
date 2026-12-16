-- Q5 On-time % (delivered within the promised minutes) night vs day since launch.
SELECT CASE WHEN hour_ist < 4 THEN 'night' ELSE 'day' END band,
       round(100.0 * avg(CASE WHEN delivered_minutes <= promised_minutes THEN 1 ELSE 0 END), 1) on_time_pct
FROM delivered WHERE post_launch GROUP BY 1 ORDER BY 1 DESC;
