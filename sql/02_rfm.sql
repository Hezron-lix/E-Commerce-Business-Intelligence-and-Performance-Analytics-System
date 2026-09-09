-- sql/02_rfm.sql
-- Domain: Customers | RFM Segmentation
-- Source: 03_ANALYTICS_SPEC.md Section 1
-- CRITICAL: Groups by customer_unique_id (per-person), NEVER customer_id (per-order surrogate).
-- Only delivered orders included per spec.

WITH order_base AS (
    SELECT
        c.customer_unique_id,
        o.order_id,
        o.order_purchase_timestamp,
        SUM(oi.price + oi.freight_value) AS order_value
    FROM orders o
    JOIN customers c  ON o.customer_id  = c.customer_id
    JOIN order_items oi ON o.order_id   = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id, o.order_id, o.order_purchase_timestamp
),
rfm_base AS (
    SELECT
        customer_unique_id,
        -- Recency: days since last purchase relative to dataset max date
        JULIANDAY((SELECT MAX(order_purchase_timestamp) FROM order_base))
            - JULIANDAY(MAX(order_purchase_timestamp))          AS recency_days,
        COUNT(DISTINCT order_id)                                AS frequency,
        SUM(order_value)                                        AS monetary
    FROM order_base
    GROUP BY customer_unique_id
)
SELECT
    customer_unique_id,
    recency_days,
    frequency,
    monetary,
    -- lower recency_days = more recent = higher r_score
    NTILE(5) OVER (ORDER BY recency_days DESC)  AS r_score,
    NTILE(5) OVER (ORDER BY frequency    ASC)   AS f_score,
    NTILE(5) OVER (ORDER BY monetary     ASC)   AS m_score
FROM rfm_base;
