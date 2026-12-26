# src/insights.py
# Layer 3 — Static AI Insight Generator with Caching & Fallback
# Per 04_AI_LAYER_SPEC.md Sections 2.1 and 2.2 (exact implementation).
#
# Pipeline flow:
#   1. Read outputs/summary_stats.json
#   2. Build prompt from exact template in spec
#   3. Call LLM (OpenAI or Gemini per config.py)
#   4. Cache result to outputs/insights_cache.json
#   5. Write outputs/insights.json with {status, insights}
#
# Fallback chain (spec Section 2.2):
#   API succeeds        → {"status": "fresh",       "insights": "..."}
#   API fails + cache   → {"status": "stale",       "insights": "[⚠️ ...cached...]"}
#   API fails + no cache→ {"status": "unavailable", "insights": "[⚠️ ...no cache...]"}
#
# CRITICAL RULES (from 00_POSITIONING_AND_PHILOSOPHY.md + 04_AI_LAYER_SPEC.md):
# - Never approximate profit, CAC, marketing ROI, inventory, supplier perf, employee productivity
# - Observation → Insight → Recommendation structure enforced in prompt
# - customer_unique_id for all customer grouping (already done in analytics.py upstream)

import sys
sys.stdout.reconfigure(encoding='utf-8')

import os
import json
import time
from datetime import datetime

ROOT_DIR    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUTS_DIR = os.path.join(ROOT_DIR, "outputs")
CACHE_PATH  = os.path.join(OUTPUTS_DIR, "insights_cache.json")
OUTPUT_PATH = os.path.join(OUTPUTS_DIR, "insights.json")
STATS_PATH  = os.path.join(OUTPUTS_DIR, "summary_stats.json")


def _log(msg: str) -> None:
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")


# ── 2.1 Exact Prompt Template ────────────────────────────────────────────────
def build_prompt(stats: dict) -> str:
    """
    Exact prompt from 04_AI_LAYER_SPEC.md Section 2.1.
    Pulls all numbers from summary_stats.json — nothing hard-coded.
    """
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


# ── LLM Provider Call ─────────────────────────────────────────────────────────
def call_llm_api(prompt: str) -> str:
    """
    Wraps the actual provider call (OpenAI or Gemini per config.py).
    Raises on timeout, rate limit, or API error — do not swallow errors here.
    """
    from src.config import LLM_PROVIDER, LLM_MODEL, LLM_API_KEYS, get_next_key, get_gemini_api_key

    attempts = 3
    last_error = None
    for attempt in range(attempts):
        if LLM_PROVIDER == "gemini" and not LLM_API_KEYS:
            api_key = get_gemini_api_key()
            if not api_key:
                raise EnvironmentError("GEMINI_API_KEY is not set.")
        else:
            api_key = get_next_key()

        _log(f"Using {LLM_PROVIDER} ({LLM_MODEL}) key ending in ...{api_key[-4:]} (attempt {attempt+1}/{attempts}).")

        try:
            if LLM_PROVIDER == "gemini":
                return _call_gemini(prompt, api_key, LLM_MODEL)
            elif LLM_PROVIDER == "openai":
                return _call_openai(prompt, api_key, LLM_MODEL)
            else:
                raise ValueError(f"Unsupported LLM_PROVIDER: {LLM_PROVIDER}. Use 'openai' or 'gemini'.")
        except RuntimeError as e:
            last_error = e
            error_str = str(e).lower()
            retryable = (
                "429" in error_str
                or "resource_exhausted" in error_str
                or "timed out" in error_str
                or "readtimeout" in error_str
                or "connectionerror" in error_str
                or "connection error" in error_str
                or "503" in error_str
                or "unavailable" in error_str
            )
            if retryable and attempt + 1 < attempts:
                _log(f"Transient API error hit. Retrying in 2s... (attempt {attempt+1}/{attempts})")
                time.sleep(2)
                continue
            raise e

    if last_error is not None:
        raise last_error
    raise RuntimeError("LLM API call failed after retries.")


def _call_openai(prompt: str, api_key: str, model: str) -> str:
    """Call OpenAI Chat Completions API. Raises on any HTTP or API error."""
    import urllib.request
    import urllib.error

    payload = json.dumps({
        "model": model,
        "messages": [
            {"role": "system", "content": "You are a senior e-commerce business analyst."},
            {"role": "user",   "content": prompt},
        ],
        "temperature": 0.3,
        "max_tokens": 1000,
    }).encode("utf-8")

    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            return body["choices"][0]["message"]["content"].strip()
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"OpenAI API HTTP {e.code}: {error_body}") from e
    except urllib.error.URLError as e:
        raise RuntimeError(f"OpenAI API connection error: {e.reason}") from e


def _call_gemini(prompt: str, api_key: str, model: str) -> str:
    """Call Google Gemini generateContent API using requests. Raises on any HTTP or API error."""
    import requests

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.3,
            "maxOutputTokens": 4096,
        }
    }

    try:
        resp = requests.post(url, json=payload, timeout=60)
        resp.raise_for_status()
        body = resp.json()
        parts = body["candidates"][0]["content"]["parts"]
        return "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
    except requests.exceptions.RequestException as e:
        error_body = getattr(e.response, "text", str(e)) if hasattr(e, "response") else str(e)
        raise RuntimeError(f"Gemini API error: {error_body}") from e


# ── 2.2 Fallback & Caching Logic ─────────────────────────────────────────────
def get_insights(stats: dict, force_fail: bool = False, allow_fallback: bool | None = None) -> dict:
    """
    Exact implementation from 04_AI_LAYER_SPEC.md Section 2.2, with optional live-only mode.

    force_fail: used only by tests/test_fallback.py to simulate an API failure.
    allow_fallback: when False (or LIVE_ONLY=true), raises on API failure instead of
                    returning [⚠️ INSIGHTS UNAVAILABLE ...] fallback text.
    """
    if allow_fallback is None:
        from src.config import LIVE_ONLY
        allow_fallback = not LIVE_ONLY

    # Load existing cache (if any) BEFORE attempting the API call
    cached = None
    if allow_fallback and os.path.exists(CACHE_PATH):
        with open(CACHE_PATH, "r", encoding="utf-8") as f:
            cached = json.load(f)

    # force_fail triggers the exception path for test coverage
    if force_fail:
        if not allow_fallback:
            raise RuntimeError("Simulated API failure in live-only mode.")
        # Fall through to the except branch below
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
                "insights": (
                    "[\u26a0\ufe0f INSIGHTS UNAVAILABLE \u2013 API failed and no cache exists. "
                    "Please try again later.]"
                ),
            }

    try:
        prompt = build_prompt(stats)
        response = call_llm_api(prompt)

        # Cache the successful result
        os.makedirs(OUTPUTS_DIR, exist_ok=True)
        with open(CACHE_PATH, "w", encoding="utf-8") as f:
            json.dump(
                {"insights": response, "timestamp": datetime.now().isoformat()},
                f, indent=2,
            )

        return {"status": "fresh", "insights": response}

    except Exception as e:
        _log(f"  LLM API failed: {e}")
        if not allow_fallback:
            raise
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
                "insights": (
                    "[\u26a0\ufe0f INSIGHTS UNAVAILABLE \u2013 API failed and no cache exists. "
                    "Please try again later.]"
                ),
            }


# ── Public entry point ────────────────────────────────────────────────────────
def run(allow_fallback: bool | None = None) -> dict:
    """
    Full insights pipeline:
      1. Load summary_stats.json
      2. Call get_insights() (build prompt -> call LLM -> cache -> optional fallback)
      3. Write outputs/insights.json
    """
    _log("=" * 60)
    _log("LAYER 3: AI Insights -- Starting")
    _log("=" * 60)

    # Load stats
    if not os.path.exists(STATS_PATH):
        _log(f"[ERROR] summary_stats.json not found at {STATS_PATH}")
        _log("Run: python -m src.analytics   (to generate it)")
        return {"status": "error", "insights": "summary_stats.json not found"}

    with open(STATS_PATH, "r", encoding="utf-8") as f:
        stats = json.load(f)

    _log(f"Loaded summary_stats.json (generated_at: {stats.get('generated_at', 'unknown')})")

    from src.config import LLM_PROVIDER, LLM_MODEL
    _log(f"Configured LLM: provider={LLM_PROVIDER}, model={LLM_MODEL}")
    if LLM_PROVIDER == "gemini" and not str(LLM_MODEL).startswith("gemini-"):
        _log(f"[WARNING] Unusual Gemini model name configured: {LLM_MODEL}")

    # Generate or fetch insights
    result = get_insights(stats, allow_fallback=allow_fallback)

    # Write final output
    os.makedirs(OUTPUTS_DIR, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    _log(f"Status: {result['status']}")
    _log(f"Insights written to: {OUTPUT_PATH}")
    _log("")
    _log("--- INSIGHTS OUTPUT ---")
    print(result["insights"])
    _log("--- END ---")
    _log("=" * 60)
    _log("AI Insights complete")
    _log("=" * 60)

    return result


if __name__ == "__main__":
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    run()
