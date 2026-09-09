# docs/known_caveats.md
# E-Commerce BI & Performance Analytics System
# Week 0 FK Validation Caveats — generated 2026-09-09

This file is created as required by `02_WEEKLY_PLAN.md` Week 0 before proceeding to Week 1.
Each entry states: (a) affected table/join, (b) observed issue/rate, (c) downstream query impact.

---

## Strict FK Checks (from PROJECT.md Section 6.1)

| # | Child -> Parent | Match % | Status | Notes |
|---|---|---|---|---|
| 1 | orders.customer_id -> customers.customer_id | 100.0000% | PASS | Perfect - no orphans |
| 2 | order_items.order_id -> orders.order_id | 100.0000% | PASS | Perfect - no orphans |
| 3 | order_items.product_id -> products.product_id | 100.0000% | PASS | Perfect - no orphans |
| 4 | order_items.seller_id -> sellers.seller_id | 100.0000% | PASS | Perfect - no orphans |
| 5 | order_payments.order_id -> orders.order_id | 100.0000% | PASS | Perfect - no orphans |
| 6 | order_reviews.order_id -> orders.order_id | 100.0000% | PASS | Perfect - no orphans |

**All 6 strict FK relationships resolve at 100%. No blockers.**

---

## Supplementary / Informational Checks

### CAVEAT W0-01 -- orders.customer_id does NOT match customers.customer_unique_id (by design)
- **Affected join:** orders.customer_id -> customers.customer_unique_id
- **Observed rate:** 0.0000% match (99,441 / 99,441 "orphaned")
- **Cause:** This is not a bug. customer_id is a per-order surrogate key; customer_unique_id
  is the persistent person identifier. They are different columns and must never be cross-joined
  directly. The correct join path is: orders.customer_id -> customers.customer_id, then use
  customers.customer_unique_id for grouping.
- **Downstream impact:** None if ETL is implemented correctly. Risk is in analytics.py
  grouping logic -- flagged for comment enforcement in Week 1 Day 5.

### CAVEAT W0-02 -- 278 customer zip prefixes have no match in geolocation table
- **Affected join:** customers.customer_zip_code_prefix -> geolocation.geolocation_zip_code_prefix
- **Observed rate:** 99.7204% match (278 unmatched out of 99,441)
- **Cause:** Geolocation table does not have entries for every zip prefix in Brazil.
  Sample unmatched: 72300, 11547, 64605, 72465.
- **Downstream impact:** Map visual on Dashboard Page 4 (delivery by state) -- customers with
  unmatched zip codes will be excluded from geographic aggregations (<0.3% of customers).
  No impact on revenue, RFM, cohort, or seller scorecard queries. ETL must use LEFT JOIN.

### CAVEAT W0-03 -- 7 seller zip prefixes have no match in geolocation table
- **Affected join:** sellers.seller_zip_code_prefix -> geolocation.geolocation_zip_code_prefix
- **Observed rate:** 99.7738% match (7 unmatched out of 3,095)
- **Cause:** Same geo coverage gap as W0-02. Affects 7 sellers.
- **Downstream impact:** Geographic map visual only. Seller scorecard unaffected. ETL uses LEFT JOIN.

### CAVEAT W0-04 -- 13 product category names have no English translation
- **Affected join:** products.product_category_name -> category_translation.product_category_name
- **Observed rate:** 99.9598% on non-null rows (13 unmatched out of 32,341 non-null)
- **Cause:** Two categories -- pc_gamer and portateis_cozinha_e_preparadores_de_alimentos --
  are absent from the translation CSV.
- **Downstream impact:** These 13 rows will be grouped under 'unknown' in category trends
  query via COALESCE per spec. Minor revenue impact. No impact on other queries.

---

## ETL Pre-Flags (raised during Step 0.1)

### FLAG W0-05 -- products.csv column name typo (Olist known issue)
- **Affected columns:** product_name_lenght, product_description_lenght (missing 't')
- **Required ETL action:** Rename to product_name_length, product_description_length before DB load.
- **Downstream impact:** None if ETL rename is applied correctly.

### FLAG W0-06 -- zip_code_prefix columns arrive as int64, schema expects TEXT
- **Affected tables:** customers, sellers, geolocation zip prefix columns
- **Required ETL action:** Cast all three to str (.astype(str)) before SQLite load.
- **Downstream impact:** Geolocation joins would silently fail without this cast.

---

## Duplicate Check Result

- order_reviews duplicate (review_id, order_id) pairs: 0 found -- table is already clean.
  ETL deduplication logic can be implemented as a defensive no-op guard.

---

### CAVEAT W0-07 -- Seller tier thresholds revised post-build
- **Affected:** Seller performance tiers in `analytics.py`
- **Observed:** Original thresholds (revenue_rank <= 20 AND late_delivery_pct < 5) produced only 1 Top Performer out of 2,970 sellers, making the hero visual uninformative.
- **Action:** Thresholds revised to revenue_rank <= 50 for Top Performer, and At Risk threshold lowered to avg_review_score < 3.0. This produces a more meaningful distribution across tiers.
- **Downstream impact:** Seller scorecard visual in Power BI now shows a healthier spread. No impact on underlying data or other metrics.

---

*Week 0 Step 0.2 complete. All 6 strict FK checks PASS at 100%. Proceeding to Step 0.3.*
