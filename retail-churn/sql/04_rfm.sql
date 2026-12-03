-- RFM scores: recency and monetary in quintiles, frequency in fixed bands
CREATE TABLE rfm AS
SELECT customer_id, recency_days, frequency, monetary, churned, country,
       NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,
       CASE WHEN frequency = 1 THEN 1
            WHEN frequency = 2 THEN 2
            WHEN frequency <= 4 THEN 3
            WHEN frequency <= 8 THEN 4
            ELSE 5 END AS f_score,
       NTILE(5) OVER (ORDER BY monetary) AS m_score
FROM customer_summary;
