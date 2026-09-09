-- sql/05_category_trends.sql
-- Domain: Sales | Category Revenue Trends
-- Source: 03_ANALYTICS_SPEC.md Section 4
-- COALESCE handles 13 products with no English translation (W0-04) → labelled 'unknown'.
-- Only delivered orders included per spec.

SELECT
    COALESCE(t.product_category_name_english, 'unknown') AS category,
    DATE(o.order_purchase_timestamp, 'start of month')   AS month,
    SUM(oi.price)                                        AS revenue,
    COUNT(DISTINCT o.order_id)                           AS order_count
FROM orders o
JOIN order_items oi ON o.order_id   = oi.order_id
JOIN products   p  ON oi.product_id = p.product_id
LEFT JOIN product_category_translation t
       ON p.product_category_name = t.product_category_name
WHERE o.order_status = 'delivered'
GROUP BY category, month
ORDER BY month, revenue DESC;
