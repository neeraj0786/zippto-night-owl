-- Q11 Rows in the raw export stamped in UTC (legacy POS, ending in Z).
SELECT count(*) AS utc_rows FROM raw_orders WHERE created_at LIKE '%Z';
