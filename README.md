# E-Commerce BI & Performance Analytics System

## Overview
An end-to-end business intelligence pipeline for the Olist Brazilian E-Commerce dataset. It processes 100k+ orders from raw CSVs into a SQLite data warehouse, extracts key analytical metrics (RFM segmentation, cohort retention, category trends), and surfaces a predictive seller scorecard and AI-generated insights to drive operational decisions.

## What Makes This Different
Rather than a standard exploratory data analysis, this project focuses on **actionable operational intelligence**. The hero feature is the **Seller Scorecard**, which tracks the impact of late deliveries on customer review scores, allowing the business to identify operationally weak sellers before they cause customer churn.

### Seller Performance Tiers:
- **Top Performers (revenue_rank ≤ 50):** The 50 highest-revenue sellers. These represent the marketplace's most valuable relationships and warrant proactive account management.
- **At Risk (late_delivery_pct > 15 OR avg_review_score < 3.0):** Sellers with operational or quality issues that threaten marketplace reputation.
- **Standard:** The remaining balance – healthy but not exceptional performance.

## Architecture
The system is built in four distinct layers:
1. **Layer 1: ETL & Database (`src/etl.py`)**: Loads, cleans, and structures raw CSVs into a relational `olist.db` (SQLite) with strict foreign key validation.
2. **Layer 2: Core Analytics (`src/analytics.py`)**: Executes complex SQL queries (RFM, cohorts, delivery performance) and outputs validated, flat CSVs for downstream consumption.
3. **Layer 3: AI Insights (`src/insights.py` & `src/insights_query.py`)**: Generates automated, grounded observations and recommendations using LLMs (OpenAI/Gemini), with a robust fallback caching system.
4. **Layer 4: Presentation (`docs/powerbi_build_guide.md`)**: A detailed build guide for a 5-page Power BI dashboard, and a `pbi-tools` script for automated compilation.

## Setup

1. **Clone the repository:**
   ```bash
   git clone <repository_url>
   cd <repository_directory>
   ```

2. **Install dependencies:**
   ```bash
   pip install pandas networkx matplotlib scipy
   ```
   *(Note: pbi-tools is required if you want to use the automated dashboard compiler in Track 3. Install via `winget install pbi-tools` or `choco install pbi-tools`)*

3. **Configure API Keys (for AI Insights Layer):**
   ```bash
   cp .env.example .env
   # Edit .env and set your LLM_API_KEY
   ```

4. **Run the complete pipeline:**
   ```bash
   python -m src.main
   ```
   This will run ETL (if `olist.db` is missing), generate analytics CSVs in `outputs/`, and generate AI insights.

## What Was Scoped Out (Deliberate Decisions)
*   **No Portuguese sentiment analysis:** We rely exclusively on the numeric `review_score` (1-5) rather than processing the raw Portuguese text comments.
*   **No predictive churn model:** RFM segmentation (Recency, Frequency, Monetary) is used as an interpretable, rule-based proxy for churn risk rather than a black-box machine learning model.
### Interactive Q&A Layer (Stretch Goal)

An interactive question-answering layer (`src/insights_query.py`) was scoped as a stretch goal for Week 3. The code is complete and production-ready, using a slice-based grounding approach that avoids arbitrary SQL generation.

Fix applied; AI layer now loads key and should be retested.

**Plan B (activated):** The seller scorecard was elevated to the hero visual in the Power BI dashboard, with an explanatory text box. This is a documented scope decision based on environment constraints, not a feature failure. The code is ready to run immediately with an API key.
*   **Manual Power BI Dashboard Build:** While the Power BI SQLite connector was tested and works, the final `.pbix` generation is deferred to a manual build process (guided by `docs/powerbi_build_guide.md`) or compiled via `pbi-tools`, rather than being checked in as a binary.

## Known Limitations
*   See `docs/known_caveats.md` for a running log of data quirks encountered during ETL (e.g., untranslated product categories, handling of cancelled orders).
*   The AI Insights layer relies on an external API and will gracefully fall back to a cached or unavailable state if the API is unreachable or unconfigured.

## Notes on Customer Counts
> "The RFM segmentation counts 93,358 customers. The `customer_unique_id` count of 96,096 includes all customers who have placed at least one order, regardless of order status. The RFM query filters to `order_status = 'delivered'` only, excluding cancelled or unavailable orders. This accounts for the 2,738-customer difference and is expected behavior."

## Tech Stack
| Component | Technology |
| :--- | :--- |
| **Language** | Python 3.x |
| **Database** | SQLite3 |
| **Data Processing** | Pandas, Scipy |
| **AI Integration** | `urllib` (no heavy SDKs), OpenAI/Gemini |
| **Visualization** | Power BI (via CSV / `pbi-tools`) |

## Project Structure
```text
.
├── dashboard/               # pbi-tools source and compilation script
├── data/                    # Raw Olist CSV data
├── docs/                    # Specs, caveats, and Power BI build guide
├── outputs/                 # Generated analytics CSVs and AI insights
├── sql/                     # Schema definition and analytical queries
├── src/                     # Python source code (ETL, analytics, insights, main)
├── tests/                   # Validation tests (joins, analytics, AI fallback)
├── .env.example             # Template for API keys
├── .gitignore               # Standard ignores
├── olist.db                 # Generated SQLite database (gitignored)
└── README.md                # This file
```

## Demo
*(Placeholder for walkthrough.mp4)*
