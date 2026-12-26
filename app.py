"""
app.py
Interactive Streamlit BI Dashboard for the E-Commerce BI & Performance Analytics System.
Reads precomputed analytics artifacts directly from outputs/.
"""

import json
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent
OUTPUTS_DIR = ROOT_DIR / "outputs"

STATS_PATH = OUTPUTS_DIR / "summary_stats.json"
RFM_PATH = OUTPUTS_DIR / "analytics_output_rfm.csv"
CATEGORY_PATH = OUTPUTS_DIR / "analytics_output_category.csv"
DELIVERY_PATH = OUTPUTS_DIR / "analytics_output_delivery.csv"
SELLER_PATH = OUTPUTS_DIR / "analytics_output_seller.csv"
INSIGHTS_PATH = OUTPUTS_DIR / "insights.json"
INSIGHTS_CACHE_PATH = OUTPUTS_DIR / "insights_cache.json"

TIER_ORDER = ["Top Performer", "Standard", "At Risk"]
TIER_COLORS = {
    "Top Performer": "#10B981",
    "Standard": "#2563EB",
    "At Risk": "#EF4444",
}

st.set_page_config(
    page_title="MarketLens — E-Commerce BI & Performance Analytics",
    page_icon="📊",
    layout="wide",
)


@st.cache_data
def load_json(path: Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


@st.cache_data
def load_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


def inject_styles() -> None:
    """Apply subtle executive dark-mode spacing and card polish."""
    st.markdown(
        """
        <style>
        .block-container {
            padding-top: 1.4rem;
            padding-bottom: 1.5rem;
        }
        [data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 10px;
            border-color: rgba(148, 163, 184, 0.22);
            background-color: rgba(30, 41, 59, 0.28);
        }
        [data-testid="stMetricValue"] {
            font-size: 1.6rem;
            font-weight: 700;
        }
        div[role="radiogroup"] {
            gap: 0.5rem;
            padding-bottom: 0.25rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_cards(stats: dict) -> None:
    """Render Executive KPI cards from outputs/summary_stats.json."""
    st.subheader("Executive Summary")
    cols = st.columns(5, gap="small")

    cards = [
        {
            "label": "Total Revenue",
            "value": f"R$ {stats['total_revenue'] / 1e6:,.2f}M",
            "delta": "Cumulative Platform GMV",
            "delta_color": "off",
            "help": f"Exact: R$ {stats['total_revenue']:,.2f}",
        },
        {
            "label": "Delivered Orders",
            "value": f"{stats['total_orders']:,}",
            "delta": f"Top: {stats['top_category']} ({stats['top_category_pct']:.1f}%)",
            "delta_color": "off",
            "help": None,
        },
        {
            "label": "Avg Review Score",
            "value": f"{stats['avg_review_score']:.2f} / 5.0",
            "delta": f"On-Time: {stats['on_time_review_avg']:.2f} vs Late: {stats['late_review_avg']:.2f}",
            "delta_color": "off",
            "help": None,
        },
        {
            "label": "Late Delivery Rate",
            "value": f"{stats['late_delivery_pct']:.2f}%",
            "delta": f"p = {stats['ttest_p_value']:.4f} (Welch t-test)",
            "delta_color": "inverse",
            "help": None,
        },
        {
            "label": "At-Risk Customers",
            "value": f"{stats['at_risk_pct']:.1f}%",
            "delta": stats.get("seller_tier_distribution", ""),
            "delta_color": "off",
            "help": None,
        },
    ]

    for col, card in zip(cols, cards):
        with col:
            with st.container(border=True):
                st.metric(
                    label=card["label"],
                    value=card["value"],
                    delta=card["delta"],
                    delta_color=card["delta_color"],
                    help=card["help"],
                )


def render_rfm_chart(rfm_df: pd.DataFrame) -> None:
    """Render RFM customer segment distribution chart."""
    seg_summary = (
        rfm_df.groupby("segment", as_index=False)
        .agg(
            customers=("customer_unique_id", "count"),
            avg_monetary=("monetary", "mean"),
        )
        .sort_values("customers", ascending=True)
    )
    total_customers = seg_summary["customers"].sum()
    seg_summary["pct"] = (seg_summary["customers"] / total_customers) * 100

    fig, ax = plt.subplots(figsize=(6.5, 4.2), dpi=150)
    colors = ["#EF4444" if s in ("At-Risk", "Lost") else "#10B981" if s == "Champions" else "#2563EB" for s in seg_summary["segment"]]
    bars = ax.barh(seg_summary["segment"], seg_summary["customers"], color=colors, height=0.6)

    for bar, (_, row) in zip(bars, seg_summary.iterrows()):
        ax.text(
            bar.get_width() + total_customers * 0.01,
            bar.get_y() + bar.get_height() / 2,
            f"{int(row['customers']):,} ({row['pct']:.1f}%)",
            va="center",
            fontsize=8.5,
            color="#1E293B",
        )

    ax.set_xlim(0, seg_summary["customers"].max() * 1.32)
    ax.set_title(f"RFM Customer Segmentation ({total_customers:,} Delivered Buyers)", fontsize=11, fontweight="bold", pad=10)
    ax.set_xlabel("Unique Customers")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    fig.tight_layout()
    st.pyplot(fig, width="stretch")
    plt.close(fig)


def render_delivery_chart(delivery_df: pd.DataFrame, stats: dict) -> None:
    """Render on-time vs late delivery review score gap chart."""
    grouped = (
        delivery_df.groupby("is_late", as_index=False)
        .agg(
            orders=("order_id", "count"),
            avg_review=("review_score", "mean"),
        )
        .sort_values("is_late")
    )
    grouped["label"] = grouped["is_late"].map({0: "On-Time Delivery", 1: "Late Delivery"})

    fig, ax = plt.subplots(figsize=(5.5, 4.2), dpi=150)
    colors = ["#10B981" if v == 0 else "#EF4444" for v in grouped["is_late"]]
    bars = ax.bar(grouped["label"], grouped["avg_review"], color=colors, width=0.48)

    for bar, (_, row) in zip(bars, grouped.iterrows()):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.08,
            f"{row['avg_review']:.2f} / 5.0\n({int(row['orders']):,} orders)",
            ha="center",
            va="bottom",
            fontsize=8.5,
            fontweight="bold",
            color="#1E293B",
        )

    gap = stats["on_time_review_avg"] - stats["late_review_avg"]
    ax.set_ylim(0, 5.2)
    ax.set_ylabel("Average Review Score (1–5)")
    ax.set_title(f"Delivery Impact on Reviews (-{gap:.2f} pts, p={stats['ttest_p_value']:.4f})", fontsize=11, fontweight="bold", pad=10)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    fig.tight_layout()
    st.pyplot(fig, width="stretch")
    plt.close(fig)


def render_category_charts(category_df: pd.DataFrame) -> None:
    """Render top product categories by revenue and monthly revenue trend."""
    top_n = st.slider("Top Categories to Display", min_value=5, max_value=20, value=10, step=1)
    cat_totals = (
        category_df.groupby("category", as_index=False)
        .agg(revenue=("revenue", "sum"), orders=("order_count", "sum"))
        .sort_values("revenue", ascending=False)
    )
    top_cats = cat_totals.head(top_n).sort_values("revenue", ascending=True)

    col_left, col_right = st.columns(2)
    with col_left:
        fig, ax = plt.subplots(figsize=(6.5, 4.4), dpi=150)
        bars = ax.barh(top_cats["category"], top_cats["revenue"] / 1e6, color="#2563EB", height=0.62)
        max_rev = (top_cats["revenue"] / 1e6).max()
        for bar, (_, row) in zip(bars, top_cats.iterrows()):
            ax.text(
                bar.get_width() + max_rev * 0.015,
                bar.get_y() + bar.get_height() / 2,
                f"R$ {row['revenue'] / 1e6:.2f}M",
                va="center",
                fontsize=8,
                color="#1E293B",
            )
        ax.set_xlim(0, max_rev * 1.25)
        ax.set_title(f"Top {top_n} Categories by Revenue", fontsize=11, fontweight="bold", pad=10)
        ax.set_xlabel("Revenue (R$ Millions)")
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="x", linestyle="--", alpha=0.4)
        fig.tight_layout()
        st.pyplot(fig, width="stretch")
        plt.close(fig)

    with col_right:
        top5_names = cat_totals.head(5)["category"].tolist()
        trend_df = category_df[category_df["category"].isin(top5_names)].copy()
        trend_df["month"] = pd.to_datetime(trend_df["month"])
        pivot = (
            trend_df.pivot_table(index="month", columns="category", values="revenue", aggfunc="sum")
            .sort_index()
        )

        fig, ax = plt.subplots(figsize=(6.5, 4.4), dpi=150)
        for col in pivot.columns:
            ax.plot(pivot.index, pivot[col] / 1e3, marker="o", markersize=3, linewidth=1.8, label=col)
        ax.set_title("Monthly Revenue Trend (Top 5 Categories)", fontsize=11, fontweight="bold", pad=10)
        ax.set_ylabel("Revenue (R$ Thousands)")
        ax.legend(fontsize=7.5, frameon=False, loc="upper left")
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(True, linestyle="--", alpha=0.4)
        fig.autofmt_xdate(rotation=30)
        fig.tight_layout()
        st.pyplot(fig, width="stretch")
        plt.close(fig)


def render_seller_scorecard(seller_df: pd.DataFrame) -> None:
    """Render interactive Seller Scorecard table with tier filtering."""
    st.subheader("Interactive Seller Scorecard")

    filter_col1, filter_col2, filter_col3 = st.columns([2, 1.5, 1.5])
    with filter_col1:
        selected_tiers = st.multiselect(
            "Filter by Performance Tier",
            options=TIER_ORDER,
            default=TIER_ORDER,
        )
    with filter_col2:
        states = sorted(seller_df["seller_state"].dropna().unique().tolist())
        selected_states = st.multiselect("Filter by State (optional)", options=states, default=[])
    with filter_col3:
        sort_by = st.selectbox(
            "Sort By",
            options=["revenue_rank", "total_revenue", "late_delivery_pct", "avg_review_score", "total_orders"],
            index=0,
        )

    filtered = seller_df[seller_df["performance_tier"].isin(selected_tiers)].copy()
    if selected_states:
        filtered = filtered[filtered["seller_state"].isin(selected_states)]

    ascending = sort_by == "revenue_rank"
    filtered = filtered.sort_values(sort_by, ascending=ascending)

    m1, m2, m3 = st.columns(3)
    m1.metric("Matching Sellers", f"{len(filtered):,}")
    m2.metric("Filtered Revenue", f"R$ {filtered['total_revenue'].sum() / 1e6:,.2f}M")
    avg_late = filtered["late_delivery_pct"].mean() if len(filtered) else 0.0
    m3.metric("Mean Late Delivery %", f"{avg_late:.2f}%")

    display_df = filtered[
        [
            "revenue_rank",
            "seller_id",
            "seller_state",
            "performance_tier",
            "total_orders",
            "total_revenue",
            "late_delivery_pct",
            "avg_review_score",
        ]
    ].copy()

    st.dataframe(
        display_df,
        width="stretch",
        hide_index=True,
        column_config={
            "revenue_rank": st.column_config.NumberColumn("Rank", format="%d"),
            "seller_id": st.column_config.TextColumn("Seller ID"),
            "seller_state": st.column_config.TextColumn("State"),
            "performance_tier": st.column_config.TextColumn("Tier"),
            "total_orders": st.column_config.NumberColumn("Orders", format="%d"),
            "total_revenue": st.column_config.NumberColumn("Revenue (R$)", format="R$ %.2f"),
            "late_delivery_pct": st.column_config.NumberColumn("Late %", format="%.2f%%"),
            "avg_review_score": st.column_config.NumberColumn("Avg Review", format="%.2f"),
        },
    )


def _clean_insights_text(text: str) -> str:
    """Strip any [⚠️ INSIGHTS UNAVAILABLE ...] fallback prefix from stored insights."""
    stripped = text.lstrip()
    if stripped.startswith("[⚠️ INSIGHTS UNAVAILABLE") or stripped.startswith("[\u26a0\ufe0f INSIGHTS UNAVAILABLE"):
        parts = stripped.split("\n\n", 1)
        return parts[1].strip() if len(parts) > 1 else ""
    return stripped


def _parse_insights(text: str) -> list[dict[str, str]]:
    """Parse Observation / Insight / Recommendation blocks into structured findings."""
    findings: list[dict[str, str]] = []
    current: dict[str, str] = {}
    last_key: str | None = None

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue

        matched = False
        for prefix, field in (
            ("Observation:", "observation"),
            ("Insight:", "insight"),
            ("Recommendation:", "recommendation"),
        ):
            if line.startswith(prefix):
                if field == "observation" and current:
                    findings.append(current)
                    current = {}
                current[field] = line[len(prefix):].strip()
                last_key = field
                matched = True
                break

        if not matched and last_key and current:
            current[last_key] = f"{current[last_key]} {line}".strip()

    if current:
        findings.append(current)
    return findings


def _format_timestamp(ts: str) -> str:
    """Format an ISO timestamp into a human-readable date/time string."""
    try:
        dt = datetime.fromisoformat(ts)
        return f"{dt.strftime('%b')} {dt.day}, {dt.year} at {dt.strftime('%I:%M %p').lstrip('0')}"
    except (ValueError, TypeError):
        return ts or "unknown"


def render_insights_panel(insights_data: dict) -> None:
    """Render AI Executive Insights as structured cards with on-demand live generation."""
    st.subheader("AI Executive Insights")

    if st.button("Generate Live Insights", type="primary"):
        with st.spinner("Generating live insights..."):
            try:
                from src.insights import run as run_live_insights

                fresh = run_live_insights(allow_fallback=False)
                load_json.clear()
                insights_data = fresh
                st.success("Live insights generated.")
            except Exception as e:
                st.error(f"Live insight generation failed: {e}")
                return

    text = _clean_insights_text(insights_data.get("insights", ""))
    if not text:
        st.info("No insights available yet. Click **Generate Live Insights** above.")
        return

    findings = _parse_insights(text)
    if not findings:
        with st.container(border=True):
            st.markdown(text)
        return

    for idx, finding in enumerate(findings, start=1):
        with st.container(border=True):
            st.markdown(f"**Finding {idx}**")
            if finding.get("observation"):
                st.markdown(f"- **Key Finding:** {finding['observation']}")
            if finding.get("insight"):
                st.markdown(f"- **Why It Matters:** {finding['insight']}")
            if finding.get("recommendation"):
                st.markdown(f"- **Recommended Action:** {finding['recommendation']}")


def main() -> None:
    inject_styles()
    st.title("MarketLens")
    st.caption("E-Commerce BI & Performance Analytics")
    st.divider()

    required = [STATS_PATH, RFM_PATH, CATEGORY_PATH, DELIVERY_PATH, SELLER_PATH, INSIGHTS_PATH]
    missing = [str(p.relative_to(ROOT_DIR)) for p in required if not p.exists()]
    if missing:
        st.error(f"Missing required output files: {', '.join(missing)}. Run `python -m src.main` first.")
        st.stop()

    stats = load_json(STATS_PATH)
    rfm_df = load_csv(RFM_PATH)
    category_df = load_csv(CATEGORY_PATH)
    delivery_df = load_csv(DELIVERY_PATH)
    seller_df = load_csv(SELLER_PATH)
    insights_data = load_json(INSIGHTS_PATH)

    render_kpi_cards(stats)
    st.divider()

    tab_options = ["Segments & Delivery", "Seller Scorecard", "Category Trends", "AI Insights"]
    if "active_tab" not in st.session_state:
        st.session_state["active_tab"] = tab_options[0]

    active_tab = st.radio(
        "Dashboard View",
        options=tab_options,
        horizontal=True,
        key="active_tab",
        label_visibility="collapsed",
    )

    if active_tab == "Segments & Delivery":
        left, right = st.columns(2)
        with left:
            render_rfm_chart(rfm_df)
        with right:
            render_delivery_chart(delivery_df, stats)
    elif active_tab == "Seller Scorecard":
        render_seller_scorecard(seller_df)
    elif active_tab == "Category Trends":
        render_category_charts(category_df)
    elif active_tab == "AI Insights":
        render_insights_panel(insights_data)

    footer_parts = [f"Analytics: {_format_timestamp(stats.get('generated_at', ''))}"]
    if INSIGHTS_CACHE_PATH.exists():
        cache_ts = load_json(INSIGHTS_CACHE_PATH).get("timestamp", "")
        if cache_ts:
            footer_parts.append(f"AI Insights: {_format_timestamp(cache_ts)}")
    st.caption(" • ".join(footer_parts))


if __name__ == "__main__":
    main()
