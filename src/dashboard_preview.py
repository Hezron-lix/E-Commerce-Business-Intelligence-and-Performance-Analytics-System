"""
src/dashboard_preview.py
Generates high-resolution, presentation-ready dashboard visuals for pitch decks.
Visuals created:
  1. Executive Summary KPI Cards (2x2 grid)
  2. Seller Scorecard Chart (Top 10 sellers color-coded by tier)
  3. RFM Customer Segmentation (Donut chart with percentages)
  4. Delivery Impact vs Review Score (Bar chart with statistical significance)
  5. Category Revenue Trends (Monthly time-series for top categories)
  6. Master Dashboard Mockup (Unified 2x3 dashboard layout)

All figures are saved to outputs/dashboard_preview/
"""

import os
import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import matplotlib.dates as mdates
from datetime import datetime

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUTS_DIR = os.path.join(ROOT_DIR, "outputs")
PREVIEW_DIR = os.path.join(OUTPUTS_DIR, "dashboard_preview")

STATS_JSON = os.path.join(OUTPUTS_DIR, "summary_stats.json")
SELLER_CSV = os.path.join(OUTPUTS_DIR, "analytics_output_seller.csv")
RFM_CSV = os.path.join(OUTPUTS_DIR, "analytics_output_rfm.csv")
CATEGORY_CSV = os.path.join(OUTPUTS_DIR, "analytics_output_category.csv")
DELIVERY_CSV = os.path.join(OUTPUTS_DIR, "analytics_output_delivery.csv")

# Professional enterprise color palette
PRIMARY_BLUE = "#1E3A8A"    # Dark navy
ACCENT_BLUE = "#2563EB"     # Royal blue
SKY_BLUE = "#0EA5E9"        # Cyan/Sky
SLATE_GRAY = "#64748B"      # Muted text
LIGHT_BG = "#F8FAFC"        # Background
CARD_BG = "#FFFFFF"         # Card fill
BORDER_COLOR = "#E2E8F0"    # Subtle borders
SUCCESS_GREEN = "#10B981"   # Top Performer / On-Time
WARNING_AMBER = "#F59E0B"   # Standard / Needs Attention
DANGER_RED = "#EF4444"      # At-Risk / Late

def set_style():
    """Sets a clean, modern aesthetic for matplotlib."""
    plt.rcParams["font.sans-serif"] = ["Segoe UI", "DejaVu Sans", "Helvetica", "Arial", "sans-serif"]
    plt.rcParams["axes.edgecolor"] = BORDER_COLOR
    plt.rcParams["axes.linewidth"] = 0.8
    plt.rcParams["grid.color"] = "#F1F5F9"
    plt.rcParams["grid.linestyle"] = "--"
    plt.rcParams["grid.alpha"] = 0.7
    plt.rcParams["figure.facecolor"] = "#FFFFFF"

def load_data():
    """Loads and returns the analytical data outputs."""
    with open(STATS_JSON, "r", encoding="utf-8") as f:
        stats = json.load(f)
    seller_df = pd.read_csv(SELLER_CSV)
    rfm_df = pd.read_csv(RFM_CSV)
    category_df = pd.read_csv(CATEGORY_CSV)
    return stats, seller_df, rfm_df, category_df

# ── 1. Executive Summary KPI Cards ──────────────────────────────────────────
def plot_kpi_cards(stats, save_path=None, ax=None):
    is_standalone = ax is None
    if is_standalone:
        fig, ax = plt.subplots(figsize=(10, 7), dpi=300)
    else:
        fig = ax.figure

    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")

    cards = [
        {
            "title": "TOTAL REVENUE",
            "value": f"R$ {stats['total_revenue']/1e6:.2f}M",
            "sub": "Cumulative Platform GMV",
            "note": "96,478 Total Orders",
            "color": ACCENT_BLUE,
            "x": 0.2, "y": 5.2, "w": 4.6, "h": 4.4
        },
        {
            "title": "TOTAL DELIVERIES",
            "value": f"{stats['total_orders']:,}",
            "sub": "Delivered Customer Orders",
            "note": "93,358 Unique Buyers",
            "color": SKY_BLUE,
            "x": 5.2, "y": 5.2, "w": 4.6, "h": 4.4
        },
        {
            "title": "AVG REVIEW SCORE",
            "value": f"{stats['avg_review_score']:.2f} / 5.0",
            "sub": "Overall Customer Satisfaction",
            "note": f"On-time: {stats['on_time_review_avg']:.2f} vs Late: {stats['late_review_avg']:.2f}",
            "color": SUCCESS_GREEN,
            "x": 0.2, "y": 0.4, "w": 4.6, "h": 4.4
        },
        {
            "title": "LATE DELIVERY RATE",
            "value": f"{stats['late_delivery_pct']:.2f}%",
            "sub": "Logistics Failure Rate",
            "note": "-1.72 Review Impact (p < 0.0001)",
            "color": DANGER_RED,
            "x": 5.2, "y": 0.4, "w": 4.6, "h": 4.4
        }
    ]

    for c in cards:
        # Card Background Box
        rect = patches.FancyBboxPatch(
            (c["x"], c["y"]), c["w"], c["h"],
            boxstyle="round,pad=0.15,rounding_size=0.35",
            facecolor="#FFFFFF",
            edgecolor=BORDER_COLOR,
            linewidth=1.2,
            zorder=1
        )
        ax.add_patch(rect)

        # Top Accent Strip
        strip = patches.FancyBboxPatch(
            (c["x"], c["y"] + c["h"] - 0.35), c["w"], 0.35,
            boxstyle="round,pad=0.05,rounding_size=0.15",
            facecolor=c["color"],
            edgecolor="none",
            zorder=2
        )
        ax.add_patch(strip)

        # Text labels
        ax.text(c["x"] + 0.35, c["y"] + c["h"] - 0.85, c["title"],
                fontsize=11, fontweight="bold", color=SLATE_GRAY, zorder=3)
        ax.text(c["x"] + 0.35, c["y"] + c["h"] - 2.15, c["value"],
                fontsize=24, fontweight="heavy", color="#0F172A", zorder=3)
        ax.text(c["x"] + 0.35, c["y"] + c["h"] - 2.95, c["sub"],
                fontsize=10.5, fontweight="medium", color="#334155", zorder=3)
        ax.text(c["x"] + 0.35, c["y"] + c["h"] - 3.75, c["note"],
                fontsize=9.5, fontweight="bold", color=c["color"], zorder=3)

    if is_standalone:
        ax.set_title("Executive KPI Scorecard", fontsize=15, fontweight="bold", color=PRIMARY_BLUE, pad=15)
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches="tight")
        plt.close(fig)

# ── 2. Seller Scorecard Chart ───────────────────────────────────────────────
def plot_seller_scorecard(seller_df, save_path=None, ax=None):
    is_standalone = ax is None
    if is_standalone:
        fig, ax = plt.subplots(figsize=(10, 6.5), dpi=300)
    else:
        fig = ax.figure

    top10 = seller_df.head(10).copy()
    # Reverse so top seller is at the top of the horizontal bar chart
    top10 = top10.iloc[::-1].reset_index(drop=True)

    tier_colors = {
        "Top Performer": SUCCESS_GREEN,
        "Standard": WARNING_AMBER,
        "At Risk": DANGER_RED
    }
    bar_colors = [tier_colors.get(tier, ACCENT_BLUE) for tier in top10["performance_tier"]]

    seller_labels = [f"#{rank} (..{sid[-4:]}) - {st}" for rank, sid, st in zip(top10["revenue_rank"], top10["seller_id"], top10["seller_state"])]
    y_pos = np.arange(len(top10))

    bars = ax.barh(y_pos, top10["total_revenue"] / 1000, color=bar_colors, height=0.62, edgecolor="none", zorder=3)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(seller_labels, fontsize=10, fontweight="bold", color="#1E293B")
    ax.set_xlabel("Revenue (in Thousands R$)", fontsize=11, fontweight="bold", color="#334155", labelpad=8)
    ax.xaxis.grid(True, linestyle="--", alpha=0.5, color=BORDER_COLOR)
    ax.set_axisbelow(True)

    # Value annotations on bars
    for bar, rev, late, rating in zip(bars, top10["total_revenue"] / 1000, top10["late_delivery_pct"], top10["avg_review_score"]):
        ax.text(rev + 3, bar.get_y() + bar.get_height() / 2,
                f"R${rev:,.1f}k  |  {rating:.2f}/5.0  ({late:.1f}% late)",
                va="center", ha="left", fontsize=9, fontweight="semibold", color="#0F172A")

    ax.set_xlim(0, max(top10["total_revenue"] / 1000) * 1.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(BORDER_COLOR)
    ax.spines["bottom"].set_color(BORDER_COLOR)

    # Legend for tiers
    legend_elements = [
        patches.Patch(facecolor=SUCCESS_GREEN, label="Top Performer (50 Sellers)"),
        patches.Patch(facecolor=WARNING_AMBER, label="Standard Tier (2,309 Sellers)"),
        patches.Patch(facecolor=DANGER_RED, label="At-Risk Tier (611 Sellers)")
    ]
    ax.legend(handles=legend_elements, loc="lower right", frameon=True, facecolor="#FFFFFF", edgecolor=BORDER_COLOR, fontsize=8.5)
    ax.set_title("Top 10 Sellers: Revenue & Performance Tiers", fontsize=13, fontweight="bold", color=PRIMARY_BLUE, pad=12)

    if is_standalone:
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches="tight")
        plt.close(fig)

# ── 3. RFM Customer Segmentation (Donut Chart) ──────────────────────────────
def plot_rfm_donut(rfm_df, save_path=None, ax=None):
    is_standalone = ax is None
    if is_standalone:
        fig, ax = plt.subplots(figsize=(8.5, 6.5), dpi=300)
    else:
        fig = ax.figure

    segment_counts = rfm_df["segment"].value_counts()
    desired_order = ["At-Risk", "Loyal Customers", "Lost", "Champions", "New Customers", "Needs Attention"]
    ordered_counts = segment_counts.reindex(desired_order).dropna()

    segment_colors = {
        "At-Risk": DANGER_RED,
        "Loyal Customers": ACCENT_BLUE,
        "Lost": "#94A3B8",
        "Champions": SUCCESS_GREEN,
        "New Customers": SKY_BLUE,
        "Needs Attention": WARNING_AMBER
    }
    colors = [segment_colors[seg] for seg in ordered_counts.index]

    wedges, texts, autotexts = ax.pie(
        ordered_counts,
        labels=ordered_counts.index,
        autopct="%1.1f%%",
        startangle=140,
        pctdistance=0.78,
        colors=colors,
        wedgeprops=dict(width=0.42, edgecolor="#FFFFFF", linewidth=2.5),
        textprops=dict(fontsize=9.5, fontweight="bold", color="#1E293B")
    )

    for autotext in autotexts:
        autotext.set_color("#FFFFFF")
        autotext.set_fontweight("heavy")
        autotext.set_fontsize(9.5)

    # Center label inside donut
    ax.text(0, 0.08, f"{len(rfm_df):,}", ha="center", va="center", fontsize=16, fontweight="heavy", color="#0F172A")
    ax.text(0, -0.12, "Total Customers\n(Delivered)", ha="center", va="center", fontsize=9, fontweight="bold", color=SLATE_GRAY)

    ax.set_title("Customer Segmentation (RFM Distribution)", fontsize=13, fontweight="bold", color=PRIMARY_BLUE, pad=12)

    if is_standalone:
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches="tight")
        plt.close(fig)

# ── 4. Delivery Impact vs Review Score ───────────────────────────────────────
def plot_delivery_vs_review(stats, save_path=None, ax=None):
    is_standalone = ax is None
    if is_standalone:
        fig, ax = plt.subplots(figsize=(8.5, 6.5), dpi=300)
    else:
        fig = ax.figure

    categories = ["On-Time Delivery\n(92.01% of orders)", "Late Delivery\n(7.99% of orders)"]
    scores = [stats["on_time_review_avg"], stats["late_review_avg"]]
    colors = [SUCCESS_GREEN, DANGER_RED]

    bars = ax.bar(categories, scores, color=colors, width=0.52, edgecolor="none", zorder=3)

    ax.set_ylim(0, 5.2)
    ax.set_ylabel("Average Review Rating (1 - 5 Stars)", fontsize=11, fontweight="bold", color="#334155", labelpad=8)
    ax.yaxis.grid(True, linestyle="--", alpha=0.5, color=BORDER_COLOR)
    ax.set_axisbelow(True)

    # Benchmark overall line
    ax.axhline(stats["avg_review_score"], color=SLATE_GRAY, linestyle=":", linewidth=1.5, label=f"Platform Avg: {stats['avg_review_score']:.2f} / 5.0")

    # Score value labels
    for bar, score in zip(bars, scores):
        ax.text(bar.get_x() + bar.get_width() / 2, score + 0.12,
                f"{score:.2f}", ha="center", va="bottom",
                fontsize=15, fontweight="heavy", color="#0F172A")

    # Significant drop bracket / annotation
    drop_pct = ((stats['on_time_review_avg'] - stats['late_review_avg']) / stats['on_time_review_avg']) * 100
    ax.annotate(
        f"-1.72 Stars Drop (-{drop_pct:.1f}%)\nWelch t-test: p < 0.0001 (Statistically Significant)",
        xy=(0.95, scores[1] + 0.35), xytext=(0.50, 3.85),
        arrowprops=dict(arrowstyle="->", color="#DC2626", lw=1.8, connectionstyle="arc3,rad=-0.15"),
        bbox=dict(boxstyle="round,pad=0.4", facecolor="#FEF2F2", edgecolor="#F87171", lw=1.2),
        fontsize=9.5, fontweight="bold", color="#991B1B", ha="center"
    )

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(BORDER_COLOR)
    ax.spines["bottom"].set_color(BORDER_COLOR)
    ax.legend(loc="upper right", frameon=True, facecolor="#FFFFFF", edgecolor=BORDER_COLOR, fontsize=9)
    ax.set_title("Fulfillment Speed vs Customer Review Score", fontsize=13, fontweight="bold", color=PRIMARY_BLUE, pad=12)

    if is_standalone:
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches="tight")
        plt.close(fig)

# ── 5. Category Revenue Trends ───────────────────────────────────────────────
def plot_category_trends(category_df, save_path=None, ax=None):
    is_standalone = ax is None
    if is_standalone:
        fig, ax = plt.subplots(figsize=(10.5, 6.5), dpi=300)
    else:
        fig = ax.figure

    top5_cats = category_df.groupby("category")["revenue"].sum().nlargest(5).index.tolist()
    filtered = category_df[category_df["category"].isin(top5_cats)].copy()
    filtered["month"] = pd.to_datetime(filtered["month"])

    # Focus on standard period (2017-01 to 2018-08)
    filtered = filtered[(filtered["month"] >= "2017-01-01") & (filtered["month"] <= "2018-08-31")]

    palette = {
        "health_beauty": "#2563EB",
        "watches_gifts": "#7C3AED",
        "bed_bath_table": "#0D9488",
        "sports_leisure": "#F59E0B",
        "computers_accessories": "#EC4899"
    }
    pretty_names = {
        "health_beauty": "Health & Beauty (Top: 9.3%)",
        "watches_gifts": "Watches & Gifts",
        "bed_bath_table": "Bed, Bath & Table",
        "sports_leisure": "Sports & Leisure",
        "computers_accessories": "Computers & Accessories"
    }

    for cat in top5_cats:
        cat_data = filtered[filtered["category"] == cat].sort_values("month")
        ax.plot(
            cat_data["month"],
            cat_data["revenue"] / 1000,
            marker="o",
            markersize=4.5,
            linewidth=2.2,
            label=pretty_names.get(cat, cat),
            color=palette.get(cat, "#334155"),
            zorder=3
        )

    ax.set_ylabel("Monthly Revenue (R$ Thousands)", fontsize=11, fontweight="bold", color="#334155", labelpad=8)
    ax.grid(True, linestyle="--", alpha=0.5, color=BORDER_COLOR)
    ax.set_axisbelow(True)

    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
    plt.setp(ax.get_xticklabels(), rotation=0, fontsize=9.5, fontweight="bold", color="#1E293B")

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(BORDER_COLOR)
    ax.spines["bottom"].set_color(BORDER_COLOR)

    ax.legend(loc="upper left", frameon=True, facecolor="#FFFFFF", edgecolor=BORDER_COLOR, fontsize=8.5)
    ax.set_title("Monthly Revenue Trajectory: Top 5 Categories", fontsize=13, fontweight="bold", color=PRIMARY_BLUE, pad=12)

    if is_standalone:
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches="tight")
        plt.close(fig)

# ── 6. Master Dashboard Mockup (2x3 Grid) ────────────────────────────────────
def generate_master_dashboard_mock(stats, seller_df, rfm_df, category_df, save_path):
    fig = plt.figure(figsize=(20, 12), dpi=250, facecolor=LIGHT_BG)
    gs = fig.add_gridspec(2, 3, hspace=0.32, wspace=0.22, top=0.88, bottom=0.06, left=0.04, right=0.96)

    # Master Dashboard Header Banner
    header_ax = fig.add_axes([0.04, 0.90, 0.92, 0.08])
    header_ax.axis("off")
    header_rect = patches.FancyBboxPatch(
        (0, 0), 1, 1,
        boxstyle="round,pad=0.02,rounding_size=0.15",
        facecolor="#FFFFFF",
        edgecolor=BORDER_COLOR,
        linewidth=1.2,
        transform=header_ax.transAxes,
        zorder=1
    )
    header_ax.add_patch(header_rect)

    header_ax.text(0.02, 0.65, "E-COMMERCE BUSINESS INTELLIGENCE & PERFORMANCE ANALYTICS",
                   fontsize=16, fontweight="heavy", color=PRIMARY_BLUE, transform=header_ax.transAxes)
    header_ax.text(0.02, 0.24, "Executive Operational Command Center  |  Automated Pipeline Outputs  |  Dataset: Olist Brazilian E-Commerce",
                   fontsize=10.5, fontweight="semibold", color=SLATE_GRAY, transform=header_ax.transAxes)

    # Clean Pill Badges using text bbox
    badges = [
        ("Database: SQLite", SUCCESS_GREEN, 0.70),
        ("Status: Production Live", ACCENT_BLUE, 0.81),
        ("AI Layer: Gemini Ready", "#7C3AED", 0.92)
    ]
    for text, color, x_pos in badges:
        header_ax.text(
            x_pos, 0.50, text,
            ha="center", va="center", fontsize=9, fontweight="bold", color=color,
            bbox=dict(boxstyle="round,pad=0.45", facecolor="#F8FAFC", edgecolor=color, linewidth=1.2),
            transform=header_ax.transAxes, zorder=3
        )

    # 1. Row 0, Col 0: KPI Cards
    ax1 = fig.add_subplot(gs[0, 0])
    plot_kpi_cards(stats, ax=ax1)

    # 2. Row 0, Col 1: Delivery vs Review
    ax2 = fig.add_subplot(gs[0, 1])
    plot_delivery_vs_review(stats, ax=ax2)

    # 3. Row 0, Col 2: RFM Donut
    ax3 = fig.add_subplot(gs[0, 2])
    plot_rfm_donut(rfm_df, ax=ax3)

    # 4. Row 1, Col 0: Category Revenue Trends
    ax4 = fig.add_subplot(gs[1, 0])
    plot_category_trends(category_df, ax=ax4)

    # 5. Row 1, Col 1: Seller Scorecard
    ax5 = fig.add_subplot(gs[1, 1])
    plot_seller_scorecard(seller_df, ax=ax5)

    # 6. Row 1, Col 2: AI Executive Insights Briefing Box
    ax6 = fig.add_subplot(gs[1, 2])
    ax6.axis("off")
    insight_rect = patches.FancyBboxPatch(
        (0, 0), 1, 1,
        boxstyle="round,pad=0.03,rounding_size=0.08",
        facecolor="#FFFFFF",
        edgecolor=BORDER_COLOR,
        linewidth=1.2,
        transform=ax6.transAxes,
        zorder=1
    )
    ax6.add_patch(insight_rect)

    # Top accent on AI card
    ai_strip = patches.FancyBboxPatch(
        (0, 0.94), 1, 0.06,
        boxstyle="round,pad=0.01,rounding_size=0.03",
        facecolor="#7C3AED",
        edgecolor="none",
        transform=ax6.transAxes,
        zorder=2
    )
    ax6.add_patch(ai_strip)

    ax6.text(0.06, 0.87, "AI STRATEGIC DECISION SUPPORT", fontsize=12, fontweight="heavy", color="#7C3AED", transform=ax6.transAxes)
    ax6.text(0.06, 0.81, "Automated Gemini Executive Briefing (3-Tier Fallback)", fontsize=9, fontweight="semibold", color=SLATE_GRAY, transform=ax6.transAxes)

    insights_formatted = [
        ("1. LOGISTICS IMPACT (HIGH PRIORITY)", DANGER_RED,
         "• Observation: Late deliveries drop ratings from 4.29 to 2.57 (p<0.0001).\n"
         "• Action: Trigger automated SLA alerts for sellers exceeding 10% late dispatches."),
        
        ("2. SELLER RISK CONCENTRATION", WARNING_AMBER,
         "• Observation: 611 of 2,970 sellers are At-Risk (late delivery > 15% or score < 3.0).\n"
         "• Action: Initiate seller operational reviews before ratings erode customer trust."),
        
        ("3. CUSTOMER CHURN & RETENTION", ACCENT_BLUE,
         "• Observation: 23.5% of buyers (21,951) are At-Risk with month-1 retention < 0.5%.\n"
         "• Action: Deploy automated win-back campaigns prioritizing high-spend dormant buyers.")
    ]

    y_cursor = 0.69
    for section_title, title_color, body in insights_formatted:
        ax6.text(0.06, y_cursor, section_title, fontsize=9.5, fontweight="heavy", color=title_color, transform=ax6.transAxes)
        ax6.text(0.06, y_cursor - 0.11, body, fontsize=8.8, fontweight="medium", color="#1E293B", linespacing=1.35, transform=ax6.transAxes)
        y_cursor -= 0.22

    plt.savefig(save_path, dpi=250, bbox_inches="tight")
    plt.close(fig)

def main():
    set_style()
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    stats, seller_df, rfm_df, category_df = load_data()

    print("Generating individual high-resolution chart PNGs...")
    
    p1 = os.path.join(PREVIEW_DIR, "01_executive_kpi_cards.png")
    plot_kpi_cards(stats, save_path=p1)
    print(f" -> Saved {p1}")

    p2 = os.path.join(PREVIEW_DIR, "02_seller_scorecard.png")
    plot_seller_scorecard(seller_df, save_path=p2)
    print(f" -> Saved {p2}")

    p3 = os.path.join(PREVIEW_DIR, "03_rfm_distribution.png")
    plot_rfm_donut(rfm_df, save_path=p3)
    print(f" -> Saved {p3}")

    p4 = os.path.join(PREVIEW_DIR, "04_delivery_vs_review.png")
    plot_delivery_vs_review(stats, save_path=p4)
    print(f" -> Saved {p4}")

    p5 = os.path.join(PREVIEW_DIR, "05_category_revenue_trends.png")
    plot_category_trends(category_df, save_path=p5)
    print(f" -> Saved {p5}")

    p6 = os.path.join(PREVIEW_DIR, "dashboard_mockup.png")
    print("Generating unified 2x3 dashboard mockup PNG...")
    generate_master_dashboard_mock(stats, seller_df, rfm_df, category_df, save_path=p6)
    print(f" -> Saved {p6}")

    print("\nAll 6 dashboard preview visuals successfully created in outputs/dashboard_preview/!")

if __name__ == "__main__":
    main()
