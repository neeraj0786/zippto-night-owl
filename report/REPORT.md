# Zippto Night Owl: are late-night orders making or losing money?

Data: 340,249 raw order rows over 16 weeks (night delivery launched in week 9). All numbers below come from `analysis/run_all.py` (DuckDB) and can be re-run from the repo.

## CFO memo: night delivery

**Decision.** Keep night delivery only in Bengaluru and Mumbai, with a smaller store set, and end the free-delivery offer. As run today, night orders lose money.

**Evidence.**

1. Each night order loses INR 24.4 after rider, packaging and store-night costs (day orders earn INR 94.9). Night store costs of INR 2,300 per store per night are the biggest gap; Gurugram and Hyderabad are worst; Hyderabad loses INR 54.7 per night order.
2. Free delivery raised night orders per user by about 15%, but the lift fell from +37% in week 9 to around +9% in the last five weeks, and it cut margin by about INR 25 per night order: we pay more for each extra order than it brings in.
3. Night users are loyal (85.7% of night customers ordered at night twice or more), and night refunds run higher (2.72% vs 1.81% of GMV). The habit is real, but it doesn't cover the cost yet.

**Risks.** The result hinges on store-night cost: cutting night store cost by 35% (fewer night stores, same orders) brings night orders to break-even, and Bengaluru (INR -4.7) and Mumbai (INR -12.3) are close already, while Gurugram and Hyderabad lose over INR 53 per order. The test ran 8 weeks, so the habit effect on day orders needs a longer read. December holidays may lift night demand.

## 1. Data quality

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

## 2. Unit economics

Contribution margin per delivered order = 22% of (GMV + refunds - discount) + delivery fee - rider cost (by IST hour) - packaging (INR 7) - night store cost (INR 2,300 per night-enabled store per night, spread over that store-night's orders; store-nights with no orders are added to the night total).

Night orders: INR -24.4 per order. Day orders: INR 94.9 per order. Night orders are margin-negative in every city.

## 3. The 12 questions

| Q | Question | Answer |
|---|---|---|
| 1 | Delivered orders after cleaning (duplicates, tests and refund rows removed). | 316981 |
| 2 | Net GMV (after refunds) since launch, by city. | Bengaluru, 32123772.0; Mumbai, 29164027.0; Gurugram, 17017373.0; Hyderabad, 16815853.0 |
| 3 | Share of delivered orders in the 00-04 IST band since launch. | 16.89 |
| 4 | AOV (GMV per delivered order) night vs day since launch. | night, 475.1; day, 575.3 |
| 5 | On-time % (delivered within the promised minutes) night vs day since launch. | night, 80.3; day, 66.6 |
| 6 | Contribution margin per night order (idle store-night cost included) and per day order. | -24.4, 94.9 |
| 7 | City with the most negative night margin per order. | Hyderabad, -54.7 |
| 8 | Night repeat rate: share of night customers with 2+ night orders since launch. | 85.7 |
| 9 | Refund rate (refunds / GMV) night vs day since launch. | night, 2.72; day, 1.81 |
| 10 | Duplicate rows removed. | 3702 |
| 11 | Rows in the raw export stamped in UTC (legacy POS, ending in Z). | 102224 |
| 12 | Night orders per assigned user since launch, free delivery vs control (intent to treat). | free_delivery, 0.747; control, 0.65 |


## Experiment readout: free night delivery vs control

Assigned users: 21,098 free delivery, 20,902 control.

**Randomisation check.** Group split by city: chi-square p = 0.49. Pre-launch orders per user: 3.408 vs 3.414 (Welch p = 0.83). Both balanced, so differences after launch can be read as the effect of free delivery.

| Metric | Free delivery | Control | Effect [95% CI] |
|---|---|---|---|
| Night conversion (share of users with 1+ night order) | 21.53% | 21.18% | +0.35 pp [-0.41, +1.10] |
| Night orders per assigned user | 0.747 | 0.650 | +14.9% [+10.2, +20.0] |
| Night AOV (INR) | 475.5 | 474.5 | +0.2% [-0.8, +1.2] |
| Margin per night order before idle store cost (INR) | -35.7 | -11.2 | -24.6 [-25.9, -23.2] |

**Novelty check (lift in night orders per user, by week):** week 9: +37%, week 10: +27%, week 11: +12%, week 12: +14%, week 13: +10%, week 14: +13%, week 15: +7%, week 16: -0%.
The lift starts at +37% in the first week and averages +9% over the last five weeks: a large part of the headline +15% is novelty. Judge the steady state, not the 8-week average.

Four metrics are tested; with a Bonferroni correction (alpha 0.0125) the frequency and margin effects stay significant, the AOV effect does not.

## Where AI helped, how I checked it, and where it was wrong

- **Helped:** drafting the DuckDB cleaning SQL and the bootstrap code for the confidence intervals (Claude Code). I checked every cleaning step with before and after counts (table above) and re-ran the 12 queries from a clean database.
- **Checked:** the experiment numbers were recomputed two ways (bootstrap and Welch t-test); they agree to the first decimal.
- **Wrong:** the AI first deduplicated with `SELECT DISTINCT *`, which removed only 1,133 of the 3,702 duplicate orders, because the copies differ in city spelling and timestamp format. Counting distinct order_id exposed it; I switched to one row per order_id.
- **Also wrong:** it first banded hours on the raw timestamps, which puts UTC-stamped orders 5.5 hours early; 17,533 orders would have changed band.
