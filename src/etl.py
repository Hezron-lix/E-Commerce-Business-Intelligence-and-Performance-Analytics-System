# src/etl.py
import sys
sys.stdout.reconfigure(encoding='utf-8')
# Layer 1 — Data Engineering (ETL)
# Reads 9 raw Olist CSVs → cleans → loads into olist.db
#
# Cleaning rules applied per PROJECT.md Section 6.3 and docs/known_caveats.md.
# DO NOT modify data here beyond the documented cleaning rules.
# Any ambiguous cleaning decision not covered in PROJECT.md Section 6.3 must be
# added to docs/known_caveats.md and the most conservative interpretation used
# (retain data, do not drop) — per 00_POSITIONING_AND_PHILOSOPHY.md Section 5.

import os
import sqlite3
import pandas as pd
from datetime import datetime

from src.db_utils import get_connection, execute_sql_file

# ── Paths ─────────────────────────────────────────────────────────────────────
ROOT_DIR    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR    = os.path.join(ROOT_DIR, "data", "raw")
SQL_DIR     = os.path.join(ROOT_DIR, "sql")
SCHEMA_PATH = os.path.join(SQL_DIR, "01_schema.sql")
DB_PATH     = os.path.join(ROOT_DIR, "olist.db")

# Brazil bounding box — used to filter geolocation outliers (W0 caveat, spec Section 6.3)
BRAZIL_LAT_MIN, BRAZIL_LAT_MAX = -34.0, 5.0
BRAZIL_LNG_MIN, BRAZIL_LNG_MAX = -74.0, -34.0

# Date columns per table — parsed with pd.to_datetime(errors='coerce')
DATE_COLUMNS = {
    "orders": [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ],
    "order_items":   ["shipping_limit_date"],
    "order_reviews": ["review_creation_date", "review_answer_timestamp"],
}

# Currency columns — cast with pd.to_numeric(errors='coerce')
CURRENCY_COLUMNS = {
    "order_items":    ["price", "freight_value"],
    "order_payments": ["payment_value"],
}


# ── Logging helpers ───────────────────────────────────────────────────────────
def _log(msg: str) -> None:
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] {msg}")


def _log_coerce_nans(df: pd.DataFrame, col: str, table: str) -> None:
    """Log any rows that became NaN after a coerce cast — per spec requirement."""
    n = int(df[col].isna().sum())
    if n > 0:
        _log(f"  !! WARN [{table}.{col}]: {n} rows became NaN after cast — check known_caveats.md")


# ── Step 1: Load raw CSVs ─────────────────────────────────────────────────────
def _load_raw() -> dict[str, pd.DataFrame]:
    """Load all 9 CSVs. UTF-8 first, fallback to utf-8-sig per spec."""
    files = {
        "customers":             "customers.csv",
        "orders":                "orders.csv",
        "order_items":           "order_items.csv",
        "products":              "products.csv",
        "sellers":               "sellers.csv",
        "order_payments":        "order_payments.csv",
        "order_reviews":         "order_reviews.csv",
        "geolocation":           "geolocation.csv",
        "category_translation":  "category_translation.csv",
    }
    frames = {}
    for key, fname in files.items():
        path = os.path.join(DATA_DIR, fname)
        for enc in ("utf-8", "utf-8-sig"):
            try:
                df = pd.read_csv(path, encoding=enc, low_memory=False)
                frames[key] = df
                _log(f"  Loaded {fname:<45} shape={df.shape}  enc={enc}")
                break
            except UnicodeDecodeError:
                continue
        else:
            raise RuntimeError(f"Cannot decode {fname} with utf-8 or utf-8-sig")
    return frames


# ── Step 2: Clean each table ──────────────────────────────────────────────────

def _clean_customers(df: pd.DataFrame) -> pd.DataFrame:
    """
    W0-06: customer_zip_code_prefix arrives as int64 — cast to str (TEXT in schema).
    No rows dropped — all customers retained.
    """
    df = df.copy()
    df["customer_zip_code_prefix"] = df["customer_zip_code_prefix"].astype(str)
    return df


def _clean_orders(df: pd.DataFrame) -> pd.DataFrame:
    """
    Spec Section 6.3:
    - order_delivered_customer_date NULL for cancelled/undelivered → keep NULL (do not drop row)
    - order_status includes non-'delivered' values → keep all (analytics filters per-query)
    - All date columns parsed with errors='coerce'; failures logged
    """
    df = df.copy()
    for col in DATE_COLUMNS["orders"]:
        before_nulls = int(df[col].isna().sum())
        df[col] = pd.to_datetime(df[col], errors="coerce")
        after_nulls = int(df[col].isna().sum())
        new_nulls = after_nulls - before_nulls
        if new_nulls > 0:
            _log(f"  !! WARN [orders.{col}]: {new_nulls} new NaT after date parse")
    return df


def _clean_order_items(df: pd.DataFrame) -> pd.DataFrame:
    """
    Currency: price, freight_value → pd.to_numeric(errors='coerce'); log NaNs.
    Date: shipping_limit_date → pd.to_datetime(errors='coerce').
    """
    df = df.copy()
    for col in CURRENCY_COLUMNS["order_items"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        _log_coerce_nans(df, col, "order_items")
    for col in DATE_COLUMNS["order_items"]:
        df[col] = pd.to_datetime(df[col], errors="coerce")
    return df


def _clean_products(df: pd.DataFrame) -> pd.DataFrame:
    """
    W0-05: Rename typo columns (lenght → length).
    W0-04: product_category_name NULL for 610 rows → keep NULL (left-join to translation
           in analytics; unknown used as fallback per spec).
    No rows dropped.
    """
    df = df.copy()
    # W0-05 — Olist dataset typo fix
    df = df.rename(columns={
        "product_name_lenght":        "product_name_length",
        "product_description_lenght": "product_description_length",
    })
    # Numeric dimension columns — coerce any non-numeric values
    numeric_cols = [
        "product_name_length", "product_description_length",
        "product_photos_qty", "product_weight_g",
        "product_length_cm", "product_height_cm", "product_width_cm",
    ]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def _clean_sellers(df: pd.DataFrame) -> pd.DataFrame:
    """W0-06: seller_zip_code_prefix int64 → str."""
    df = df.copy()
    df["seller_zip_code_prefix"] = df["seller_zip_code_prefix"].astype(str)
    return df


def _clean_order_payments(df: pd.DataFrame) -> pd.DataFrame:
    """Currency: payment_value → pd.to_numeric(errors='coerce')."""
    df = df.copy()
    df["payment_value"] = pd.to_numeric(df["payment_value"], errors="coerce")
    _log_coerce_nans(df, "payment_value", "order_payments")
    return df


def _clean_order_reviews(df: pd.DataFrame) -> pd.DataFrame:
    """
    Spec Section 6.3:
    - Deduplicate on (review_id, order_id), keep the row with the latest
      review_answer_timestamp. Week 0 Step 0.2 confirmed 0 duplicates in this
      dataset — dedup is applied defensively as a no-op guard.
    - review_comment_title / review_comment_message: keep NULL — no NLP used per spec.
    - Date columns parsed with errors='coerce'.
    """
    df = df.copy()
    before = len(df)
    for col in DATE_COLUMNS["order_reviews"]:
        df[col] = pd.to_datetime(df[col], errors="coerce")
    # Defensive dedup — keep latest review_answer_timestamp per (review_id, order_id)
    df = (
        df.sort_values("review_answer_timestamp", ascending=True, na_position="first")
          .drop_duplicates(subset=["review_id", "order_id"], keep="last")
    )
    after = len(df)
    removed = before - after
    if removed > 0:
        _log(f"  !! INFO [order_reviews]: removed {removed} duplicate (review_id, order_id) rows")
    else:
        _log(f"  INFO [order_reviews]: no duplicates found (confirmed clean from Week 0)")
    return df


def _clean_geolocation(df: pd.DataFrame) -> pd.DataFrame:
    """
    Spec Section 6.3 + W0-06:
    1. Filter rows outside Brazil bounding box (lat -34 to 5, lng -74 to -34)
    2. Aggregate to one row per zip_code_prefix using median lat/lng
       (city/state taken as mode — most common value per prefix)
    3. Cast zip_code_prefix to str (W0-06)
    """
    df = df.copy()
    raw_count = len(df)

    # Step 1 — Filter outliers outside Brazil bounding box
    in_box = (
        (df["geolocation_lat"] >= BRAZIL_LAT_MIN) &
        (df["geolocation_lat"] <= BRAZIL_LAT_MAX) &
        (df["geolocation_lng"] >= BRAZIL_LNG_MIN) &
        (df["geolocation_lng"] <= BRAZIL_LNG_MAX)
    )
    df = df[in_box]
    filtered_count = raw_count - len(df)
    if filtered_count > 0:
        _log(f"  INFO [geolocation]: filtered {filtered_count:,} rows outside Brazil bbox")

    # Step 2 — Aggregate: median lat/lng, mode city/state per zip prefix
    geo_agg = df.groupby("geolocation_zip_code_prefix", as_index=False).agg(
        geolocation_lat=("geolocation_lat", "median"),
        geolocation_lng=("geolocation_lng", "median"),
        geolocation_city=("geolocation_city", lambda x: x.mode().iloc[0] if len(x) > 0 else None),
        geolocation_state=("geolocation_state", lambda x: x.mode().iloc[0] if len(x) > 0 else None),
    )
    _log(f"  INFO [geolocation]: aggregated {raw_count:,} raw rows -> {len(geo_agg):,} unique zip prefixes")

    # Step 3 — W0-06: cast zip prefix to str
    geo_agg["geolocation_zip_code_prefix"] = geo_agg["geolocation_zip_code_prefix"].astype(str)
    return geo_agg


def _clean_category_translation(df: pd.DataFrame) -> pd.DataFrame:
    """No cleaning needed — small, clean lookup table. Return as-is."""
    return df.copy()


# ── Step 3: Create DB schema ──────────────────────────────────────────────────
def _init_db(conn: sqlite3.Connection) -> None:
    """Drop existing tables (for a clean re-run) and re-apply sql/01_schema.sql."""
    # Drop in reverse FK dependency order so constraints don't block drops
    drop_order = [
        "order_reviews", "order_payments", "order_items",
        "orders", "geolocation", "product_category_translation",
        "products", "sellers", "customers",
    ]
    for tbl in drop_order:
        conn.execute(f"DROP TABLE IF EXISTS {tbl};")
    conn.commit()
    execute_sql_file(conn, SCHEMA_PATH)
    conn.commit()
    _log(f"  Schema applied from {SCHEMA_PATH}")


# ── Step 4: Load DataFrames into SQLite ───────────────────────────────────────
def _load_table(
    conn: sqlite3.Connection,
    df: pd.DataFrame,
    table_name: str,
    if_exists: str = "append",
) -> None:
    """Write DataFrame to SQLite table, then verify row count matches."""
    df.to_sql(table_name, conn, if_exists=if_exists, index=False)
    cursor = conn.execute(f"SELECT COUNT(*) FROM {table_name};")
    db_count = cursor.fetchone()[0]
    _log(f"  Loaded {table_name:<30} CSV rows={len(df):>8,}  DB rows={db_count:>8,}")
    if db_count != len(df):
        _log(f"  !! WARN [{table_name}]: row count mismatch after load!")


# ── Public entry point ────────────────────────────────────────────────────────
def run() -> None:
    """
    Full ETL pipeline:
      1. Load raw CSVs
      2. Clean each DataFrame
      3. Initialise olist.db schema
      4. Load all tables
      5. Final row-count verification
    """
    _log("=" * 60)
    _log("LAYER 1: ETL — Starting")
    _log("=" * 60)

    # 1. Load
    _log("Step 1/4 — Loading raw CSVs")
    raw = _load_raw()

    # 2. Clean
    _log("Step 2/4 — Cleaning DataFrames")
    cleaned = {
        "customers":                _clean_customers(raw["customers"]),
        "orders":                   _clean_orders(raw["orders"]),
        "order_items":              _clean_order_items(raw["order_items"]),
        "products":                 _clean_products(raw["products"]),
        "sellers":                  _clean_sellers(raw["sellers"]),
        "order_payments":           _clean_order_payments(raw["order_payments"]),
        "order_reviews":            _clean_order_reviews(raw["order_reviews"]),
        "geolocation":              _clean_geolocation(raw["geolocation"]),
        "product_category_translation": _clean_category_translation(raw["category_translation"]),
    }

    # 3. Initialise DB
    _log("Step 3/4 — Initialising olist.db schema")
    conn = get_connection(DB_PATH)
    _init_db(conn)

    # 4. Load — dimension tables first (FK references), then fact tables
    # CRITICAL NOTE: customer-level analytics must always use customer_unique_id,
    # never customer_id. customer_id is a per-order surrogate; customer_unique_id
    # identifies the actual person across orders. See PROJECT.md Section 6.3 and
    # docs/known_caveats.md W0-01. This is enforced in analytics.py grouping logic.
    _log("Step 4/4 — Loading tables into olist.db (dimensions first, then facts)")
    load_order = [
        # Dimensions (no FK deps on fact tables)
        ("customers",                   "customers"),
        ("products",                    "products"),
        ("sellers",                     "sellers"),
        ("product_category_translation","product_category_translation"),
        ("geolocation",                 "geolocation"),
        # Facts (FK deps on dimensions above)
        ("orders",                      "orders"),
        ("order_items",                 "order_items"),
        ("order_payments",              "order_payments"),
        ("order_reviews",               "order_reviews"),
    ]
    for df_key, tbl_name in load_order:
        _load_table(conn, cleaned[df_key], tbl_name)

    conn.commit()
    conn.close()

    # 5. Final summary
    _log("=" * 60)
    _log("ETL complete — olist.db written successfully")
    _log(f"Location: {DB_PATH}")
    _log("=" * 60)

    # Print expected vs actual for quick sanity check
    expected = {
        "customers": 99_441, "orders": 99_441, "order_items": 112_650,
        "products": 32_951, "sellers": 3_095, "order_payments": 103_886,
        "order_reviews": 99_224,
    }
    _log("Row-count sanity check (±5% tolerance per spec):")
    conn2 = get_connection(DB_PATH)
    all_ok = True
    for tbl, exp in expected.items():
        actual = conn2.execute(f"SELECT COUNT(*) FROM {tbl};").fetchone()[0]
        pct_diff = abs(actual - exp) / exp * 100
        status = "OK" if pct_diff <= 5.0 else "WARN"
        _log(f"  {tbl:<30} expected~{exp:>8,}  actual={actual:>8,}  diff={pct_diff:.2f}%  [{status}]")
        if status != "OK":
            all_ok = False
    conn2.close()

    if all_ok:
        _log("All row counts within 5% tolerance — ETL PASS")
    else:
        _log("!! One or more row counts outside 5% tolerance — review output above")


# ── Allow direct execution: python src/etl.py ─────────────────────────────────
if __name__ == "__main__":
    import sys, os
    # Ensure project root is on sys.path when run directly
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    run()
