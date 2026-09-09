# tests/test_joins.py
# Week 1 Day 2 — FK validation against live olist.db
# Mirrors Week 0 Step 0.2 (pandas checks) but runs against real SQLite rows.
# Pass condition: >=99% match rate on every strict FK per 02_WEEKLY_PLAN.md.
# Fail action: log to docs/known_caveats.md, do NOT block — soft checkpoint.

import sys
import os
import sqlite3

sys.stdout.reconfigure(encoding='utf-8')

# Resolve project root regardless of where this script is called from
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH  = os.path.join(ROOT_DIR, "olist.db")
CAVEATS  = os.path.join(ROOT_DIR, "docs", "known_caveats.md")

PASS_THRESHOLD = 99.0   # % — per spec

# ── Helper ─────────────────────────────────────────────────────────────────────
def check_fk(conn, label, child_tbl, child_col, parent_tbl, parent_col):
    """
    Uses a LEFT JOIN to find orphaned rows:
      SELECT COUNT(*) of child rows WHERE parent PK IS NULL after left join.
    Returns a result dict.
    """
    sql = f"""
        SELECT
            COUNT(*)                                   AS total_child,
            SUM(CASE WHEN p.{parent_col} IS NULL
                     THEN 1 ELSE 0 END)               AS orphaned
        FROM {child_tbl}  c
        LEFT JOIN {parent_tbl} p
            ON c.{child_col} = p.{parent_col};
    """
    total, orphaned = conn.execute(sql).fetchone()
    orphaned  = orphaned or 0
    matched   = total - orphaned
    match_pct = round(100.0 * matched / total, 4) if total else 0.0
    status    = "PASS" if match_pct >= PASS_THRESHOLD else "FAIL"

    # Collect up to 5 sample orphan values for diagnostics
    samples = []
    if orphaned > 0:
        sample_sql = f"""
            SELECT DISTINCT c.{child_col}
            FROM {child_tbl} c
            LEFT JOIN {parent_tbl} p ON c.{child_col} = p.{parent_col}
            WHERE p.{parent_col} IS NULL
            LIMIT 5;
        """
        samples = [r[0] for r in conn.execute(sample_sql).fetchall()]

    return {
        "label":    label,
        "total":    total,
        "matched":  matched,
        "orphaned": orphaned,
        "pct":      match_pct,
        "status":   status,
        "samples":  samples,
    }


def run_sanity_unique_id(conn):
    """
    CRITICAL check: confirm customer_unique_id != customer_id at the DB level.
    customer_id  = per-order surrogate  (1 row per order  → should equal orders count)
    customer_unique_id = per-person ID  (fewer distinct values → real customer count)
    This difference is the #1 correctness risk for RFM/cohort analytics.
    """
    sql = """
        SELECT
            COUNT(*)                           AS total_customer_rows,
            COUNT(DISTINCT customer_id)        AS distinct_customer_id,
            COUNT(DISTINCT customer_unique_id) AS distinct_customer_unique_id
        FROM customers;
    """
    total, dist_id, dist_uid = conn.execute(sql).fetchone()
    return total, dist_id, dist_uid


def run_duplicate_review_check(conn):
    """Confirm no duplicate (review_id, order_id) pairs survived ETL dedup."""
    sql = """
        SELECT COUNT(*) - COUNT(DISTINCT review_id || '|' || order_id)
        AS duplicate_pairs
        FROM order_reviews;
    """
    dups = conn.execute(sql).fetchone()[0]
    return dups


# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    print("=" * 72)
    print("tests/test_joins.py — FK Validation against olist.db")
    print(f"DB: {DB_PATH}")
    print("=" * 72)

    if not os.path.exists(DB_PATH):
        print(f"[ERROR] olist.db not found at {DB_PATH}")
        sys.exit(1)

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")

    results = []

    # ── Strict FK checks ──────────────────────────────────────────────────────
    checks = [
        ("orders.customer_id -> customers.customer_id",
         "orders",        "customer_id",  "customers",  "customer_id"),
        ("order_items.order_id -> orders.order_id",
         "order_items",   "order_id",     "orders",     "order_id"),
        ("order_items.product_id -> products.product_id",
         "order_items",   "product_id",   "products",   "product_id"),
        ("order_items.seller_id -> sellers.seller_id",
         "order_items",   "seller_id",    "sellers",    "seller_id"),
        ("order_payments.order_id -> orders.order_id",
         "order_payments","order_id",     "orders",     "order_id"),
        ("order_reviews.order_id -> orders.order_id",
         "order_reviews", "order_id",     "orders",     "order_id"),
    ]

    for label, ct, cc, pt, pc in checks:
        r = check_fk(conn, label, ct, cc, pt, pc)
        results.append(r)
        icon = "[PASS]" if r["status"] == "PASS" else "[FAIL]"
        print(f"\n{icon} {r['label']}")
        print(f"       Total rows  : {r['total']:,}")
        print(f"       Matched     : {r['matched']:,}")
        print(f"       Orphaned    : {r['orphaned']:,}")
        print(f"       Match %     : {r['pct']:.4f}%")
        if r["orphaned"] > 0:
            print(f"       Samples     : {r['samples']}")

    # ── CRITICAL: customer_unique_id sanity check ─────────────────────────────
    print()
    print("=" * 72)
    print("CRITICAL SANITY CHECK: customer_id vs customer_unique_id")
    print("=" * 72)
    total, dist_id, dist_uid = run_sanity_unique_id(conn)
    print(f"  customers table total rows          : {total:,}")
    print(f"  DISTINCT customer_id values          : {dist_id:,}  (per-order surrogate key)")
    print(f"  DISTINCT customer_unique_id values   : {dist_uid:,}  (per-PERSON key -- use this for RFM/cohort)")
    print()
    ratio = dist_id / dist_uid if dist_uid else 0
    print(f"  Ratio customer_id / customer_unique_id: {ratio:.3f}x")
    print(f"  => On average each real customer made {ratio:.2f} orders in this dataset")
    if dist_id != dist_uid:
        print("  [OK] The two columns are NOT equal -- correct. Analytics must always")
        print("       GROUP BY customer_unique_id, never customer_id.")
    else:
        print("  [WARN] customer_id == customer_unique_id count -- unexpected. Investigate.")

    # ── Duplicate review check ────────────────────────────────────────────────
    print()
    print("=" * 72)
    print("DUPLICATE CHECK: order_reviews (review_id, order_id)")
    print("=" * 72)
    dups = run_duplicate_review_check(conn)
    if dups == 0:
        print(f"  [OK] 0 duplicate (review_id, order_id) pairs -- ETL dedup held.")
    else:
        print(f"  [WARN] {dups:,} duplicate (review_id, order_id) pairs found in DB!")

    conn.close()

    # ── Summary table ─────────────────────────────────────────────────────────
    print()
    print("=" * 72)
    print("SUMMARY TABLE")
    print("=" * 72)
    print(f"{'Foreign Key':<55} {'Match %':>9}  Status")
    print("-" * 72)
    all_pass = True
    failures = []
    for r in results:
        bullet = "[V]" if r["status"] == "PASS" else "[X]"
        print(f"{r['label']:<55} {r['pct']:>8.4f}%  {bullet} {r['status']}")
        if r["status"] != "PASS":
            all_pass = False
            failures.append(r)
    print("=" * 72)

    # ── Caveat logging ────────────────────────────────────────────────────────
    if failures:
        print(f"\n[!] {len(failures)} FK check(s) FAILED — logging to docs/known_caveats.md")
        with open(CAVEATS, "a", encoding="utf-8") as f:
            f.write("\n\n---\n## Week 1 Day 2 — Additional FK Failures (Live DB)\n\n")
            for fl in failures:
                f.write(f"### CAVEAT W1-DB — {fl['label']}\n")
                f.write(f"- Match %: {fl['pct']:.4f}%  Orphaned: {fl['orphaned']:,}\n")
                f.write(f"- Sample orphan values: {fl['samples']}\n")
                f.write(f"- **Action required:** investigate before analytics queries use this join.\n\n")
        print("  Caveats appended to docs/known_caveats.md")
    else:
        print("\n[OK] All 6 strict FK checks PASS at >=99%. No caveats to log.")

    # ── Exit code (soft checkpoint — never blocks) ────────────────────────────
    # Per spec 02_WEEKLY_PLAN.md: log discrepancies and proceed regardless.
    print("\nDay 2 checkpoint result:", "PASS" if all_pass else "SOFT-FAIL (caveats logged, proceeding)")
    sys.exit(0)   # always exit 0 — soft checkpoint


if __name__ == "__main__":
    main()
