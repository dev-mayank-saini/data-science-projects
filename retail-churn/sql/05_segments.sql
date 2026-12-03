-- Customer segments. At risk = recency score 3; Lost = recency scores 1-2.
CREATE TABLE rfm_segments AS
SELECT *,
  CASE
    WHEN r_score >= 4 AND f_score >= 4 THEN 'Champions'
    WHEN r_score >= 4 AND f_score >= 2 THEN 'Loyal'
    WHEN r_score >= 4 THEN 'Recent one-time'
    WHEN r_score >= 3 THEN 'At risk'
    ELSE 'Lost or low value'
  END AS segment
FROM rfm;
