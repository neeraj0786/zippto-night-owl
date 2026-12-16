-- Q10 Duplicate rows removed.
SELECT (SELECT count(*) FROM raw_orders) - (SELECT count(*) FROM dedup) AS duplicate_rows_removed;
