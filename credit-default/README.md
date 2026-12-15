# Credit Card Default Prediction

## Business question
Which credit card clients are most likely to miss next month's payment, and which early signals predict it best?

## Data
UCI "Default of Credit Card Clients": 30,000 credit card clients from Taiwan, with credit limit, demographics, six months of repayment status, bill amounts and payment amounts. The target is whether the client defaulted the following month.
- 6,636 of 30,000 clients defaulted (22.1%), so the classes are imbalanced.
- No missing values, and every client ID is unique.

## Tools
PostgreSQL, Python (pandas, SQLAlchemy, scikit-learn, matplotlib).

## Status
Work in progress. Data loading, cleaning and first exploration are done. Feature engineering, modelling and evaluation are next.

## Data cleaning
The raw table `raw_clients` is kept untouched. The cleaned table `clean_clients` is built in `sql/01_clean_clients.sql`.
- Education codes 0, 5 and 6 are not defined in the data documentation (345 clients). They are grouped with the existing "others" code 4, which then holds 468 clients.
- Marriage code 0 (54 clients) is not defined. It is grouped with "others" (code 3).
- The September repayment column was named `PAY_0` in the source and is renamed `pay_1` so that it lines up with `pay_2` to `pay_6`.

## Early findings
Repayment status in the most recent month is a strong signal. Clients two months late in September defaulted at 69.1%, against 12.8% for clients on revolving credit.

| September status (pay_1) | Clients | Default rate |
|---|---|---|
| Paid early or on time (-2, -1) | 8,445 | 13.2% to 16.8% |
| Revolving credit (0) | 14,737 | 12.8% |
| 1 month late | 3,688 | 33.9% |
| 2 months late | 2,667 | 69.1% |
| 3 months late | 322 | 75.8% |

Groups with 4 or more months of delay have 76 clients or fewer, so their rates are not reliable.

Default rate by education (after cleaning): graduate school 19.2%, university 23.7%, high school 25.2%, others 7.1%.

## SQL files
- `sql/01_clean_clients.sql`: builds `clean_clients` from `raw_clients`.
