# src/main.py
# Layer 4 — Orchestrator
# Runs the full E-Commerce BI pipeline end-to-end:
# 1. ETL (only if olist.db is missing)
# 2. Analytics (CSV generation)
# 3. AI Insights (static generation with fallback)

import sys
sys.stdout.reconfigure(encoding='utf-8')

import os
from datetime import datetime

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH  = os.path.join(ROOT_DIR, "olist.db")

def _log(msg: str) -> None:
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")

def run_pipeline():
    _log("=" * 60)
    _log("E-COMMERCE BI & PERFORMANCE ANALYTICS SYSTEM")
    _log("Pipeline Orchestrator")
    _log("=" * 60)

    # 1. ETL Layer
    if not os.path.exists(DB_PATH):
        _log("olist.db not found. Running ETL layer...")
        from src.etl import main as run_etl
        run_etl()
    else:
        _log("olist.db found. Skipping ETL layer (data already loaded).")

    # 2. Analytics Layer
    _log("\nStarting Analytics Layer...")
    from src.analytics import run as run_analytics
    run_analytics()

    # 3. Lightweight ML Layer (Churn Prediction)
    _log("\nStarting Lightweight ML Layer...")
    from src.ml_model import run_ml
    run_ml()

    # 4. Generate PDF Dashboard
    _log("\nGenerating PDF Dashboard...")
    from src.generate_report import generate_pdf_dashboard
    generate_pdf_dashboard()

    # 5. AI Insights Layer
    _log("\nStarting AI Insights Layer...")
    from src.config import get_gemini_api_key
    if not get_gemini_api_key():
        _log("[WARNING] GEMINI_API_KEY not found in environment. Proceeding with Cached AI Insights if available.")
    from src.insights import run as run_insights
    run_insights()

    _log("=" * 60)
    _log("PIPELINE COMPLETE")
    _log("Outputs available in outputs/ directory.")
    _log("=" * 60)

if __name__ == "__main__":
    run_pipeline()
