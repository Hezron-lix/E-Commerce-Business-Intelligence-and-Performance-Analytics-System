# 05_DASHBOARD_SPEC.md — Power BI & Excel Deliverable Spec

Read the previous files first. This is Layer 4.

---

## 1. Power BI — 5 Pages, Seller Scorecard as Hero

**Data source mode:** determined by the Week 1 Day 3 connector checkpoint (`02_WEEKLY_PLAN.md`). If live SQLite connection works, connect pages that need raw drill-down directly to `olist.db`; connect all summary pages to the `outputs/analytics_output_*.csv` files regardless (these should always be flat-file sourced, even in live mode, since they're pre-aggregated). If the connector failed, all pages use CSV import mode — note this in the dashboard's info page per the fallback documentation requirement.

### Page 1 — Executive Summary
- KPI cards (top row): Total Revenue, Total Orders, Avg Review Score, Late Delivery %, At-Risk Customer %
- Below: a text box containing the current `insights.json` output (static AI insights) — refreshed on data refresh, not hard-coded
- If `insights.json` status is `"stale"` or `"unavailable"`, the text box must visibly show the warning text from `04_AI_LAYER_SPEC.md` Section 2.2 — do not silently hide fallback states from the dashboard

### Page 2 — Seller Scorecard (★ HERO PAGE — largest, most polished page in the deck)
- Primary visual: a table or matrix of all sellers from `analytics_output_seller.csv`, sorted by `revenue_rank`
- Columns: seller_id, seller_state, total_orders, total_revenue, late_delivery_pct, avg_review_score, performance_tier
- **Conditional formatting rules** (apply via Power BI's built-in conditional formatting on the table):
  - `performance_tier = 'Top Performer'` → green background
  - `performance_tier = 'At Risk'` → red/orange background
  - `late_delivery_pct` column → color scale (green low, red high)
  - `avg_review_score` column → color scale (red low, green high)
- Secondary visual: scatter plot of `late_delivery_pct` (x-axis) vs `avg_review_score` (y-axis), bubble size = `total_revenue`, to visually demonstrate the delivery-review relationship
- If Week 3's interactive AI layer succeeded (`04_AI_LAYER_SPEC.md` Section 3), add a text input box here calling `insights_query.py`. If Plan B was triggered, add the exact explanatory text box specified in `04_AI_LAYER_SPEC.md` Section 3.3 instead.

### Page 3 — Customer Analytics (RFM + Retention)
- RFM segment distribution: a bar or treemap chart from `analytics_output_rfm.csv`, one bar per segment (Champions, Loyal Customers, New Customers, At-Risk, Lost, Needs Attention)
- Cohort retention heatmap: matrix visual from the pivoted `analytics_output_cohort.csv`, cohort_month as rows, month_number as columns, cell color = retention %
- Note in a small text box: RFM/cohort is included for completeness, but is intentionally not the focus of this dashboard — see Page 2 for the primary analysis

### Page 4 — Operations (Delivery Performance)
- Bar chart: on-time vs. late average review score (from the t-test results in `summary_stats.json`), with the p-value displayed as a subtitle or text box (e.g., "Difference is statistically significant (p < 0.05)" or "Not statistically significant" depending on actual result — do not hard-code significance, compute it)
- Line chart: late delivery % over time (by month) if the data supports this trend view
- Map visual (optional, only if geolocation data was cleanly aggregated per `PROJECT.md` Section 5.3): delivery performance by state

### Page 5 — Product Trends
- Line chart: monthly revenue by top 5-8 categories (from `analytics_output_category.csv`) — do not plot all categories, it will be unreadable; filter to top N by total revenue
- Table: category revenue and order count, sortable

### Cross-Page Requirements
- Consistent color theme across all 5 pages (pick one accent color for "good" metrics, one for "at-risk" metrics, and reuse consistently — do not let each page invent its own palette)
- Every page has a page title and, where relevant, a "last refreshed" timestamp
- Do not use default Power BI theme — apply a custom theme file for a polished look (this is a Week 4 Day 4 task per `02_WEEKLY_PLAN.md`, not Week 1)

---

## 2. Excel Summary (`excel/executive_summary.xlsx`) — Single Pivot Page Only

Per council review, this is intentionally minimal — do not build a multi-tab workbook.

- One sheet named `Summary`
- One pivot table: rows = product category, values = sum of revenue and count of orders, from `analytics_output_category.csv`
- One chart embedded next to the pivot table (simple bar chart of revenue by category)
- A small header block above the pivot table with 3-4 top-line KPIs (total revenue, total orders, avg review score) as plain cells, not a pivot
- No additional tabs, no raw data dump — this file exists for executives who want a spreadsheet view of the same top-line numbers already in Power BI Page 1, not a full data export

---

**Continue to `06_TESTING_AND_SUBMISSION.md` for the test plan, README structure, and final submission checklist.**
