-- sql/01_schema.sql
-- E-Commerce BI & Performance Analytics System
-- Schema: exact per PROJECT.md Section 6.2
-- W0-05: product column typos corrected (lenght -> length)
-- W0-06: all zip_code_prefix columns stored as TEXT

-- ── Dimension tables (must be created before fact tables that FK into them) ──

CREATE TABLE IF NOT EXISTS customers (
    customer_id              TEXT PRIMARY KEY,
    customer_unique_id       TEXT NOT NULL,
    customer_zip_code_prefix TEXT,       -- W0-06: stored as TEXT (arrives int64, cast in ETL)
    customer_city            TEXT,
    customer_state           TEXT
);

CREATE TABLE IF NOT EXISTS products (
    product_id                  TEXT PRIMARY KEY,
    product_category_name       TEXT,
    product_name_length         REAL,   -- W0-05: corrected from 'lenght'
    product_description_length  REAL,   -- W0-05: corrected from 'lenght'
    product_photos_qty          REAL,
    product_weight_g            REAL,
    product_length_cm           REAL,
    product_height_cm           REAL,
    product_width_cm            REAL
);

CREATE TABLE IF NOT EXISTS sellers (
    seller_id              TEXT PRIMARY KEY,
    seller_zip_code_prefix TEXT,         -- W0-06: stored as TEXT
    seller_city            TEXT,
    seller_state           TEXT
);

CREATE TABLE IF NOT EXISTS product_category_translation (
    product_category_name         TEXT PRIMARY KEY,
    product_category_name_english TEXT
);

-- geolocation: NOT a clean FK table — many rows per zip prefix in raw data.
-- ETL aggregates to one row per zip prefix (median lat/lng, Brazil bbox filtered).
CREATE TABLE IF NOT EXISTS geolocation (
    geolocation_zip_code_prefix TEXT,    -- W0-06: stored as TEXT
    geolocation_lat              REAL,
    geolocation_lng              REAL,
    geolocation_city             TEXT,
    geolocation_state            TEXT
);

-- ── Fact tables ────────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS orders (
    order_id                        TEXT PRIMARY KEY,
    customer_id                     TEXT NOT NULL,
    order_status                    TEXT,
    order_purchase_timestamp        DATETIME,
    order_approved_at               DATETIME,
    order_delivered_carrier_date    DATETIME,
    order_delivered_customer_date   DATETIME,   -- NULL for cancelled/undelivered — keep NULL per spec
    order_estimated_delivery_date   DATETIME,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE IF NOT EXISTS order_items (
    order_id            TEXT    NOT NULL,
    order_item_id       INTEGER NOT NULL,
    product_id          TEXT    NOT NULL,
    seller_id           TEXT    NOT NULL,
    shipping_limit_date DATETIME,
    price               REAL,
    freight_value       REAL,
    PRIMARY KEY (order_id, order_item_id),
    FOREIGN KEY (order_id)   REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (seller_id)  REFERENCES sellers(seller_id)
);

CREATE TABLE IF NOT EXISTS order_payments (
    order_id             TEXT    NOT NULL,
    payment_sequential   INTEGER NOT NULL,
    payment_type         TEXT,
    payment_installments INTEGER,
    payment_value        REAL,
    PRIMARY KEY (order_id, payment_sequential),
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
);

CREATE TABLE IF NOT EXISTS order_reviews (
    review_id               TEXT NOT NULL,
    order_id                TEXT NOT NULL,
    review_score            INTEGER,
    review_comment_title    TEXT,           -- frequently NULL — keep per spec; no NLP used
    review_comment_message  TEXT,           -- frequently NULL — keep per spec; no NLP used
    review_creation_date    DATETIME,
    review_answer_timestamp DATETIME,
    PRIMARY KEY (review_id, order_id),
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
);
