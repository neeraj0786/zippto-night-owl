| Issue | Rows affected | Fix | After |
|---|---|---|---|
| Rows in the raw export | 340,249 |  |  |
| Duplicate orders (same order_id; copies differ in city spelling and timestamp format) | 3,702 | kept the first row per order_id | 336,547 |
| City spelled 13 ways (Bangalore, BLR, Bombay, Gurgaon, Hyd, trailing spaces...) | 101,203 | mapped to 4 canonical cities | 4 |
| Timestamps in UTC (legacy_pos rows end in Z) mixed with IST | 100,526 | converted to IST (+5:30) before hour banding | 30,596 |
| Refunds stored as separate negative rows (order_id-R) | 10,005 | netted onto the original order | 10,005 |
| Test orders (C_TEST_QA, gmv 1.0, is_test) | 900 | removed | 0 |
| Clean orders (all statuses) | 325,642 |  |  |
| Delivered orders used for economics | 316,981 |  |  |

Without the timezone fix, 17,533 orders would land in the wrong side of the 00:00-04:00 night band.
