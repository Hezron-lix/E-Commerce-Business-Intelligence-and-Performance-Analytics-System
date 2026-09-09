-- sql/06_seller_scorecard.sql
-- Domain: Sellers | Seller Scorecard  ★ HERO DIFFERENTIATOR
-- Source: 03_ANALYTICS_SPEC.md Section 5
-- This is the project's foregrounded differentiator per council review.
-- Includes ALL order statuses in seller_orders CTE (for full revenue picture),
-- then filters to 'delivered' in the final SELECT for rate calculations.

WITH seller_orders AS (
    SELECT
        s.seller_id,
        s.seller_state,
        o.order_id,
        oi.price,
        o.order_status,
        o.order_estimated_delivery_date,
        o.order_delivered_customer_date,
        CASE
            WHEN o.order_delivered_customer_date IS NOT NULL
             AND JULIANDAY(o.order_delivered_customer_date)
                 > JULIANDAY(o.order_estimated_delivery_date)
            THEN 1
            ELSE 0
        END AS is_late
    FROM sellers s
    JOIN order_items oi ON s.seller_id = oi.seller_id
    JOIN orders     o  ON oi.order_id  = o.order_id
),
seller_reviews AS (
    SELECT
        so.seller_id,
        AVG(r.review_score) AS avg_review_score
    FROM seller_orders so
    JOIN order_reviews r ON so.order_id = r.order_id
    GROUP BY so.seller_id
)
SELECT
    so.seller_id,
    so.seller_state,
    COUNT(DISTINCT so.order_id)                              AS total_orders,
    SUM(so.price)                                           AS total_revenue,
    ROUND(100.0 * SUM(so.is_late) / COUNT(*), 1)           AS late_delivery_pct,
    ROUND(sr.avg_review_score, 2)                           AS avg_review_score,
    RANK() OVER (ORDER BY SUM(so.price) DESC)               AS revenue_rank
FROM seller_orders so
LEFT JOIN seller_reviews sr ON so.seller_id = sr.seller_id
WHERE so.order_status = 'delivered'
GROUP BY so.seller_id, so.seller_state, sr.avg_review_score
ORDER BY total_revenue DESC;
