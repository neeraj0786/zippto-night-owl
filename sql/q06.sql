-- Q6 Contribution margin per night order (idle store-night cost included) and per day order.
SELECT round((sum(cm) FILTER (WHERE hour_ist < 4) - (SELECT idle_cost FROM idle)) / count(*) FILTER (WHERE hour_ist < 4), 1) AS cm_night,
       round(avg(cm) FILTER (WHERE hour_ist >= 4), 1) AS cm_day FROM margin;
