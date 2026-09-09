-- sql/04_delivery_vs_review.sql
-- Domain: Operations | Delivery Performance vs Review Score
-- Source: 03_ANALYTICS_SPEC.md Section 3
-- Only delivered orders with non-null delivery date included (per PROJECT.md Section 6.3).
-- review_score (1-5 integer) is the ONLY review signal used — no NLP on comment text.

SELECT
    o.order_id,
    o.order_estimated_delivery_date,
    o.order_delivered_customer_date,
    CASE
        WHEN JULIANDAY(o.order_delivered_customer_date)
             > JULIANDAY(o.order_estimated_delivery_date)
        THEN 1
        ELSE 0
    END                                                             AS is_late,
    JULIANDAY(o.order_delivered_customer_date)
        - JULIANDAY(o.order_estimated_delivery_date)               AS days_vs_estimate,
    r.review_score
FROM orders o
JOIN order_reviews r ON o.order_id = r.order_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date  IS NOT NULL
  AND o.order_estimated_delivery_date  IS NOT NULL;
