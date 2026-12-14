# AML Transaction Monitoring

Detecting money laundering in 5M+ bank transactions using SQL rules, graph analysis and a Power BI dashboard.

> 🚧 Work in progress

## Dataset
[IBM Transactions for Anti Money Laundering (AML)](https://www.kaggle.com/datasets/ealtman2019/ibm-transactions-for-anti-money-laundering-aml), HI-Small version
(5,078,345 synthetic transactions, 0.102% laundering). Not included in this repo due to size.
Download `HI-Small_Trans.csv` and `HI-Small_Patterns.txt` into `data/raw/`.

## Progress
- [x] Phase 1: Data loading (DuckDB) + EDA (9 findings, incl. a data-leakage trap)
- [x] Rule 1: Fan-Out (ACH filter + hub exclusion → 2.8× more launderers caught at equal alert volume)
- [x] Rule 2: Courier / Pass-Through (USD conversion + 72h next-hop → combined with Rule 1: 2.8× more launderers caught, 12.5× lift)
- [x] Rule 3: Loop detection with NetworkX (SCC size ≥ 5 → 95.5% precision, 141× lift, leakage-checked)
- [x] Account risk score (hybrid: loop override + points scorecard → 88% precision in the top 250; beat logistic regression)
- [ ] Power BI dashboard

## Tech stack
Python, SQL (DuckDB), Pandas, NetworkX, Scikit-learn, Power BI