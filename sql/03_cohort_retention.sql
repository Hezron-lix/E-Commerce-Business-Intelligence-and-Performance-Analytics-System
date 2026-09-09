-- sql/03_cohort_retention.sql
-- Domain: Customers | Monthly Cohort Retention
-- Source: 03_ANALYTICS_SPEC.md Section 2
-- CRITICAL: Groups by customer_unique_id (per-person), NEVER customer_id (per-order surrogate).
-- Only delivered orders included per spec.

WITH first_purchase AS (
    SELECT
        c.customer_unique_id,
        MIN(DATE(o.order_purchase_timestamp, 'start of month')) AS cohort_month
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
),
orders_with_cohort AS (
    SELECT
        c.customer_unique_id,
        fp.cohort_month,
        DATE(o.order_purchase_timestamp, 'start of month') AS order_month
    FROM orders o
    JOIN customers c     ON o.customer_id          = c.customer_id
    JOIN first_purchase fp ON c.customer_unique_id = fp.customer_unique_id
    WHERE o.order_status = 'delivered'
)
SELECT
    cohort_month,
    order_month,
    CAST(
        (JULIANDAY(order_month) - JULIANDAY(cohort_month)) / 30
    AS INTEGER)                              AS month_number,
    COUNT(DISTINCT customer_unique_id)       AS active_customers
FROM orders_with_cohort
GROUP BY cohort_month, order_month
ORDER BY cohort_month, order_month;
