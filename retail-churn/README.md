# Retail Customer Churn Analysis

## Business question
Why are customers churning, and which segment should the business worry about most?

## Live dashboard
[Retail churn dashboard on Tableau Public](https://public.tableau.com/app/profile/mayank.saini2678/viz/Retailchurndashboard/Retailchurndashboard)

![Retail churn dashboard](images/dashboard.png)

## Data
UCI Online Retail II: 1,067,371 transactions from a UK online retailer, 1 Dec 2009 to 9 Dec 2011.

## Tools
PostgreSQL, Python (pandas, SQLAlchemy, matplotlib), Tableau Public.

## Data cleaning
Removed 261,822 of 1,067,371 rows (about 24.5%), leaving 805,549 rows and 5,878 customers.
- Rows with no customer ID (243,007): churn can't be tracked for anonymous buyers.
- Cancelled invoices starting with C (19,494): these are refunds, not sales.
- Rows with quantity of 0 or less (22,950): returns and stock adjustments.
- Rows with price of 0 or less (6,207): free items and accounting corrections.
The raw table is kept untouched. All analysis uses clean_transactions.
(These categories overlap, so they don't sum to the total removed.)

## Churn definition
A customer is churned if they made no purchase in the 90 days before the snapshot date of 10 Dec 2011.
- Typical repeat-order gaps: median 31 days, 75th percentile 70 days, 90th percentile 147 days.
- Sensitivity: 2,989 churned at 90 days (50.9%), 2,760 at 120 days (47.0%), 2,604 at 147 days (44.3%) out of 5,878 customers.
- The result doesn't change much with the cutoff, so the 90-day choice is stable.

## Findings
- Half of customers (50.9%) are churned under a 90-day definition, and the result is stable across 90, 120 and 147-day cutoffs.
- Revenue is concentrated: Champions are 23.9% of customers and 68.7% of revenue.
- Only about 22-24% of a cohort buys in any given month after the first, and this stays flat out to 12 months, so the main problem is turning first-time buyers into repeat buyers.
- 596 lapsed high-value customers generated about 14.6% of revenue and are the best win-back target.
Details are in the sections below.

## Cohort retention
Customers are grouped by the month of their first purchase. Retention is the share of each cohort that buys again N months later, averaged across cohorts that are old enough to be measured.
- Month 1: 23.1% of customers are active again.
- Month 3: 24.5% of customers are active again.
- Month 6: 21.8% of customers are active again.
- Month 12: 22.3% of customers are active again.

Caveats:
- The December 2009 cohort includes customers who may have bought before the dataset starts, so its retention looks slightly better than reality.
- The final month (December 2011) is partial, because data ends on 9 Dec.

## RFM scoring
Each of the 5,878 customers gets three scores from 1 (worst) to 5 (best):
- **Recency (R):** days since last purchase, scored in quintiles. Each score holds about 1,175 customers by design, so group sizes are equal while day ranges are not.
- **Frequency (F):** number of orders, scored in fixed bands (1, 2, 3-4, 5-8, 9+). Bands are used because many customers have exactly 1 order, and quintiles would split identical customers arbitrarily.
- **Monetary (M):** total revenue, scored in quintiles.

Recency check against the 90-day churn definition:
- R1 (411-739 days) and R2 (190-411 days): 100% churned.
- R3 (59-188 days): 54.2% churned. This band straddles the 90-day cutoff, so it holds the customers who can still be won back.
- R4 (20-59 days) and R5 (1-20 days): 0% churned.

Recency scores line up with the churn flag because churn is itself defined by recency. RFM is therefore used to separate customers by value (F and M), not to predict churn.

## Customer segments
Customers are grouped into five segments from their RFM scores. Three segments are recently active (R 4-5, split by frequency): Champions, Loyal and Recent one-time. The other two, At risk and Lost or low value, are customers with R 1-3.

| Segment | Customers | % of customers | % of revenue | Churn |
|---|---|---|---|---|
| Champions | 1,406 | 23.9% | 68.7% | 0% |
| At risk | 1,176 | 20.0% | 12.9% | 54.2% |
| Lost or low value | 2,352 | 40.0% | 13.0% | 100% |
| Loyal | 708 | 12.0% | 4.9% | 0% |
| Recent one-time | 236 | 4.0% | 0.5% | 0% |

Key findings:
- Revenue is highly concentrated. Champions are 23.9% of customers but generate 68.7% of revenue, about 8,670 per customer.
- Half of all customers (50.9%) are churned, but churn is not equally costly. The Lost segment is 40% of customers and only 13% of revenue.
- The At risk segment is the best win-back target. About 46% of its 1,176 customers (roughly 539) have not yet passed the 90-day churn line, and each has generated about 1,950 on average.
- Frequency is skewed: 1,623 customers placed only 1 order, while the top customer placed 398.

Segment definitions: At risk is recency score 3 (59-188 days since last order). Lost or low value is recency scores 1-2 (190+ days). Both include customers of every frequency, so the Lost group also contains formerly frequent buyers.

![Share of customers vs share of revenue by segment](images/segments.png)

**Reading the chart:** Champions are the only segment whose revenue share (68.7%) is far above its customer share (23.9%). Lost or low value is the opposite: 40.0% of customers but only 13.0% of revenue. Retention effort is best spent on keeping Champions and winning back valuable At risk customers, not on re-engaging every churned customer equally.

## Win-back opportunity
Customers with R scores 1-3 were split by value ("high value" = frequency score 4-5 and monetary score 4-5).

| Segment | Value tier | Customers | Revenue | Avg revenue per customer |
|---|---|---|---|---|
| At risk | High value | 393 | 1,614,767 | 4,109 |
| At risk | Other | 783 | 680,188 | 869 |
| Lost or low value | High value | 203 | 970,135 | 4,779 |
| Lost or low value | Other | 2,149 | 1,333,487 | 621 |

- 596 lapsed high-value customers (10.1% of customers) generated about 2.58M, roughly 14.6% of total revenue. The other 2,932 lapsed customers generated about 2.01M.
- Recommendation: put win-back effort first into the 393 high-value At risk customers, who last bought 59-188 days ago, and second into the 203 high-value Lost customers. Offer to the rest of the lapsed base should be low-cost or automated.
- Limits: the dataset has no campaign or contact data, so this ranks who is worth targeting. It does not estimate how many would respond. The data covers one UK-based online retailer from Dec 2009 to Dec 2011, and many customers are likely wholesale buyers.

## SQL files
The `sql/` folder holds the queries for cohort retention, RFM scoring and segmentation. The data cleaning and customer summary steps are described in the sections above.
