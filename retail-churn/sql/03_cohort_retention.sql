-- Cohort retention: share of each first-purchase-month cohort active N months later
CREATE TABLE cohort_retention AS
WITH first_month AS (
  SELECT customer_id,
         DATE_TRUNC('month', MIN(invoice_date))::date AS cohort_month
  FROM clean_transactions
  GROUP BY customer_id
),
activity AS (
  SELECT DISTINCT customer_id,
         DATE_TRUNC('month', invoice_date)::date AS active_month
  FROM clean_transactions
),
joined AS (
  SELECT f.cohort_month, a.customer_id,
         (EXTRACT(YEAR FROM a.active_month) * 12 + EXTRACT(MONTH FROM a.active_month))
         - (EXTRACT(YEAR FROM f.cohort_month) * 12 + EXTRACT(MONTH FROM f.cohort_month))
         AS month_number
  FROM first_month f
  JOIN activity a ON a.customer_id = f.customer_id
)
SELECT cohort_month,
       month_number::int AS month_number,
       COUNT(DISTINCT customer_id) AS active_customers
FROM joined
GROUP BY cohort_month, month_number;
