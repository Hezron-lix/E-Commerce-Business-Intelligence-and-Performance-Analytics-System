# src/analytics.py
# Layer 2 — Core Analytics (SQL + Python)
# Runs 5 SQL queries against olist.db, applies Python transforms,
# exports separate CSVs + summary_stats.json per 03_ANALYTICS_SPEC.md Section 6.
#
# CRITICAL: All customer-level grouping uses customer_unique_id, NEVER customer_id.
# customer_id is a per-order surrogate; customer_unique_id is the per-person key.
# Grouping by customer_id would miscount repeat customers as new — see W0-01 in
# docs/known_caveats.md and PROJECT.md Section 6.3.

import sys
sys.stdout.reconfigure(encoding='utf-8')

import os
import json
import pandas as pd
from scipy.stats import ttest_ind
from datetime import datetime

from src.db_utils import get_connection

ROOT_DIR    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SQL_DIR     = os.path.join(ROOT_DIR, "sql")
OUTPUTS_DIR = os.path.join(ROOT_DIR, "outputs")
DB_PATH     = os.path.join(ROOT_DIR, "olist.db")


def _log(msg: str) -> None:
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")


def _read_sql(filename: str) -> str:
    path = os.path.join(SQL_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def _save_csv(df: pd.DataFrame, name: str) -> str:
    os.makedirs(OUTPUTS_DIR, exist_ok=True)
    path = os.path.join(OUTPUTS_DIR, name)
    df.to_csv(path, index=False, encoding="utf-8")
    _log(f"  Saved {name:<45} rows={len(df):,}  cols={list(df.columns)}")
    return path


# ── 1. RFM Segmentation ───────────────────────────────────────────────────────
def label_rfm_segment(row: pd.Series) -> str:
    """
    Exact segment labels from 03_ANALYTICS_SPEC.md Section 1.
    Applied after RFM quintile scoring; result stored in 'segment' column.
    """
    r, f, m = row["r_score"], row["f_score"], row["m_score"]
    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"
    elif r >= 3 and f >= 3:
        return "Loyal Customers"
    elif r >= 4 and f <= 2:
        return "New Customers"
    elif r <= 2 and f >= 3:
        return "At-Risk"
    elif r <= 2 and f <= 2 and m <= 2:
        return "Lost"
    else:
        return "Needs Attention"


def run_rfm(conn) -> pd.DataFrame:
    _log("Running RFM query (customer_unique_id grouping -- NEVER customer_id)...")
    df = pd.read_sql_query(_read_sql("02_rfm.sql"), conn)
    df["segment"] = df.apply(label_rfm_segment, axis=1)
    _log(f"  RFM segments: {df['segment'].value_counts().to_dict()}")
    _save_csv(df, "analytics_output_rfm.csv")
    return df


# ── 2. Cohort Retention ───────────────────────────────────────────────────────
def run_cohort(conn) -> pd.DataFrame:
    _log("Running cohort retention query...")
    df = pd.read_sql_query(_read_sql("03_cohort_retention.sql"), conn)

    # Pivot to cohort_month x month_number matrix per spec
    pivot = df.pivot_table(
        index="cohort_month",
        columns="month_number",
        values="active_customers",
        aggfunc="sum",
    ).fillna(0).astype(int)

    # Convert to retention % by dividing each row by month_number=0 value
    month_0 = pivot.get(0, pd.Series(dtype=float))
    retention_pct = pivot.div(month_0, axis=0).multiply(100).round(1)

    # Save both the raw counts and the retention % matrix
    _save_csv(df, "analytics_output_cohort_raw.csv")
    retention_pct.reset_index(inplace=True)
    _save_csv(retention_pct, "analytics_output_cohort.csv")
    _log(f"  Cohort matrix: {len(retention_pct)} cohorts x {len(retention_pct.columns)-1} months")
    return retention_pct


# ── 3. Delivery vs Review ─────────────────────────────────────────────────────
def run_delivery(conn) -> tuple[pd.DataFrame, dict]:
    _log("Running delivery vs review query + Welch t-test...")
    df = pd.read_sql_query(_read_sql("04_delivery_vs_review.sql"), conn)

    on_time_scores = df[df["is_late"] == 0]["review_score"]
    late_scores    = df[df["is_late"] == 1]["review_score"]

    t_stat, p_value = ttest_ind(
        on_time_scores, late_scores,
        equal_var=False,    # Welch t-test
        nan_policy="omit",
    )

    ttest_results = {
        "on_time_mean":   round(float(on_time_scores.mean()), 4),
        "late_mean":      round(float(late_scores.mean()),    4),
        "t_stat":         round(float(t_stat),                4),
        "p_value":        round(float(p_value),               6),
        "significant":    bool(p_value < 0.05),
        "total_orders":   int(len(df)),
        "late_orders":    int(df["is_late"].sum()),
        "late_pct":       round(float(df["is_late"].mean() * 100), 2),
    }

    _log(f"  On-time mean review: {ttest_results['on_time_mean']}  "
         f"Late mean: {ttest_results['late_mean']}  "
         f"p={ttest_results['p_value']}  "
         f"significant={ttest_results['significant']}")

    _save_csv(df, "analytics_output_delivery.csv")
    return df, ttest_results


# ── 4. Category Trends ────────────────────────────────────────────────────────
def run_category(conn) -> pd.DataFrame:
    _log("Running category revenue trends query...")
    df = pd.read_sql_query(_read_sql("05_category_trends.sql"), conn)
    _log(f"  Categories: {df['category'].nunique()}  Months: {df['month'].nunique()}")
    _save_csv(df, "analytics_output_category.csv")
    return df


# ── 5. Seller Scorecard ★ ────────────────────────────────────────────────────
def run_seller_scorecard(conn) -> pd.DataFrame:
    _log("Running seller scorecard query (HERO differentiator)...")
    df = pd.read_sql_query(_read_sql("06_seller_scorecard.sql"), conn)

    # Performance tier labels per 03_ANALYTICS_SPEC.md Section 5
    # Powers conditional formatting in the Power BI / Dash hero visual
    def assign_tier(row):
        if row["revenue_rank"] <= 20 and row["late_delivery_pct"] < 5:
            return "Top Performer"
        elif row["late_delivery_pct"] > 15 or (
            pd.notna(row["avg_review_score"]) and row["avg_review_score"] < 3.5
        ):
            return "At Risk"
        else:
            return "Standard"

    df["performance_tier"] = df.apply(assign_tier, axis=1)
    tier_counts = df["performance_tier"].value_counts().to_dict()
    _log(f"  Seller tiers: {tier_counts}")
    _log(f"  Total sellers: {len(df):,}  Revenue range: "
         f"R${df['total_revenue'].min():,.0f} - R${df['total_revenue'].max():,.0f}")

    _save_csv(df, "analytics_output_seller.csv")
    return df


# ── 6. summary_stats.json ─────────────────────────────────────────────────────
def build_summary_stats(
    rfm_df:      pd.DataFrame,
    category_df: pd.DataFrame,
    seller_df:   pd.DataFrame,
    ttest:       dict,
    conn,
) -> dict:
    """
    Flat JSON of top-line numbers fed directly into the LLM insight prompt
    in 04_AI_LAYER_SPEC.md Section 2.1. Every key in the prompt template
    must have a matching key here.
    """
    _log("Building summary_stats.json...")

    # Total revenue + orders (from fact table — all delivered orders)
    row = conn.execute("""
        SELECT
            SUM(oi.price + oi.freight_value) AS total_revenue,
            COUNT(DISTINCT o.order_id)       AS total_orders
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        WHERE o.order_status = 'delivered'
    """).fetchone()
    total_revenue, total_orders = float(row[0]), int(row[1])

    # Top category
    cat_totals    = category_df.groupby("category")["revenue"].sum()
    top_category  = cat_totals.idxmax()
    top_cat_pct   = round(cat_totals.max() / cat_totals.sum() * 100, 1)

    # At-risk customer %
    at_risk_count = int((rfm_df["segment"] == "At-Risk").sum())
    at_risk_pct   = round(at_risk_count / len(rfm_df) * 100, 1)

    # Seller tier distribution string
    tier_dist = seller_df["performance_tier"].value_counts().to_dict()
    tier_str  = ", ".join(f"{k}: {v}" for k, v in tier_dist.items())

    stats = {
        "total_revenue":          round(total_revenue, 2),
        "total_orders":           total_orders,
        "top_category":           top_category,
        "top_category_pct":       top_cat_pct,
        "at_risk_pct":            at_risk_pct,
        "late_delivery_pct":      ttest["late_pct"],
        "avg_review_score":       round(
            float(seller_df["avg_review_score"].mean(skipna=True)), 2
        ),
        "on_time_review_avg":     ttest["on_time_mean"],
        "late_review_avg":        ttest["late_mean"],
        "ttest_p_value":          ttest["p_value"],
        "ttest_significant":      ttest["significant"],
        "seller_tier_distribution": tier_str,
        "generated_at":           datetime.now().isoformat(),
    }

    os.makedirs(OUTPUTS_DIR, exist_ok=True)
    out_path = os.path.join(OUTPUTS_DIR, "summary_stats.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)
    _log(f"  Saved summary_stats.json")
    _log(f"  Total Revenue: R${total_revenue:,.2f}  Total Orders: {total_orders:,}")
    _log(f"  Top Category: {top_category} ({top_cat_pct}% of revenue)")
    _log(f"  At-Risk customers: {at_risk_pct}%  Late delivery: {ttest['late_pct']}%")
    return stats


# ── Public entry point ────────────────────────────────────────────────────────
def run() -> None:
    """
    Analytics pipeline per 03_ANALYTICS_SPEC.md Section 6.
    Run order:
      1. RFM         -> analytics_output_rfm.csv
      2. Cohort      -> analytics_output_cohort.csv + analytics_output_cohort_raw.csv
      3. Delivery    -> analytics_output_delivery.csv + ttest_results dict
      4. Category    -> analytics_output_category.csv
      5. Seller      -> analytics_output_seller.csv
      6. Stats       -> summary_stats.json
    """
    _log("=" * 60)
    _log("LAYER 2: Analytics -- Starting")
    _log("=" * 60)

    conn = get_connection(DB_PATH)

    rfm_df      = run_rfm(conn)
    cohort_df   = run_cohort(conn)
    delivery_df, ttest_results = run_delivery(conn)
    category_df = run_category(conn)
    seller_df   = run_seller_scorecard(conn)
    stats       = build_summary_stats(rfm_df, category_df, seller_df, ttest_results, conn)

    conn.close()

    _log("=" * 60)
    _log("Analytics complete -- 6 output files written to outputs/")
    _log("=" * 60)
    return {
        "rfm":      rfm_df,
        "cohort":   cohort_df,
        "delivery": delivery_df,
        "category": category_df,
        "seller":   seller_df,
        "stats":    stats,
        "ttest":    ttest_results,
    }


if __name__ == "__main__":
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    run()
