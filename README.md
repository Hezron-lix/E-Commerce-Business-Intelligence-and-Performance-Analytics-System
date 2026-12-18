# E-Commerce BI & Performance Analytics System

## Overview
An end-to-end business intelligence pipeline for the Olist Brazilian E-Commerce dataset. It processes 100k+ orders from raw CSVs into a SQLite data warehouse, extracts key analytical metrics (RFM segmentation, cohort retention, category trends, delivery impact), generates AI-driven executive insights, and surfaces an interactive **Streamlit** BI dashboard (`app.py`) alongside static presentation visuals (`outputs/dashboard_preview/`) and a multi-page PDF report (`outputs/dashboard_report.pdf`).

## What Makes This Different
Rather than a standard exploratory data analysis, this project focuses on **actionable operational intelligence**. The hero feature is the **Seller Scorecard**, which tracks the impact of late deliveries on customer review scores, allowing the business to identify operationally weak sellers before they cause customer churn.

### Seller Performance Tiers
- **Top Performers (`revenue_rank <= 50`):** The 50 highest-revenue sellers. These represent the marketplace's most valuable relationships and warrant proactive account management.
- **At Risk (`late_delivery_pct > 15` OR `avg_review_score < 3.0`):** Sellers with operational or quality issues that threaten marketplace reputation.
- **Standard:** The remaining balance — healthy but not exceptional performance.

## Architecture
1. **Layer 1: ETL & Database (`src/etl.py`)**: Loads, cleans, and structures raw CSVs into a relational `olist.db` (SQLite) with strict foreign key validation.
2. **Layer 2: Core Analytics (`src/analytics.py`)**: Executes SQL queries (RFM, cohorts, delivery performance, category trends, seller scorecard) and outputs validated flat CSVs and `outputs/summary_stats.json`.
3. **Layer 3: AI Insights (`src/insights.py` & `src/insights_query.py`)**: Generates automated, evidence-grounded observations and recommendations using Google Gemini with a caching fallback system (`outputs/insights.json` / `outputs/insights_cache.json`). An interactive Q&A layer uses TF-IDF local retrieval as a zero-cost fallback.
4. **Layer 4: Presentation (`app.py`, `src/dashboard_preview.py`, `src/generate_report.py`)**:
   - **Interactive BI Dashboard (`streamlit run app.py`)**: Day-one interactive Streamlit UI featuring Executive KPI cards, filterable Seller Scorecard, RFM segmentation, delivery-vs-review gap, category trends, and read-only AI insights.
   - **Presentation Visuals (`outputs/dashboard_preview/`)**: High-resolution PNG charts and unified dashboard mockup generated via `python -m src.dashboard_preview`.
   - **PDF Executive Report (`outputs/dashboard_report.pdf`)**: Automated multi-page PDF summary report.

## Setup

1. **Clone the repository:**
   ```bash
   git clone <repository_url>
   cd <repository_directory>
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure API Keys (for AI Insights Layer):**
   ```bash
   cp .env.example .env
   # Edit .env and set your GEMINI_API_KEY / LLM_API_KEY
   ```

4. **Run the data pipeline (optional if `outputs/` already populated):**
   ```bash
   python -m src.main
   ```

5. **Launch the Interactive Streamlit BI Dashboard:**
   ```bash
   streamlit run app.py
   ```

## What Was Scoped Out (Deliberate Decisions)
* **No Portuguese NLP / sentiment analysis:** We rely exclusively on the numeric `review_score` (1–5) rather than processing raw Portuguese text comments.
* **No predictive churn model:** Customer risk is tracked through deterministic RFM segmentation (`At-Risk` and `Lost` segments) rather than speculative churn forecasting.
* **No profit, marketing ROI, or CAC approximation:** The dataset contains item price and freight value without COGS, seller fees, or ad spend, so margin and acquisition-cost estimates are excluded.

### Interactive Q&A Layer (TF-IDF Fallback)
An interactive question-answering layer (`src/insights_query.py`) uses a slice-based grounding approach that avoids arbitrary SQL generation, paired with a zero-cost TF-IDF local retrieval fallback when an LLM API is unavailable.

## Known Limitations
* See `docs/known_caveats.md` for a running log of data quirks encountered during ETL (e.g., untranslated product categories, handling of cancelled orders).
* The AI Insights layer relies on an external API and gracefully falls back to cached (`stale`) or `unavailable` states when offline or rate-limited.

## Notes on Customer Counts
> "The RFM segmentation counts 93,358 customers. The `customer_unique_id` count of 96,096 includes all customers who have placed at least one order, regardless of order status. The RFM query filters to `order_status = 'delivered'` only, excluding cancelled or unavailable orders. This accounts for the 2,738-customer difference and is expected behavior."

## Tech Stack
| Component | Technology |
| :--- | :--- |
| **Language** | Python 3.x |
| **Database** | SQLite3 |
| **Data Processing** | Pandas, SciPy |
| **Interactive BI UI** | Streamlit |
| **Visualization & Reporting** | Matplotlib, Seaborn (PNG previews & PDF report) |
| **AI Integration** | `requests`, Google Gemini (Free Tier), Scikit-learn (TF-IDF fallback) |

## Project Structure
```text
.
├── app.py                   # Interactive Streamlit BI dashboard
├── data/                    # Raw Olist CSV data
├── docs/                    # Specs, ER diagram, and known caveats
├── outputs/                 # Generated analytics CSVs, JSONs, PDF, and preview PNGs
├── sql/                     # Schema definition and analytical queries
├── src/                     # Python source code (ETL, analytics, insights, preview, main)
├── tests/                   # Validation tests (joins, analytics, AI fallback, report)
├── .env.example             # Template for API keys
├── .gitignore               # Standard ignores
├── olist.db                 # Generated SQLite database (gitignored)
├── requirements.txt         # Python dependencies
└── README.md                # This file
```
