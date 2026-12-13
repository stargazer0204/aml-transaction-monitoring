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