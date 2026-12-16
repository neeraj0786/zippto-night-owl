# Zippto Night Owl: are late-night orders making or losing money?

India AI Open Round 2, Data Analyst (Build).

- **Report (PDF):** [report/Zippto_Night_Owl_Report.pdf](report/Zippto_Night_Owl_Report.pdf) (source: `report/REPORT.md`)
- **Live dashboard:** https://dyy8iuy5oit7i.cloudfront.net
- **Answer table:** [results/answers.md](results/answers.md), each answer from `sql/qNN.sql`

**Verdict:** night orders lose INR 24.4 each after rider, packaging and store-night costs (day orders earn INR 94.9). Free delivery lifts night orders by about 15%, mostly novelty, and deepens the loss. Keep night delivery only where it is close to break-even (Bengaluru, Mumbai) and drop free delivery.

## Run it

```bash
pip install duckdb pandas scipy streamlit
./get_data.sh                     # downloads the dataset into data/
python analysis/run_all.py        # cleaning, margin, the 12 questions, dashboard aggregates
python analysis/quality.py        # data quality table
python analysis/experiment.py     # experiment readout
cd dashboard && streamlit run app.py
```

## What's here

| Path | What |
|---|---|
| `sql/00_clean.sql` | All cleaning fixes, each explained |
| `sql/01_margin.sql` | Contribution margin build-up |
| `sql/q01.sql` to `sql/q12.sql` | One query per business question |
| `analysis/` | Runner, data quality counts, experiment (bootstrap CIs, randomisation check, novelty) |
| `dashboard/` | Streamlit app (filters: city, hour band, week, experiment group; drill-down by store) |
| `report/` | Report with the CFO memo and the AI section |

## Status

| Requirement | Status |
|---|---|
| M1 Data quality | Done |
| M2 Unit economics | Done |
| M3 12 questions | Done |
| M4 Experiment readout | Done |
| M5 Dashboard | Done |
| M6 CFO memo | Done |
| M7 AI judgment | Done |
| Bonus: day orders of night users, forecast, ask-the-data | Not done |

## AI usage log

Claude Code drafted the cleaning SQL and the bootstrap code. Every cleaning step is checked with before and after counts, and the 12 answers re-run from a clean DuckDB file. Two AI mistakes caught: `SELECT DISTINCT *` missed most duplicates (fixed by order_id), and hour bands were first computed on raw UTC timestamps (fixed by converting to IST first). Details in the report.
