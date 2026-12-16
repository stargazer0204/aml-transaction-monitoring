# AML Transaction Monitoring

Detecting money laundering in **5.08M bank transactions** using SQL detection rules, graph analysis (NetworkX) and a hybrid risk score, delivered as a 4-page Power BI dashboard for AML analysts.

![Portfolio Overview](reports/dashboard_p1_overview.png)

## Key results

| Metric | Result |
|---|---|
| Precision of the **Critical** alert tier | **95.5%** (221 alerts, 211 confirmed launderers) |
| Precision in the **top 250** alerts | **88%** |
| Recall in the **top 5,000** alerts | **17%** (17× better than random) |
| Best single rule: loop detection (SCC ≥ 5 accounts) | **95.5% precision, 141× lift** |

## Dataset
[IBM Transactions for Anti Money Laundering (AML)](https://www.kaggle.com/datasets/ealtman2019/ibm-transactions-for-anti-money-laundering-aml), HI-Small version: 5,078,345 synthetic transactions, 0.102% laundering, about 497K sending accounts. Not included in this repo due to size. Download `HI-Small_Trans.csv` and `HI-Small_Patterns.txt` into `data/raw/`.

## Approach

### 1. EDA (9 findings)
- **ACH carries 87% of laundering** at 7× the overall rate; Reinvestment and Wire have none.
- **Data-leakage trap:** after 10 Sept only laundering chains are completing (59% laundering vs 0.1% normally), so date is never used as a rule input.
- Simulator warm-up spike on 1 Sept; weekend laundering rate about 2× weekdays.
- Class imbalance (0.1%), so rules are judged on **precision, recall and lift**, never accuracy.

### 2. Rule 1: Fan-Out (one account paying many receivers in a day)
- Found 15 hub accounts creating fake "100% precision" (label noise) and set them aside.
- ACH-only fan-out caught **2.8× more launderers at the same alert volume** than all-payment fan-out.

### 3. Rule 2: Courier (receive, then forward the same amount)
- v1 (same day, same currency) **showed no separation and was rejected**.
- Root cause from 1,483 confirmed laundering hops: 53% take over a day, 56% switch currency.
- v2: exchange rates derived from the data itself, all amounts converted to USD, next outgoing payment matched with an **ASOF JOIN** within 72h → **1.75× separation**.
- Non-monotonic finding: **one** exact forward = 18× base risk; **5+** forwards = below-average risk (routine behaviour).

### 4. Rule 3: Loop detection (graph)
- ACH payment graph (239K accounts, 209K routes) → **strongly connected components**.
- Loops of 5+ accounts are **75–100% launderers**; loops of 2–3 are mostly innocent.
- **Leakage check:** precision held at 97.8% using only pre-cutoff data.

### 5. Hybrid risk score
- Points scorecard (20 × ln(lift) per rule level) vs **logistic regression (5-fold CV)** vs the hybrid.
- **Hybrid** = loop ≥ 5 goes straight to the top, then scorecard points: best or tied-best at 5 of 6 alert budgets. Logistic regression lost because overlapping signals split credit.
- 5 alert tiers, each with a **plain-English reason code** (e.g. "Loop of 12 accounts; ACH to 6 receivers in one day").

## Dashboard (Power BI, 4 pages)

| Page | Purpose |
|---|---|
| Portfolio Overview | Volumes, laundering rate by day, payment format and hour |
| Rule Performance | Precision@K curves, precision by tier, rule comparison |
| Alert Queue | Analyst work page: slicers by tier/bank/loop size, ranked alerts with reasons |
| Loops & Patterns | Loop-size risk, rule complementarity, coverage gap and limitations |

![Rule Performance](reports/dashboard_p2_rules.png)
![Alert Queue (Critical tier selected)](reports/dashboard_p3_alerts.png)
![Loops & Patterns](reports/dashboard_p4_patterns.png)

## Limitations
- **87% of launderers trigger no rule.** They are likely the sources and end-points of chains, which look normal on their own. Next step: chain tracing from confirmed loops.
- Synthetic data: some patterns reflect the IBM simulator.
- Launderer label = "sent ≥1 laundering transaction", which is noisy for large accounts.
- Bitcoin uses a median FX rate (39.6% spread).

## Project structure
```
aml-transaction-monitoring/
├── data/raw/              # Kaggle files (not in repo)
├── data/processed/        # rule outputs + Power BI CSVs (generated)
├── notebooks/
│   ├── 01_eda.ipynb
│   ├── 02_rules.ipynb      # Rule 1 Fan-Out, Rule 2 Courier
│   ├── 03_graph.ipynb      # Rule 3 Loops (NetworkX SCC)
│   └── 04_risk_score.ipynb # scorecard vs logistic regression vs hybrid, exports
├── src/load_data.py       # CSV → DuckDB
├── dashboard/aml_dashboard.pbix
└── reports/               # data dictionary + dashboard screenshots
```

## How to run
```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
python src/load_data.py         # loads 5M rows into data/aml.duckdb
```
Then run the notebooks in order **01 → 02 → 03 → 04**. Open `dashboard/aml_dashboard.pbix` in Power BI Desktop. If the data path differs, update it under Transform data → Data source settings.

## Tech stack
Python · SQL (DuckDB) · Pandas · NetworkX · Scikit-learn · Power BI (DAX)