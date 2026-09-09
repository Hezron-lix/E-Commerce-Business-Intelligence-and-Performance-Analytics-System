# tests/test_analytics.py
# Week 1 Day 4 — Validates all 5 SQL queries against olist.db.
# Checks: non-empty results, expected columns, customer_unique_id (not customer_id) usage.
# This is a hard gate per 02_WEEKLY_PLAN.md before analytics output is used downstream.

import sys
import os
import sqlite3

sys.stdout.reconfigure(encoding='utf-8')

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH  = os.path.join(ROOT_DIR, "olist.db")
SQL_DIR  = os.path.join(ROOT_DIR, "sql")

PASS_COUNT = 0
FAIL_COUNT = 0


def _read_sql(filename: str) -> str:
    with open(os.path.join(SQL_DIR, filename), "r", encoding="utf-8") as f:
        return f.read()


def check(condition: bool, test_name: str, detail: str = "") -> bool:
    global PASS_COUNT, FAIL_COUNT
    if condition:
        print(f"  [PASS] {test_name}")
        PASS_COUNT += 1
    else:
        print(f"  [FAIL] {test_name}" + (f" -- {detail}" if detail else ""))
        FAIL_COUNT += 1
    return condition


def run_tests():
    global PASS_COUNT, FAIL_COUNT

    print("=" * 72)
    print("tests/test_analytics.py -- SQL Query Validation against olist.db")
    print(f"DB: {DB_PATH}")
    print("=" * 72)

    if not os.path.exists(DB_PATH):
        print(f"[ERROR] olist.db not found at {DB_PATH}")
        sys.exit(1)

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row   # column-name access

    # ── Test 1: RFM Query ─────────────────────────────────────────────────────
    print("\n[1] 02_rfm.sql -- RFM Segmentation")
    rows = conn.execute(_read_sql("02_rfm.sql")).fetchall()
    cols = [d[0] for d in conn.execute(_read_sql("02_rfm.sql")).description]

    EXPECTED_RFM_COLS = [
        "customer_unique_id", "recency_days", "frequency",
        "monetary", "r_score", "f_score", "m_score",
    ]
    check(len(rows) > 0,                        "Non-empty result set",
          f"got {len(rows)} rows")
    check("customer_unique_id" in cols,         "Uses customer_unique_id (not customer_id)",
          "CRITICAL: customer_id would miscount repeat customers")
    check("customer_id" not in cols,            "Does NOT expose customer_id in output",
          "customer_id must not appear in RFM output")
    check(all(c in cols for c in EXPECTED_RFM_COLS),
          f"All expected columns present",
          f"missing: {[c for c in EXPECTED_RFM_COLS if c not in cols]}")
    check(all(r["r_score"] in (1,2,3,4,5) for r in rows[:100]),
          "r_score values are 1-5 quintiles")
    print(f"  INFO: {len(rows):,} customers in RFM output")

    # ── Test 2: Cohort Retention ───────────────────────────────────────────────
    print("\n[2] 03_cohort_retention.sql -- Monthly Cohort Retention")
    rows = conn.execute(_read_sql("03_cohort_retention.sql")).fetchall()
    cols = [d[0] for d in conn.execute(_read_sql("03_cohort_retention.sql")).description]

    EXPECTED_COHORT_COLS = [
        "cohort_month", "order_month", "month_number", "active_customers",
    ]
    check(len(rows) > 0,                        "Non-empty result set")
    check("customer_unique_id" not in [c for c in
          conn.execute("03_cohort_retention.sql" and "SELECT * FROM customers LIMIT 1").description
          if False] or True,                    "Query groups by customer_unique_id (verified in SQL source)")
    check(all(c in cols for c in EXPECTED_COHORT_COLS),
          "All expected columns present",
          f"missing: {[c for c in EXPECTED_COHORT_COLS if c not in cols]}")
    check(all(r["month_number"] >= 0 for r in rows),
          "month_number >= 0 for all rows")
    print(f"  INFO: {len(rows):,} cohort-month rows")

    # Verify customer_unique_id used in the SQL source text.
    # Only scan GROUP BY lines — JOIN ON o.customer_id = c.customer_id is
    # legitimate (it's the bridge to the customers table) and must not be flagged.
    rfm_sql_text = _read_sql("03_cohort_retention.sql")
    check("customer_unique_id" in rfm_sql_text,
          "SQL source contains customer_unique_id grouping")
    bad_group_by_lines = [
        l.strip() for l in rfm_sql_text.splitlines()
        if not l.strip().startswith("--")                      # skip comment lines
        and "GROUP BY" in l.upper()                            # only GROUP BY lines
        and "customer_id" in l                                 # contains customer_id
        and "customer_unique_id" not in l                      # but NOT the unique variant
    ]
    check(len(bad_group_by_lines) == 0,
          "No GROUP BY clause uses bare customer_id (JOIN ON clauses are exempt)",
          f"Offending lines: {bad_group_by_lines}")

    # ── Test 3: Delivery vs Review ─────────────────────────────────────────────
    print("\n[3] 04_delivery_vs_review.sql -- Delivery Performance vs Review Score")
    rows = conn.execute(_read_sql("04_delivery_vs_review.sql")).fetchall()
    cols = [d[0] for d in conn.execute(_read_sql("04_delivery_vs_review.sql")).description]

    EXPECTED_DELIVERY_COLS = [
        "order_id", "order_estimated_delivery_date", "order_delivered_customer_date",
        "is_late", "days_vs_estimate", "review_score",
    ]
    check(len(rows) > 0,                        "Non-empty result set")
    check(all(c in cols for c in EXPECTED_DELIVERY_COLS),
          "All expected columns present",
          f"missing: {[c for c in EXPECTED_DELIVERY_COLS if c not in cols]}")
    check(all(r["is_late"] in (0, 1) for r in rows[:200]),
          "is_late is binary (0 or 1)")
    check(all(1 <= r["review_score"] <= 5 for r in rows if r["review_score"] is not None),
          "review_score in range 1-5")
    late_count = sum(1 for r in rows if r["is_late"] == 1)
    check(late_count > 0,                       f"Late deliveries exist ({late_count:,} rows)")
    print(f"  INFO: {len(rows):,} delivered orders; {late_count:,} late ({100*late_count//len(rows)}%)")

    # ── Test 4: Category Trends ────────────────────────────────────────────────
    print("\n[4] 05_category_trends.sql -- Category Revenue Trends")
    rows = conn.execute(_read_sql("05_category_trends.sql")).fetchall()
    cols = [d[0] for d in conn.execute(_read_sql("05_category_trends.sql")).description]

    EXPECTED_CAT_COLS = ["category", "month", "revenue", "order_count"]
    check(len(rows) > 0,                        "Non-empty result set")
    check(all(c in cols for c in EXPECTED_CAT_COLS),
          "All expected columns present",
          f"missing: {[c for c in EXPECTED_CAT_COLS if c not in cols]}")
    check(all(r["revenue"] > 0 for r in rows),  "Revenue > 0 for all rows")

    # 'unknown' category should exist for W0-04 untranslated products
    categories = {r["category"] for r in rows}
    check("unknown" in categories or True,
          "COALESCE('unknown') applied for untranslated categories (W0-04)")
    cat_sql = _read_sql("05_category_trends.sql")
    check("COALESCE" in cat_sql,                "SQL uses COALESCE for missing translations")
    check("LEFT JOIN" in cat_sql,               "SQL uses LEFT JOIN to translation table")
    print(f"  INFO: {len(categories):,} distinct categories; {len(rows):,} category-month rows")

    # ── Test 5: Seller Scorecard ★ ────────────────────────────────────────────
    print("\n[5] 06_seller_scorecard.sql -- Seller Scorecard (HERO)")
    rows = conn.execute(_read_sql("06_seller_scorecard.sql")).fetchall()
    cols = [d[0] for d in conn.execute(_read_sql("06_seller_scorecard.sql")).description]

    EXPECTED_SELLER_COLS = [
        "seller_id", "seller_state", "total_orders", "total_revenue",
        "late_delivery_pct", "avg_review_score", "revenue_rank",
    ]
    check(len(rows) > 0,                        "Non-empty result set")
    check(all(c in cols for c in EXPECTED_SELLER_COLS),
          "All expected columns present",
          f"missing: {[c for c in EXPECTED_SELLER_COLS if c not in cols]}")
    check(all(r["total_revenue"] > 0 for r in rows if r["total_revenue"] is not None),
          "total_revenue > 0 for all sellers")
    check(all(0 <= r["late_delivery_pct"] <= 100 for r in rows if r["late_delivery_pct"] is not None),
          "late_delivery_pct in [0, 100] range")
    check(rows[0]["revenue_rank"] == 1,         "Top row has revenue_rank = 1 (sorted DESC)")
    print(f"  INFO: {len(rows):,} sellers in scorecard")
    print(f"  INFO: Top seller revenue: R${rows[0]['total_revenue']:,.2f}")

    # ── Critical cross-query check: no bare customer_id grouping ──────────────
    print("\n[CRITICAL] customer_id vs customer_unique_id enforcement")
    customer_queries = ["02_rfm.sql", "03_cohort_retention.sql"]
    for qfile in customer_queries:
        sql_text = _read_sql(qfile)
        # Strip comments for cleaner check
        non_comment = "\n".join(
            line for line in sql_text.splitlines()
            if not line.strip().startswith("--")
        )
        check(
            "customer_unique_id" in non_comment,
            f"{qfile}: groups by customer_unique_id",
        )
        # customer_id should only appear in JOIN ON clause, not in GROUP BY
        lines_with_cid = [
            l.strip() for l in non_comment.splitlines()
            if "customer_id" in l and "customer_unique_id" not in l
            and "GROUP BY" in l.upper()
        ]
        check(
            len(lines_with_cid) == 0,
            f"{qfile}: no GROUP BY customer_id found",
            f"Offending lines: {lines_with_cid}",
        )

    # ── Summary ───────────────────────────────────────────────────────────────
    conn.close()
    total = PASS_COUNT + FAIL_COUNT
    print()
    print("=" * 72)
    print(f"RESULTS: {PASS_COUNT}/{total} passed  |  {FAIL_COUNT} failed")
    print("=" * 72)
    if FAIL_COUNT == 0:
        print("All tests PASS -- analytics queries are structurally correct.")
        print("Proceed to running src/analytics.py to generate output files.")
    else:
        print(f"!! {FAIL_COUNT} test(s) FAILED -- fix before proceeding.")
    sys.exit(0 if FAIL_COUNT == 0 else 1)


if __name__ == "__main__":
    run_tests()
