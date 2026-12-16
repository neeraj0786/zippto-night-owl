-- Q2 Net GMV (after refunds) since launch, by city.
SELECT city, round(sum(gmv + refund_amount)) AS net_gmv FROM delivered WHERE post_launch GROUP BY 1 ORDER BY 2 DESC;
