# 04_AI_LAYER_SPEC.md — AI Insight Layer (Static + Fallback + Stretch Q&A)

Read the previous files first, including `00_POSITIONING_AND_PHILOSOPHY.md`. This is Layer 3. It has two parts: the static insight generator (required, Week 2) and the interactive Q&A layer (stretch goal, Week 3, with a mandatory pre-built Plan B — see `02_WEEKLY_PLAN.md` Week 3).

**AI boundary reminder** (full rules in `00_POSITIONING_AND_PHILOSOPHY.md` Section 5): the LLM in this layer summarizes and interprets *already-validated* numbers — it does not invent KPIs, does not approximate anything from the "cannot answer" list (profit, CAC, marketing ROI, etc. — see `PROJECT.md` Section 3), and every output must follow the Observation → Insight → Recommendation structure defined below, never skipping straight to a directive like "close this seller."

---

## 1. API Configuration (`config.py`)

```python
# config.py
import os

LLM_API_KEY = os.environ.get("LLM_API_KEY")
LLM_PROVIDER = os.environ.get("LLM_PROVIDER", "openai")  # or "gemini"
LLM_MODEL = os.environ.get("LLM_MODEL", "gpt-4o-mini")   # keep cheap — 1-2 calls per run

if not LLM_API_KEY:
    raise EnvironmentError(
        "LLM_API_KEY not set. Copy .env.example to .env and add your key, "
        "or export it as an environment variable. Never hard-code API keys."
    )
```

`.env.example` (commit this, never the real `.env`):
```
LLM_API_KEY=your_key_here
LLM_PROVIDER=openai
LLM_MODEL=gpt-4o-mini
```

---

## 2. Static Insight Generator (`insights.py`)

### 2.1 Exact Prompt Template

Build this dynamically from `outputs/summary_stats.json` (produced in `03_ANALYTICS_SPEC.md` Section 6, step 8). Do not hard-code numbers — pull them from the actual pipeline output every run.

```python
def build_prompt(stats: dict) -> str:
    return f"""You are a senior e-commerce analyst reviewing this period's performance data.

METRICS:
- Total Revenue: R${stats['total_revenue']:,.2f}
- Total Orders: {stats['total_orders']:,}
- Top Category by Revenue: {stats['top_category']} ({stats['top_category_pct']:.1f}% of revenue)
- At-Risk Customer Segment: {stats['at_risk_pct']:.1f}% of customer base
- Late Delivery Rate: {stats['late_delivery_pct']:.1f}%
- Average Review Score: {stats['avg_review_score']:.2f}/5
- Review Score Gap (on-time vs late deliveries): {stats['on_time_review_avg']:.2f} vs {stats['late_review_avg']:.2f} (p={stats['ttest_p_value']:.4f})
- Top Seller Performance Tier Distribution: {stats['seller_tier_distribution']}

Write exactly 3-5 findings based on this data. Each finding MUST follow this exact three-part structure, per line:

Observation: [a factual statement, one number-grounded sentence, no interpretation]
Insight: [why the observation matters — still evidence-bound, no speculation beyond what the numbers support]
Recommendation: [a suggested action — only if the evidence genuinely supports one; if evidence is insufficient for a specific action, write "Recommendation: Further investigation needed" rather than inventing one]

Requirements:
- Each Observation must cite at least one specific number from the metrics above.
- Never merge Observation and Recommendation into one sentence — keep the three parts visually distinct.
- Never issue a directive framed as a final decision (e.g. "Terminate this seller's account"). Recommendations suggest review or action for a human to take, they do not make the decision.
- Never state or imply profit, marketing ROI, CAC, inventory needs, or supplier performance — this data does not support those metrics (see PROJECT.md Section 3). If a finding would require one of these to be meaningful, omit that finding entirely rather than approximating it.
- Prioritize findings by likely business impact, most important first.
- Do not include a preamble or conclusion — output only the structured findings."""
```

### 2.2 Fallback & Caching Logic — Exact Implementation

This is the Week 2 Day 4 hard checkpoint from `02_WEEKLY_PLAN.md`. Implement exactly as follows:

```python
# insights.py
import json
import os
from datetime import datetime

CACHE_PATH = "outputs/insights_cache.json"

def call_llm_api(prompt: str) -> str:
    """Wraps the actual provider call (OpenAI/Gemini per config.py). Raises on failure — do not catch here."""
    # Implementation depends on LLM_PROVIDER — see provider SDK docs.
    # Must raise an exception on timeout, rate limit, or API error (do not swallow errors here).
    ...

def get_insights(stats: dict, force_fail: bool = False) -> dict:
    """
    force_fail: used only by tests/test_fallback.py to simulate an API failure.
    Never set True in production code paths.
    """
    if force_fail:
        raise Exception("Simulated API failure for testing fallback")

    cached = None
    if os.path.exists(CACHE_PATH):
        with open(CACHE_PATH, "r") as f:
            cached = json.load(f)

    try:
        prompt = build_prompt(stats)
        response = call_llm_api(prompt)
        with open(CACHE_PATH, "w") as f:
            json.dump({"insights": response, "timestamp": datetime.now().isoformat()}, f)
        return {"status": "fresh", "insights": response}

    except Exception:
        if cached:
            return {
                "status": "stale",
                "insights": (
                    f"[\u26a0\ufe0f INSIGHTS UNAVAILABLE \u2013 showing last cached run "
                    f"from {cached['timestamp']}]\n\n{cached['insights']}"
                ),
            }
        else:
            return {
                "status": "unavailable",
                "insights": "[\u26a0\ufe0f INSIGHTS UNAVAILABLE \u2013 API failed and no cache exists. Please try again later.]",
            }
```

### 2.3 Test Harness (`tests/test_fallback.py`) — Must Pass Before Week 2 Day 5

```python
# tests/test_fallback.py
import os
import json
from src.insights import get_insights

def load_test_stats():
    with open("outputs/summary_stats.json") as f:
        return json.load(f)

def test_normal_flow():
    stats = load_test_stats()
    result = get_insights(stats, force_fail=False)
    assert result["status"] == "fresh"
    print("Test 1 (normal flow): PASS")

def test_simulated_failure_with_cache():
    stats = load_test_stats()
    result = get_insights(stats, force_fail=True)
    assert result["status"] == "stale"
    assert "INSIGHTS UNAVAILABLE" in result["insights"]
    print("Test 2 (failure with cache): PASS")

def test_simulated_failure_no_cache():
    if os.path.exists("outputs/insights_cache.json"):
        os.remove("outputs/insights_cache.json")
    stats = load_test_stats()
    result = get_insights(stats, force_fail=True)
    assert result["status"] == "unavailable"
    print("Test 3 (failure, no cache): PASS")

if __name__ == "__main__":
    test_normal_flow()
    test_simulated_failure_with_cache()
    # Deliberately run test 3 last since it deletes the cache
    test_simulated_failure_no_cache()
```

**Run order matters**: normal flow first (populates cache), then failure-with-cache, then failure-without-cache last (since it deletes the cache file). Running out of order will produce false failures.

---

## 3. Interactive Q&A Layer — Stretch Goal (`insights_query.py`)

### 3.1 Grounding Approach

Do not implement free-form text-to-SQL (too risky for a 3-day stretch window). Instead, use a constrained grounding approach:

1. Pre-compute a small set of named metric "slices" from `analytics_output_*.csv` and `summary_stats.json` (e.g., `revenue_by_category`, `seller_scorecard_top20`, `rfm_segment_counts`, `cohort_retention_matrix`, `delivery_late_impact`).
2. When the user asks a question, use the LLM to classify which slice(s) are relevant (a cheap, low-risk classification call), then pass only that slice's actual data into a second prompt that generates the grounded answer.
3. This avoids arbitrary SQL generation against the live database, which is a much bigger and riskier scope than a 3-day stretch goal supports.

```python
# insights_query.py
SLICE_REGISTRY = {
    "revenue_by_category": "outputs/analytics_output_category.csv",
    "seller_scorecard": "outputs/analytics_output_seller.csv",
    "rfm_segments": "outputs/analytics_output_rfm.csv",
    "cohort_retention": "outputs/analytics_output_cohort.csv",
    "delivery_performance": "outputs/analytics_output_delivery.csv",
}

def classify_question(question: str) -> list[str]:
    """Ask the LLM which slice(s) from SLICE_REGISTRY are relevant. Returns a list of slice names."""
    prompt = f"""Given this business question, which of these data slices are relevant?
Slices: {list(SLICE_REGISTRY.keys())}
Question: "{question}"
Respond with only a comma-separated list of relevant slice names, nothing else."""
    response = call_llm_api(prompt)
    return [s.strip() for s in response.split(",") if s.strip() in SLICE_REGISTRY]

def answer_question(question: str) -> dict:
    slices = classify_question(question)
    if not slices:
        return {"status": "no_match", "answer": "I couldn't match this question to available data. Try asking about revenue, sellers, customer segments, retention, or delivery performance."}

    import pandas as pd
    context_data = ""
    for slice_name in slices:
        df = pd.read_csv(SLICE_REGISTRY[slice_name])
        context_data += f"\n\n{slice_name}:\n{df.head(20).to_string()}"

    prompt = f"""You are answering a business question using this actual data:
{context_data}

Question: "{question}"

Answer in 2-4 sentences, citing specific numbers from the data above. If the data doesn't fully answer the question, say so explicitly rather than guessing. If the question asks about something this data cannot support (profit, marketing ROI, CAC, inventory, supplier performance, or anything similar), say plainly that this dataset doesn't include that information, rather than approximating an answer. State any evidence-based finding as an observation first — only add a recommendation if the evidence genuinely supports one, and never phrase a recommendation as a final decision."""

    try:
        answer = call_llm_api(prompt)
        return {"status": "answered", "answer": answer}
    except Exception:
        return {"status": "error", "answer": "The AI query service is temporarily unavailable. Please try again, or refer to the seller scorecard and dashboard visuals directly."}
```

### 3.2 Required Test Questions (Week 3, Days 1–3 Checkpoint)

Antigravity must test `insights_query.py` against these 5 questions before the Day 4 go/no-go checkpoint in `02_WEEKLY_PLAN.md`. Each answer must cite real numbers from the actual data — generic answers count as a fail for that question.

1. "Which product category generates the most revenue?"
2. "Which sellers have the worst late-delivery rates, and how does that affect their reviews?"
3. "How many customers are at risk of churning?"
4. "What's our month-1 customer retention rate?"
5. "Does late delivery actually hurt review scores, or is that not statistically significant?"

If 4 or more of these 5 produce grounded, correct answers, the Day 4 checkpoint is a GO. Fewer than 4 is a NO-GO — proceed directly to Plan B per `02_WEEKLY_PLAN.md` Week 3.

### 3.3 Plan B (If Triggered)

Per `02_WEEKLY_PLAN.md` Week 3 Day 4/5: elevate the seller scorecard to the Power BI hero visual, with this exact explanatory text placed as a text box on the dashboard page:

> "An interactive AI query layer was scoped for this phase of the project. This seller scorecard demonstrates the same grounded-analytics approach — surfacing operational insights (late delivery impact, review correlation, revenue concentration) that the query layer would have exposed conversationally."

This is a documented, deliberate scope decision. State it plainly in `README.md` — do not hide or minimize it. See `06_TESTING_AND_SUBMISSION.md` for exact README structure.

---

**Continue to `05_DASHBOARD_SPEC.md` for the Power BI page-by-page spec and Excel spec.**
