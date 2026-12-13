# Data Dictionary — `transactions` table

Source: IBM Transactions for Anti Money Laundering (AML), HI-Small (Kaggle)
Rows: 5,078,345 | Period: 2022-09-01 to 2022-09-18 | Laundering rate: 0.102%

| Column | Type | Description | Notes |
|---|---|---|---|
| ts | TIMESTAMP | Date and time of the transaction | |
| from_bank | VARCHAR | Sender's bank ID | Kept as text to preserve leading zeros |
| from_account | VARCHAR | Sender's account ID (hex) | Unique only together with from_bank |
| to_bank | VARCHAR | Receiver's bank ID | |
| to_account | VARCHAR | Receiver's account ID (hex) | |
| amount_received | DOUBLE | Amount the receiver got | |
| receiving_currency | VARCHAR | Currency received | |
| amount_paid | DOUBLE | Amount the sender paid | |
| payment_currency | VARCHAR | Currency paid | |
| payment_format | VARCHAR | ACH, Cheque, Credit Card, Cash, Reinvestment, Wire, Bitcoin | |
| is_laundering | INTEGER | 1 = laundering, 0 = normal (label) | |

# EDA Findings: IBM AML HI-Small (5,078,345 transactions, 1–18 Sept 2022)

### 1. Laundering is extremely rare (class imbalance)
- Only **5,177 of 5.08M transactions (0.102%)** are laundering.
- A model that predicts "never laundering" would be 99.9% accurate and useless.
- So rules are judged by **precision** (of flagged, how many are truly laundering) and **recall** (of all laundering, how much we caught), not accuracy.

### 2. ACH is the main laundering channel
- ACH carries **4,483 laundering transactions (about 87% of all laundering)**.
- ACH laundering rate is **0.746%, about 7× the overall rate**.
- Reinvestment and Wire have **zero** laundering (likely a feature of the synthetic generator).
- ACH is cheap, fast and bulk-friendly, which suits fan-out and cycle patterns.

### 3. Count vs rate: the Saudi Riyal
- US Dollar has the most laundering by **count** (1,912).
- The Saudi Riyal has the highest **rate** (0.416%, about 4× overall) despite only 374 cases.
- Lesson: always check both volume (where most of the problem is) and rate (where risk is concentrated).
- Bitcoin has a *low* laundering rate (0.038%), which goes against the common stereotype.

### 4. Laundering amounts are larger
- USD only (to avoid mixing currencies).
- Median laundering amount **$5,970** vs **$901** for normal transactions (**about 6.6×**).
- Averages are distorted by extreme outliers (max normal transaction about $16.6B), so the **median** is the better measure.

### 5. Hour-0 spike is a simulation start-up artifact
- Every hour has about 193K transactions, except **hour 0 with 634,726 (about 3.3×)**.
- Hypothesis 1 (batch posting at exactly 00:00): **rejected**. Only about 18K transactions are at exactly 00:00.
- Hypothesis 2 (spike comes from specific dates): **confirmed**. **344,208** of the hour-0 transactions are on **1 Sept**, the first hour of the dataset (the simulator's warm-up burst).
- Weekday rhythm: about 34K hour-0 transactions on weekdays, about 22K on weekends (3, 4, 10 Sept), about 41–45K on Fridays.
- After 10 Sept, hour-0 activity drops to 1–6 transactions per day, so most of the data likely covers **1–10 Sept**.
- Implication: rules use **daily windows**, and the 1 Sept burst must not be mistaken for suspicious activity.

### 6. Laundering happens in business hours, not at night
- Laundering rate peaks at **11:00–16:00 (0.15–0.17%)** and is lowest at **20:00–23:00 (about 0.07%)**.
- Launderers appear to blend in with busy daytime traffic.
- Implication: a "night-time transaction" rule would perform badly on this data. EDA prevented a useless rule.

### 7. Account level vs transaction level
- **3,376 of 496,999 sending accounts (0.679%)** sent at least one laundering transaction.
- The account-level rate is about **7× the transaction-level rate**, because launderers also make normal-looking transactions to hide.
- **Decision:** rules will flag **accounts** (as real AML teams open cases on customers).
- **3,376 = answer key**: the recall of every rule is measured against this number.

### 8. Data window and a leakage trap (11–18 Sept)
- Real activity runs **1–10 Sept**. 1 Sept is inflated (1.11M transactions) by the simulator's warm-up.
- 11–18 Sept has only **1,108 transactions, but 655 (about 59%) are laundering**, compared with about 0.1% on normal days.
- Cause: normal activity stopped at 10 Sept, but laundering chains that had already started kept completing their hops.
- These 655 cases are **12.7% of all laundering**.
- **Data leakage risk:** a rule based on "date after 10 Sept" would look excellent here and be useless in a real bank.
- **Decision:** keep all data (labels are valid), but **no rule may use the date itself as a signal**. Rules use behaviour only.

### 9. Weekend laundering rate is about 2× higher
- Weekdays (5–8 Sept): about 482K transactions/day, laundering rate about **0.10–0.11%**.
- Weekends (3, 4, 10 Sept): about 207K transactions/day, laundering rate about **0.19–0.21%**.
- Fridays are the busiest (654K–754K) with the lowest rate (about 0.05–0.08%).
- Normal activity drops on weekends; laundering stays flat (about 400–440/day), so launderers stand out more.

*Note: IBM synthetic data. Patterns describe this dataset, not necessarily real banking.*