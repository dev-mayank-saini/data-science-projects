DROP TABLE IF EXISTS features;

CREATE TABLE features AS
SELECT
    c.*,
    ROUND(bill_amt1::numeric / NULLIF(limit_bal, 0), 3) AS utilization_1,
    (pay_1 > 0)::int + (pay_2 > 0)::int + (pay_3 > 0)::int
      + (pay_4 > 0)::int + (pay_5 > 0)::int + (pay_6 > 0)::int AS months_late,
    GREATEST(pay_1, pay_2, pay_3, pay_4, pay_5, pay_6) AS max_delay,
    ROUND((bill_amt1 + bill_amt2 + bill_amt3 + bill_amt4 + bill_amt5 + bill_amt6) / 6.0, 2) AS avg_bill,
    ROUND((pay_amt1 + pay_amt2 + pay_amt3 + pay_amt4 + pay_amt5 + pay_amt6)::numeric
      / NULLIF(GREATEST(bill_amt1 + bill_amt2 + bill_amt3 + bill_amt4 + bill_amt5 + bill_amt6, 0), 0), 3) AS pay_to_bill_ratio
FROM clean_clients c;
