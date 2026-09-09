# src/insights_query.py
# Layer 3 — Interactive Q&A Layer (Stretch Goal, Week 3)
# Per 04_AI_LAYER_SPEC.md Section 3.
#
# Architecture:
#   User question -> classify_question() -> identify relevant data slices
#   -> load CSV data -> build grounded prompt -> call_llm_api() -> answer
#
# This is a CONSTRAINED grounding approach — NOT free-form text-to-SQL.
# The LLM never sees the database or writes SQL. It only sees pre-computed
# CSV data from the analytics pipeline and answers based on those numbers.
#
# CRITICAL RULES:
# - Never approximate profit, CAC, marketing ROI, inventory, supplier perf
# - Never issue directives framed as final decisions
# - All answers must cite specific numbers from the actual data
# - If data doesn't support an answer, say so explicitly

import sys
sys.stdout.reconfigure(encoding='utf-8')

import os
import json
import pandas as pd
from datetime import datetime

from src.insights import call_llm_api

ROOT_DIR    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUTS_DIR = os.path.join(ROOT_DIR, "outputs")

# ── Slice Registry (spec Section 3.1) ────────────────────────────────────────
SLICE_REGISTRY = {
    "revenue_by_category":    os.path.join(OUTPUTS_DIR, "analytics_output_category.csv"),
    "seller_scorecard":       os.path.join(OUTPUTS_DIR, "analytics_output_seller.csv"),
    "rfm_segments":           os.path.join(OUTPUTS_DIR, "analytics_output_rfm.csv"),
    "cohort_retention":       os.path.join(OUTPUTS_DIR, "analytics_output_cohort.csv"),
    "delivery_performance":   os.path.join(OUTPUTS_DIR, "analytics_output_delivery.csv"),
}

# Also load summary_stats.json for quick metric lookups
STATS_PATH = os.path.join(OUTPUTS_DIR, "summary_stats.json")


def _log(msg: str) -> None:
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")


# ── Question Classification ──────────────────────────────────────────────────
def classify_question(question: str) -> list[str]:
    """
    Ask the LLM which slice(s) from SLICE_REGISTRY are relevant to the question.
    Returns a list of slice names. Per spec Section 3.1.
    """
    prompt = f"""Given this business question, which of these data slices are relevant?
Slices: {list(SLICE_REGISTRY.keys())}
Question: "{question}"
Respond with only a comma-separated list of relevant slice names, nothing else."""

    response = call_llm_api(prompt)
    # Parse the comma-separated response, filtering to only valid slice names
    slices = [s.strip() for s in response.split(",") if s.strip() in SLICE_REGISTRY]
    return slices


# ── Answer Generation ─────────────────────────────────────────────────────────
def answer_question(question: str) -> dict:
    """
    Main orchestration function per spec Section 3.1.
    1. Classify question -> get relevant slices
    2. Load CSV data for those slices
    3. Build grounded prompt with actual numbers
    4. Call LLM and return answer
    """
    try:
        slices = classify_question(question)
    except Exception as e:
        _log(f"  Classification failed: {e}")
        return {
            "status": "error",
            "answer": (
                "The AI query service is temporarily unavailable. "
                "Please try again, or refer to the seller scorecard "
                "and dashboard visuals directly."
            ),
        }

    if not slices:
        return {
            "status": "no_match",
            "answer": (
                "I couldn't match this question to available data. "
                "Try asking about revenue, sellers, customer segments, "
                "retention, or delivery performance."
            ),
        }

    _log(f"  Matched slices: {slices}")

    # Load the relevant CSV data as context
    context_data = ""
    for slice_name in slices:
        csv_path = SLICE_REGISTRY[slice_name]
        if not os.path.exists(csv_path):
            _log(f"  WARNING: {csv_path} not found — skipping slice {slice_name}")
            continue

        df = pd.read_csv(csv_path)

        # For large tables, show summary stats + head rows (not the whole file)
        if len(df) > 50:
            summary = f"({len(df):,} total rows, showing first 20)"
            data_str = df.head(20).to_string(index=False)
        else:
            summary = f"({len(df)} rows — complete)"
            data_str = df.to_string(index=False)

        context_data += f"\n\n--- {slice_name} {summary} ---\n{data_str}"

    # Also include summary stats for quick metric access
    stats_context = ""
    if os.path.exists(STATS_PATH):
        with open(STATS_PATH, "r", encoding="utf-8") as f:
            stats = json.load(f)
        stats_context = f"\n\n--- summary_stats ---\n{json.dumps(stats, indent=2)}"

    # Build the grounded answer prompt (spec Section 3.1)
    prompt = f"""You are answering a business question using this actual data:
{context_data}
{stats_context}

Question: "{question}"

Answer in 2-4 sentences, citing specific numbers from the data above. If the data doesn't fully answer the question, say so explicitly rather than guessing. If the question asks about something this data cannot support (profit, marketing ROI, CAC, inventory, supplier performance, or anything similar), say plainly that this dataset doesn't include that information, rather than approximating an answer. State any evidence-based finding as an observation first — only add a recommendation if the evidence genuinely supports one, and never phrase a recommendation as a final decision."""

    try:
        answer = call_llm_api(prompt)
        return {"status": "answered", "answer": answer}
    except Exception as e:
        _log(f"  Answer generation failed: {e}")
        return {
            "status": "error",
            "answer": (
                "The AI query service is temporarily unavailable. "
                "Please try again, or refer to the seller scorecard "
                "and dashboard visuals directly."
            ),
        }


# ── Interactive CLI ───────────────────────────────────────────────────────────
def interactive():
    """
    Simple REPL for testing the Q&A layer interactively.
    Type 'quit' or 'exit' to stop.
    """
    print("=" * 60)
    print("Interactive AI Q&A — E-Commerce BI System")
    print("Type a business question, or 'quit' to exit.")
    print("=" * 60)

    while True:
        print()
        question = input("Q: ").strip()
        if question.lower() in ("quit", "exit", "q"):
            print("Exiting.")
            break
        if not question:
            continue

        result = answer_question(question)
        print(f"\n[{result['status']}]")
        print(result["answer"])


# ── Test Harness (spec Section 3.2) ──────────────────────────────────────────
REQUIRED_TEST_QUESTIONS = [
    "Which product category generates the most revenue?",
    "Which sellers have the worst late-delivery rates, and how does that affect their reviews?",
    "How many customers are at risk of churning?",
    "What's our month-1 customer retention rate?",
    "Does late delivery actually hurt review scores, or is that not statistically significant?",
]


def run_test_questions() -> tuple[int, int]:
    """
    Run the 5 required test questions from spec Section 3.2.
    Returns (pass_count, fail_count).

    Pass criteria: status == 'answered' and the answer contains at least
    one number (evidence of grounding in real data).
    """
    print("=" * 60)
    print("Week 3 Checkpoint — 5 Required Test Questions")
    print("=" * 60)

    pass_count = 0
    fail_count = 0

    for i, q in enumerate(REQUIRED_TEST_QUESTIONS, 1):
        print(f"\n--- Question {i}/5 ---")
        print(f"Q: {q}")

        result = answer_question(q)
        print(f"Status: {result['status']}")
        print(f"A: {result['answer'][:300]}{'...' if len(result['answer']) > 300 else ''}")

        # Check: status must be 'answered' and answer must cite a number
        has_number = any(c.isdigit() for c in result["answer"])
        if result["status"] == "answered" and has_number:
            print(f"[PASS] Grounded answer with numbers.")
            pass_count += 1
        elif result["status"] == "answered" and not has_number:
            print(f"[FAIL] Answer received but contains no numbers — not grounded.")
            fail_count += 1
        else:
            print(f"[FAIL] Status: {result['status']} — no grounded answer produced.")
            fail_count += 1

    print()
    print("=" * 60)
    print(f"RESULTS: {pass_count}/5 passed  |  {fail_count} failed")
    print(f"Threshold: >=4 = GO  |  <4 = NO-GO (Plan B)")

    if pass_count >= 4:
        print("VERDICT: GO — Interactive Q&A layer is production-ready.")
    else:
        print("VERDICT: NO-GO — Activating Plan B (Seller Scorecard hero visual).")
        print()
        print("Plan B actions (per 04_AI_LAYER_SPEC.md Section 3.3):")
        print("  1. Seller scorecard elevated to hero visual in Power BI (Page 2)")
        print("  2. Explanatory text box added to dashboard")
        print("  3. Documented as deliberate scope decision in README.md")

    print("=" * 60)
    return pass_count, fail_count


if __name__ == "__main__":
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

    # If --test flag, run the 5 required questions
    if "--test" in sys.argv:
        passed, failed = run_test_questions()
        sys.exit(0 if passed >= 4 else 1)
    else:
        interactive()
