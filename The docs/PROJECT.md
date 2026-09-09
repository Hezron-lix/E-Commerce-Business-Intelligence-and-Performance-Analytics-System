# PROJECT.md — E-Commerce BI & Performance Analytics System

**Status:** Council-approved, build-ready (3 review rounds complete)
**Build agent:** Antigravity
**Input data:** Olist Brazilian E-Commerce dataset (9 CSVs), already available locally
**Timeline:** 4 weeks + Week 0 prep (see `02_WEEKLY_PLAN.md`)

This is Part 1 of a multi-file spec. Read all parts before writing any code:
- `00_POSITIONING_AND_PHILOSOPHY.md` — **read this first.** How to describe this project, fact/dimension vocabulary, what the dataset can't answer, insight-writing discipline, and AI collaboration boundaries. No build instructions, but it shapes how everything else should be written.
- `PROJECT.md` (this file) — overview, architecture, schema, folder structure
- `02_WEEKLY_PLAN.md` — day-by-day build plan with checkpoints and fallbacks
- `03_ANALYTICS_SPEC.md` — exact SQL queries and Python analytics logic
- `04_AI_LAYER_SPEC.md` — LLM prompts, fallback/caching logic, interactive Q&A spec
- `05_DASHBOARD_SPEC.md` — Power BI and Excel deliverable specs
- `06_TESTING_AND_SUBMISSION.md` — test plan, README requirements, submission checklist

---

## 1. What This System Does

A single command (`python main.py`) turns 9 raw Olist CSV files into:
1. A cleaned, joined SQLite database (`olist.db`)
2. Computed business metrics (RFM segments, cohort retention, delivery-vs-review analysis, category trends, seller scorecards) in `analytics_output.csv`
3. AI-generated plain-English insights (static, with a stretch-goal interactive Q&A mode)
4. A 5-page Power BI dashboard with the **seller scorecard as the hero visual** (not RFM — this is the project's differentiator, see Section 2 below)
5. A single-page Excel pivot table summary

## 2. Non-Negotiable Design Principles

These come directly from three rounds of council review. Do not deviate from them without re-reading the rationale:

1. **Front-load risk, not sequence.** Power BI gets a working shell connected to real data by end of Week 1 — not Week 3. If later phases slip, there is always something demoable.
2. **Every risky component has a timeboxed checkpoint AND an explicit fallback.** No component is allowed to be "assume it works." See the checkpoint table in Section 6.
3. **The seller scorecard + delivery-vs-review analysis is the differentiator, not RFM.** Olist RFM dashboards are heavily oversaturated as a portfolio project. Foreground operations analytics instead.
4. **The interactive AI Q&A layer is a stretch goal with a named, pre-built Plan B** — not an all-or-nothing bet. If it doesn't land by its Week 3 checkpoint, the seller scorecard becomes the hero visual with explanatory text about where the AI layer would go. This is documented as a deliberate scope decision, not treated as a failure, in the README.
5. **No step is "assumed to work."** Every integration point (SQLite→Power BI, LLM API, foreign key joins) gets a dedicated smoke test before it is built on top of.
6. **Fix time is reserved, not implied.** Any day that includes a rehearsal, test, or checkpoint must be followed by a day with explicit slack to fix what was found — never immediately by "polish."

## 3. What This System Will NOT Claim to Answer

Before touching architecture, note the boundary. Per `00_POSITIONING_AND_PHILOSOPHY.md` Section 3, this project does not calculate true profit, marketing ROI, CAC, inventory optimization, supplier performance, or employee productivity — the Olist dataset has no cost, marketing spend, or inventory data to support any of these. State this explicitly in the README (`06_TESTING_AND_SUBMISSION.md`) rather than letting a stakeholder discover it by asking.

## 4. System Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    E-COMMERCE BI & PERFORMANCE SYSTEM                   │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│  LAYER 1: Data Engineering (ETL)                                         │
│  9 raw CSVs → clean (dates, nulls, currency, encoding) → SQLite (olist.db)│
│                          │                                                │
│                          ▼                                                │
│  LAYER 2: Core Analytics (SQL + Python)                                  │
│  RFM · Cohort Retention · Delivery-vs-Review · Category Trends ·         │
│  Seller Scorecard (★ hero differentiator)                                │
│  Output → analytics_output.csv                                           │
│                          │                                                │
│                          ▼                                                │
│  LAYER 3: AI Insight Generator                                           │
│  Static: prompt → LLM → insights.json (with cache + fallback)            │
│  Stretch: insights_query.py — interactive Q&A grounded in metrics + SQL  │
│  Fallback if stretch fails: seller scorecard becomes hero visual          │
│                          │                                                │
│                          ▼                                                │
│  LAYER 4: Visualisation & Reporting                                      │
│  Power BI (5 pages, seller scorecard hero) + Excel (1-page pivot)        │
│                                                                           │
│  CROSS-CUTTING: Fallback layer — cached insights + "Stale" flag on any   │
│  LLM failure. Tested in Week 2, re-tested in Week 4 rehearsal.           │
└─────────────────────────────────────────────────────────────────────────┘
```

## 5. Repository / Folder Structure

Antigravity should create exactly this structure. Do not rename folders — later specs reference these exact paths.

```
E-BIAS_Project/
│
├── data/                                   # Raw Olist CSVs (already present — do not modify)
│   ├── olist_customers_dataset.csv
│   ├── olist_orders_dataset.csv
│   ├── olist_order_items_dataset.csv
│   ├── olist_products_dataset.csv
│   ├── olist_sellers_dataset.csv
│   ├── olist_order_payments_dataset.csv
│   ├── olist_order_reviews_dataset.csv
│   ├── olist_geolocation_dataset.csv
│   └── product_category_name_translation.csv
│
├── src/
│   ├── etl.py                              # Layer 1
│   ├── analytics.py                        # Layer 2
│   ├── insights.py                         # Layer 3 (static + fallback)
│   ├── insights_query.py                   # Layer 3 (stretch: interactive Q&A)
│   ├── config.py                           # API keys from environment only
│   ├── db_utils.py                         # Shared SQLite connection helpers
│   └── main.py                             # Orchestrator
│
├── sql/
│   ├── 01_schema.sql                       # CREATE TABLE statements (see below)
│   ├── 02_rfm.sql
│   ├── 03_cohort_retention.sql
│   ├── 04_delivery_vs_review.sql
│   ├── 05_category_trends.sql
│   ├── 06_seller_scorecard.sql
│   └── test_connection.sql                 # Week 1 Day 3 Power BI connector smoke test
│
├── tests/
│   ├── test_etl.py
│   ├── test_joins.py                       # Week 0 sanity check
│   ├── test_fallback.py                    # Week 2 Day 4 fallback test harness
│   └── test_analytics.py
│
├── dashboard/
│   └── ecommerce_bi.pbix
│
├── excel/
│   └── executive_summary.xlsx
│
├── outputs/
│   ├── analytics_output.csv
│   ├── insights.json
│   └── insights_cache.json
│
├── docs/
│   ├── er_diagram.png                      # Week 0 deliverable
│   ├── known_caveats.md                    # Week 0 fallback content (see 02_WEEKLY_PLAN.md)
│   └── plan_b_content_check.md             # Week 3 Day 4 verification note
│
├── README.md
├── walkthrough.mp4
├── requirements.txt
└── .env.example                            # API key template — never commit real .env
```

## 6. Database Schema (Exact — Build This First)

This schema is the single most important artifact in the project. The council's #1 flagged risk across all three rounds was silent join failures across the 9 tables. Antigravity must implement `sql/01_schema.sql` exactly as follows before writing any ETL logic, and `tests/test_joins.py` must pass before proceeding to Week 1.

**Fact vs. dimension, for reference throughout this schema** (full explanation in `00_POSITIONING_AND_PHILOSOPHY.md` Section 2): `orders` and `order_items` are the **fact table** — they hold the measurable events (order value, freight, delivery time, payment value) that almost every query starts from. `customers`, `sellers`, `products`, and `geolocation` are **dimension tables** — they answer who/what/where and are joined in for context. Keep this distinction in mind when reading the ER summary below.

### 6.1 Entity Relationship Summary

```
customers ──< orders >── order_items >── products
                │              │              │
                │              │              └── product_category_name_translation
                │              │
                │              └── sellers
                │
                ├──< order_payments
                └──< order_reviews

geolocation (joined via zip_code_prefix to customers AND sellers — many-to-many, NOT a clean FK)
```

### 6.2 Table Definitions

```sql
-- customers
CREATE TABLE customers (
    customer_id TEXT PRIMARY KEY,
    customer_unique_id TEXT NOT NULL,
    customer_zip_code_prefix TEXT,
    customer_city TEXT,
    customer_state TEXT
);

-- orders
CREATE TABLE orders (
    order_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    order_status TEXT,
    order_purchase_timestamp DATETIME,
    order_approved_at DATETIME,
    order_delivered_carrier_date DATETIME,
    order_delivered_customer_date DATETIME,
    order_estimated_delivery_date DATETIME,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- order_items
CREATE TABLE order_items (
    order_id TEXT NOT NULL,
    order_item_id INTEGER NOT NULL,
    product_id TEXT NOT NULL,
    seller_id TEXT NOT NULL,
    shipping_limit_date DATETIME,
    price REAL,
    freight_value REAL,
    PRIMARY KEY (order_id, order_item_id),
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (seller_id) REFERENCES sellers(seller_id)
);

-- products
CREATE TABLE products (
    product_id TEXT PRIMARY KEY,
    product_category_name TEXT,
    product_name_length REAL,
    product_description_length REAL,
    product_photos_qty REAL,
    product_weight_g REAL,
    product_length_cm REAL,
    product_height_cm REAL,
    product_width_cm REAL
);

-- sellers
CREATE TABLE sellers (
    seller_id TEXT PRIMARY KEY,
    seller_zip_code_prefix TEXT,
    seller_city TEXT,
    seller_state TEXT
);

-- order_payments
CREATE TABLE order_payments (
    order_id TEXT NOT NULL,
    payment_sequential INTEGER NOT NULL,
    payment_type TEXT,
    payment_installments INTEGER,
    payment_value REAL,
    PRIMARY KEY (order_id, payment_sequential),
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
);

-- order_reviews
CREATE TABLE order_reviews (
    review_id TEXT NOT NULL,
    order_id TEXT NOT NULL,
    review_score INTEGER,
    review_comment_title TEXT,
    review_comment_message TEXT,
    review_creation_date DATETIME,
    review_answer_timestamp DATETIME,
    PRIMARY KEY (review_id, order_id),
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
);

-- geolocation (NOT a clean FK table — many rows per zip prefix, keep separate, aggregate before joining)
CREATE TABLE geolocation (
    geolocation_zip_code_prefix TEXT,
    geolocation_lat REAL,
    geolocation_lng REAL,
    geolocation_city TEXT,
    geolocation_state TEXT
);

-- product_category_name_translation
CREATE TABLE product_category_translation (
    product_category_name TEXT PRIMARY KEY,
    product_category_name_english TEXT
);
```

### 6.3 Known Data Quirks (Antigravity Must Handle These Explicitly)

These are documented, expected issues in the raw Olist CSVs. ETL must handle each one — do not treat any of these as unexpected errors:

| Table | Quirk | Required Handling |
|---|---|---|
| `orders` | `order_delivered_customer_date` is NULL for cancelled/undelivered orders | Keep NULL — do not drop the row. Delivery-vs-review analysis must filter `WHERE order_delivered_customer_date IS NOT NULL` |
| `orders` | `order_status` includes values other than 'delivered' (e.g. 'canceled', 'unavailable', 'shipped') | ETL loads all rows; analytics layer filters by status explicitly per-query, never globally |
| `order_reviews` | Duplicate `review_id` + `order_id` pairs can exist in raw data | Deduplicate on `(review_id, order_id)`, keep the row with the latest `review_answer_timestamp` |
| `order_reviews` | `review_comment_title` and `review_comment_message` are frequently NULL (majority of rows) | Keep NULL. Do not use comment text in this project (see original brief Section 4 — no NLP on Portuguese text) |
| `geolocation` | Multiple lat/lng rows per zip code prefix, sometimes with outlier coordinates (e.g. 0,0 or clearly wrong country) | Aggregate to one row per `zip_code_prefix` using the median lat/lng before any join; filter out rows where lat/lng fall outside Brazil's bounding box (roughly lat -34 to 5, lng -74 to -34) |
| `products` | `product_category_name` is NULL for some rows, and some category names have no match in the translation table | Left join to translation table; where no English name exists, use `'unknown'` — do not drop the product row |
| Currency fields (`price`, `freight_value`, `payment_value`) | Arrive as clean floats in this dataset version, but ETL must still cast explicitly and reject/flag non-numeric values rather than assume | Use `pd.to_numeric(..., errors='coerce')` and log any rows that become NaN as a result |
| Date fields | Arrive as strings in `YYYY-MM-DD HH:MM:SS` format | Parse with `pd.to_datetime(..., errors='coerce')`; log any that fail to parse |
| `customer_id` vs `customer_unique_id` | These are different — `customer_id` is one per order, `customer_unique_id` identifies the actual person across orders | **Critical for RFM/cohort analysis**: always group by `customer_unique_id`, never `customer_id`, or repeat customers will be miscounted as new customers |

This last point (`customer_id` vs `customer_unique_id`) is the single most common correctness bug in Olist-based projects. Flag it explicitly in code comments in `analytics.py` wherever customer grouping happens.

---

**Continue to `02_WEEKLY_PLAN.md` for the day-by-day build sequence, exact checkpoint definitions, and fallback trigger conditions.**
