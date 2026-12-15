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
Baseline modelling and threshold analysis are complete.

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

## Feature engineering
`sql/02_features.sql` builds the `features` table from `clean_clients` with five added columns: credit utilisation (September bill / credit limit), number of late months out of six, worst delay, average bill, and total payments / total bills.

The number of late months separates risk clearly. Clients never late defaulted at 11.7%, and clients late in all six months defaulted at 70.3%.

| Months late (of 6) | Clients | Default rate |
|---|---|---|
| 0 | 19,931 | 11.7% |
| 1 | 4,426 | 29.8% |
| 2 | 1,899 | 38.8% |
| 3 | 1,154 | 50.9% |
| 4 | 951 | 57.3% |
| 5 | 298 | 57.4% |
| 6 | 1,341 | 70.3% |

The undefined education codes (0, 5, 6) have default rates close to the documented "others" code (5.7% for code 4), apart from code 6, which has only 51 clients. This supports grouping them together.

## Modelling
80/20 train/test split, stratified so both sets keep the 22.1% default rate (24,000 train rows, 6,000 test rows). Accuracy is not used, because predicting "no default" for everyone scores 77.9%.

| Model | ROC-AUC | Avg precision | Recall (defaulters) | Precision |
|---|---|---|---|---|
| September repayment status alone | 0.676 | n/a | n/a | n/a |
| Logistic regression (balanced classes) | 0.744 | 0.501 | 60.6% | 44.0% |
| Gradient boosting | 0.782 | 0.561 | 36.5% | 67.0% |

![ROC curves on the test set](images/roc_baseline.png)

## Choosing a threshold
Lowering the cutoff on gradient boosting catches more defaulters but flags more clients who would have paid.

| Threshold | Clients flagged | Recall | Precision | F1 |
|---|---|---|---|---|
| 0.15 | 47.3% | 77.3% | 36.1% | 0.492 |
| 0.20 | 33.5% | 65.8% | 43.4% | 0.523 |
| 0.25 | 26.5% | 59.9% | 49.9% | 0.545 |
| 0.30 | 22.4% | 54.6% | 53.9% | 0.542 |
| 0.35 | 18.6% | 48.8% | 58.1% | 0.531 |
| 0.40 | 15.6% | 43.7% | 62.0% | 0.513 |
| 0.50 | 12.1% | 36.5% | 67.0% | 0.473 |

F1 peaks at thresholds 0.25 to 0.30. At 0.25, gradient boosting reaches about the same recall as the balanced logistic regression (59.9% vs 60.6%) with higher precision (49.9% vs 44.0%). The right cutoff depends on the cost of a missed default versus a wrongly flagged client, which this dataset does not include.

## Most important features
Measured by how much test ROC-AUC drops when a feature is shuffled: `pay_1` (0.049), `months_late` (0.029), `utilization_1` (0.011), `avg_bill` (0.010). Two of the top three were engineered in SQL.

![Top 10 features](images/feature_importance.png)

Importance is shared between correlated features such as `avg_bill` and `bill_amt1`, so lower ranks are approximate.

## Limits
- The data covers one Taiwanese card issuer from April to September 2005.
- Results come from a single train/test split, not cross-validation, and the models use default settings without tuning.
- There is no cost data, so the threshold is a trade-off to be set by the business, not a single correct answer.

## SQL files
- `sql/01_clean_clients.sql`: builds `clean_clients` from `raw_clients`.
- `sql/02_features.sql`: builds `features` from `clean_clients`.
\n\n## Python scripts\n- `src/01_baseline_models.py`: split, baseline models and ROC plot.\n- `src/02_threshold_and_importance.py`: threshold table and feature importance.\n