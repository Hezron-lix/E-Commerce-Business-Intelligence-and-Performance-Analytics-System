# 03_ANALYTICS_SPEC.md — Exact Analytics Logic

Read `PROJECT.md`, `02_WEEKLY_PLAN.md`, and `00_POSITIONING_AND_PHILOSOPHY.md` first. This file specifies the exact SQL and Python logic for every metric in Layer 2. **Reminder from `PROJECT.md` Section 6.3: all customer-level grouping uses `customer_unique_id`, never `customer_id`.**

**Fact/dimension reminder** (full explanation in `00_POSITIONING_AND_PHILOSOPHY.md` Section 2): every query below starts at the `orders`/`order_items` fact table and joins outward to dimension tables (`customers`, `sellers`, `products`, `geolocation`) for context. Each section heading below notes which business domain and query category it belongs to — use this grouping (not build order) when organizing the `sql/` folder mentally or when someone unfamiliar with the project needs to find "the seller queries."

### Query Domain Index

| Domain | Query | File |
|---|---|---|
| Customers | RFM Segmentation | `sql/02_rfm.sql` |
| Customers | Monthly Cohort Retention | `sql/03_cohort_retention.sql` |
| Operations | Delivery Performance vs. Review Score | `sql/04_delivery_vs_review.sql` |
| Sales | Category Revenue Trends | `sql/05_category_trends.sql` |
| Sellers | Seller Scorecard (★ differentiator) | `sql/06_seller_scorecard.sql` |

---

## 1. RFM Segmentation — Domain: Customers (`sql/02_rfm.sql`)

Only include orders where `order_status = 'delivered'`.

```sql
-- sql/02_rfm.sql
WITH order_base AS (
    SELECT
        c.customer_unique_id,
        o.order_id,
        o.order_purchase_timestamp,
        SUM(oi.price + oi.freight_value) AS order_value
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id, o.order_id, o.order_purchase_timestamp
),
rfm_base AS (
    SELECT
        customer_unique_id,
        JULIANDAY((SELECT MAX(order_purchase_timestamp) FROM order_base)) - JULIANDAY(MAX(order_purchase_timestamp)) AS recency_days,
        COUNT(DISTINCT order_id) AS frequency,
        SUM(order_value) AS monetary
    FROM order_base
    GROUP BY customer_unique_id
)
SELECT
    customer_unique_id,
    recency_days,
    frequency,
    monetary,
    NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,   -- lower recency_days = more recent = higher score
    NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
    NTILE(5) OVER (ORDER BY monetary ASC) AS m_score
FROM rfm_base;
```

**Python segment labeling (in `analytics.py`)** — apply after loading the query result into a DataFrame:

```python
def label_rfm_segment(row):
    r, f, m = row['r_score'], row['f_score'], row['m_score']
    if r >= 4 and f >= 4 and m >= 4:
        return 'Champions'
    elif r >= 3 and f >= 3:
        return 'Loyal Customers'
    elif r >= 4 and f <= 2:
        return 'New Customers'
    elif r <= 2 and f >= 3:
        return 'At-Risk'
    elif r <= 2 and f <= 2 and m <= 2:
        return 'Lost'
    else:
        return 'Needs Attention'

rfm_df['segment'] = rfm_df.apply(label_rfm_segment, axis=1)
```

---

## 2. Monthly Cohort Retention — Domain: Customers (`sql/03_cohort_retention.sql`)

```sql
-- sql/03_cohort_retention.sql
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
    JOIN customers c ON o.customer_id = c.customer_id
    JOIN first_purchase fp ON c.customer_unique_id = fp.customer_unique_id
    WHERE o.order_status = 'delivered'
)
SELECT
    cohort_month,
    order_month,
    CAST((JULIANDAY(order_month) - JULIANDAY(cohort_month)) / 30 AS INTEGER) AS month_number,
    COUNT(DISTINCT customer_unique_id) AS active_customers
FROM orders_with_cohort
GROUP BY cohort_month, order_month
ORDER BY cohort_month, order_month;
```

**Python (in `analytics.py`):** pivot this into a cohort_month × month_number matrix, then divide each row by its month_number=0 value to get retention percentages. Use `pandas.pivot_table`.

---

## 3. Delivery Performance vs. Review Score — Domain: Operations (`sql/04_delivery_vs_review.sql`)

Only include delivered orders with a non-null delivery date (see `PROJECT.md` Section 6.3).

```sql
-- sql/04_delivery_vs_review.sql
SELECT
    o.order_id,
    o.order_estimated_delivery_date,
    o.order_delivered_customer_date,
    CASE
        WHEN JULIANDAY(o.order_delivered_customer_date) > JULIANDAY(o.order_estimated_delivery_date)
        THEN 1 ELSE 0
    END AS is_late,
    JULIANDAY(o.order_delivered_customer_date) - JULIANDAY(o.order_estimated_delivery_date) AS days_vs_estimate,
    r.review_score
FROM orders o
JOIN order_reviews r ON o.order_id = r.order_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
  AND o.order_estimated_delivery_date IS NOT NULL;
```

**Python t-test (in `analytics.py`):**

```python
from scipy.stats import ttest_ind

on_time_scores = df[df['is_late'] == 0]['review_score']
late_scores = df[df['is_late'] == 1]['review_score']

t_stat, p_value = ttest_ind(on_time_scores, late_scores, equal_var=False, nan_policy='omit')
# Report: mean review score on-time vs late, t-statistic, p-value
# This p-value and the two means are the numbers to surface in the AI insight prompt (see 04_AI_LAYER_SPEC.md)
```

---

## 4. Category Revenue Trends — Domain: Sales (`sql/05_category_trends.sql`)

```sql
-- sql/05_category_trends.sql
SELECT
    COALESCE(t.product_category_name_english, 'unknown') AS category,
    DATE(o.order_purchase_timestamp, 'start of month') AS month,
    SUM(oi.price) AS revenue,
    COUNT(DISTINCT o.order_id) AS order_count
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
JOIN products p ON oi.product_id = p.product_id
LEFT JOIN product_category_translation t ON p.product_category_name = t.product_category_name
WHERE o.order_status = 'delivered'
GROUP BY category, month
ORDER BY month, revenue DESC;
```

---

## 5. Seller Scorecard — Domain: Sellers, ★ Hero Differentiator (`sql/06_seller_scorecard.sql`)

This is the project's foregrounded differentiator per council review — give it the most attention and the richest field set.

```sql
-- sql/06_seller_scorecard.sql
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
             AND JULIANDAY(o.order_delivered_customer_date) > JULIANDAY(o.order_estimated_delivery_date)
            THEN 1 ELSE 0
        END AS is_late
    FROM sellers s
    JOIN order_items oi ON s.seller_id = oi.seller_id
    JOIN orders o ON oi.order_id = o.order_id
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
    COUNT(DISTINCT so.order_id) AS total_orders,
    SUM(so.price) AS total_revenue,
    ROUND(100.0 * SUM(so.is_late) / COUNT(*), 1) AS late_delivery_pct,
    ROUND(sr.avg_review_score, 2) AS avg_review_score,
    RANK() OVER (ORDER BY SUM(so.price) DESC) AS revenue_rank
FROM seller_orders so
LEFT JOIN seller_reviews sr ON so.seller_id = sr.seller_id
WHERE so.order_status = 'delivered'
GROUP BY so.seller_id, so.seller_state, sr.avg_review_score
ORDER BY total_revenue DESC;
```

**Python (in `analytics.py`):** add a `performance_tier` column (e.g. `'Top Performer'` if revenue_rank ≤ 20 and late_delivery_pct < 5; `'At Risk'` if late_delivery_pct > 15 or avg_review_score < 3.5; else `'Standard'`) — this powers the conditional formatting in the Power BI hero visual (see `05_DASHBOARD_SPEC.md`).

---

## 6. `analytics.py` Orchestration Order

Antigravity should implement `analytics.py` to run in exactly this order, writing intermediate results to memory (not disk) until the final combined export:

1. Connect to `olist.db` (via `db_utils.py`)
2. Run RFM query → label segments → hold as `rfm_df`
3. Run cohort query → pivot to retention matrix → hold as `cohort_df`
4. Run delivery-vs-review query → run t-test → hold as `delivery_df` + `ttest_results` (dict with `on_time_mean`, `late_mean`, `t_stat`, `p_value`)
5. Run category trends query → hold as `category_df`
6. Run seller scorecard query → label performance tiers → hold as `seller_df`
7. Export all to `outputs/analytics_output.csv` — since these have different shapes, either (a) export as separate CSVs with a shared prefix (`analytics_output_rfm.csv`, `analytics_output_cohort.csv`, etc.) or (b) export one long-format CSV with a `metric_type` column distinguishing sections. **Choose (a)** — separate files are easier for Power BI to consume as distinct tables and avoid the earlier plan's ambiguity about a single monolithic CSV.
8. Also write `outputs/summary_stats.json` — a small flat JSON with top-line numbers (total revenue, total orders, at-risk customer %, late delivery %, avg review score) for direct use in the AI insight prompt in `04_AI_LAYER_SPEC.md`

---

**Continue to `04_AI_LAYER_SPEC.md` for the LLM prompt templates, fallback/caching implementation, and interactive Q&A grounding logic.**
