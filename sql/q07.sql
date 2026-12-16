-- Q7 City with the most negative night margin per order.
SELECT city, round(avg(cm), 1) cm_per_night_order FROM margin WHERE hour_ist < 4 GROUP BY 1 ORDER BY 2 LIMIT 1;
