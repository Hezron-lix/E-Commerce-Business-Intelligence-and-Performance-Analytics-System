import os
import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.backends.backend_pdf import PdfPages
from datetime import datetime

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUTS_DIR = os.path.join(ROOT_DIR, "outputs")
REPORT_PATH = os.path.join(OUTPUTS_DIR, "dashboard_report.pdf")

# Data files
STATS_JSON = os.path.join(OUTPUTS_DIR, "summary_stats.json")
RFM_CSV = os.path.join(OUTPUTS_DIR, "analytics_output_rfm.csv")
SELLER_CSV = os.path.join(OUTPUTS_DIR, "analytics_output_seller.csv")
COHORT_CSV = os.path.join(OUTPUTS_DIR, "analytics_output_cohort.csv")
ML_METRICS_JSON = os.path.join(OUTPUTS_DIR, "ml_feature_importance.json")

def _log(msg: str) -> None:
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")

def generate_pdf_dashboard():
    _log("=" * 60)
    _log("LAYER 4: Generating PDF Dashboard -- Starting")
    _log("=" * 60)

    if not all(os.path.exists(f) for f in [STATS_JSON, RFM_CSV, SELLER_CSV, COHORT_CSV]):
        _log("[ERROR] Missing required analytics outputs. Run analytics first.")
        return

    # Load data
    with open(STATS_JSON, 'r', encoding='utf-8') as f:
        stats = json.load(f)
    
    rfm_df = pd.read_csv(RFM_CSV)
    seller_df = pd.read_csv(SELLER_CSV)
    cohort_df = pd.read_csv(COHORT_CSV)

    with PdfPages(REPORT_PATH) as pdf:
        # --- PAGE 1: RFM Segments & Stats ---
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # Summary text
        summary_text = (
            f"E-Commerce Analytics Dashboard\n"
            f"----------------------------------------\n"
            f"Total Revenue: R${stats['total_revenue']:,.2f}\n"
            f"Total Orders: {stats['total_orders']:,}\n"
            f"Top Category: {stats['top_category']} ({stats['top_category_pct']:.1f}%)\n"
            f"Late Delivery Rate: {stats['late_delivery_pct']:.1f}%\n"
        )
        plt.figtext(0.1, 0.95, summary_text, fontsize=12, va="top")

        # RFM Pie Chart
        rfm_counts = rfm_df['segment'].value_counts()
        ax.pie(rfm_counts, labels=rfm_counts.index, autopct='%1.1f%%', startangle=90, colors=sns.color_palette("pastel"))
        ax.set_title("Customer Segmentation (RFM)")
        plt.tight_layout(rect=[0, 0, 1, 0.85])
        pdf.savefig(fig)
        plt.close(fig)

        # --- PAGE 2: Seller Tiers ---
        fig, ax = plt.subplots(figsize=(10, 6))
        tier_counts = seller_df['performance_tier'].value_counts()
        sns.barplot(x=tier_counts.index, y=tier_counts.values, ax=ax, palette="Blues_d")
        ax.set_title("Seller Performance Tiers")
        ax.set_ylabel("Number of Sellers")
        ax.set_xlabel("Tier")
        
        # Add labels on bars
        for i, v in enumerate(tier_counts.values):
            ax.text(i, v + 5, str(v), ha='center')
            
        plt.tight_layout()
        pdf.savefig(fig)
        plt.close(fig)

        # --- PAGE 3: Delivery Impact ---
        fig, ax = plt.subplots(figsize=(10, 6))
        delivery_status = ['On-Time', 'Late']
        review_scores = [stats['on_time_review_avg'], stats['late_review_avg']]
        
        sns.barplot(x=delivery_status, y=review_scores, ax=ax, palette=["#2ecc71", "#e74c3c"])
        ax.set_title(f"Impact of Delivery on Review Scores (p={stats['ttest_p_value']:.4f})")
        ax.set_ylabel("Average Review Score (1-5)")
        ax.set_ylim(0, 5)
        
        for i, v in enumerate(review_scores):
            ax.text(i, v + 0.1, f"{v:.2f}", ha='center')
            
        plt.tight_layout()
        pdf.savefig(fig)
        plt.close(fig)

        # --- PAGE 4: Cohort Retention Heatmap ---
        fig, ax = plt.subplots(figsize=(12, 8))
        # The cohort data is already pivoted, just set index
        cohort_pivot = cohort_df.set_index('cohort_month')
        sns.heatmap(cohort_pivot, cmap="YlGnBu", annot=False, fmt=".1%", ax=ax)
        ax.set_title("Cohort Retention Matrix (%)")
        ax.set_ylabel("Cohort Month")
        ax.set_xlabel("Months Since First Purchase")
        plt.tight_layout()
        pdf.savefig(fig)
        plt.close(fig)

        # --- PAGE 5: ML Feature Importance ---
        if os.path.exists(ML_METRICS_JSON):
            with open(ML_METRICS_JSON, 'r') as f:
                ml_metrics = json.load(f)
                
            fig, ax = plt.subplots(figsize=(10, 6))
            features = list(ml_metrics['feature_coefficients'].keys())
            importances = list(ml_metrics['feature_coefficients'].values())
            
            sns.barplot(x=features, y=importances, ax=ax, palette="vlag")
            ax.set_title(f"Logistic Regression: Feature Coefficients\n(ROC-AUC: {ml_metrics['roc_auc']:.4f}, Acc: {ml_metrics['accuracy']:.4f})")
            ax.set_ylabel("Coefficient (Impact on Churn Risk)")
            ax.axhline(0, color='black', linewidth=1)
            
            plt.tight_layout()
            pdf.savefig(fig)
            plt.close(fig)

    _log(f"PDF Dashboard generated at {REPORT_PATH}")
    _log("=" * 60)

if __name__ == "__main__":
    generate_pdf_dashboard()
