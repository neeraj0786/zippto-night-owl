-- Q4 AOV (GMV per delivered order) night vs day since launch.
SELECT CASE WHEN hour_ist < 4 THEN 'night' ELSE 'day' END band, round(avg(gmv), 1) aov FROM delivered WHERE post_launch GROUP BY 1 ORDER BY 1 DESC;
