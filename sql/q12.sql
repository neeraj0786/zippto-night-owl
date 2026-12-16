-- Q12 Night orders per assigned user since launch, free delivery vs control (intent to treat).
WITH n AS (SELECT customer_id, count(*) c FROM delivered WHERE post_launch AND hour_ist < 4 GROUP BY 1)
SELECT e.experiment_group, round(sum(coalesce(n.c, 0)) * 1.0 / count(*), 3) night_orders_per_user
FROM exp e LEFT JOIN n USING (customer_id) GROUP BY 1 ORDER BY 1 DESC;
