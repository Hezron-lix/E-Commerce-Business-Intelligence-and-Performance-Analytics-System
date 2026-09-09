# 06_TESTING_AND_SUBMISSION.md — Testing, README, and Submission Checklist

Read the previous five files first. This is the final spec file.

---

## 1. Test Files Summary

| File | Purpose | When It Must Pass |
|---|---|---|
| `tests/test_joins.py` | Verifies FK match rates across all 9 tables (≥99% threshold) | Week 0 (soft — logs caveats if failed, does not block) and re-run Week 1 Day 2 (soft, same rule) |
| `tests/test_etl.py` | Confirms row counts land within ~5% of expected values (Section "Expected row counts" in `02_WEEKLY_PLAN.md`), confirms no unhandled parse errors on dates/currency | Week 1 Day 2 |
| `sql/test_connection.sql` (run manually in Power BI, not pytest) | Confirms live SQLite connector works | Week 1 Day 3 — hard checkpoint, has fallback path if failed |
| `tests/test_analytics.py` | Confirms each of the 5 SQL queries returns non-empty results with the expected columns; confirms `customer_unique_id` (not `customer_id`) is used for all customer-level grouping | Week 1 Day 4 |
| `tests/test_fallback.py` | Confirms all 3 fallback states (`fresh`, `stale`, `unavailable`) behave correctly | Week 2 Day 4 — **hard blocker**, must pass before Week 2 Day 5 |
| Interactive Q&A 5-question test (manual, `04_AI_LAYER_SPEC.md` Section 3.2) | Confirms grounded answers | Week 3 Day 4 AM — determines GO/NO-GO |
| Full pipeline clean run (`python main.py` from scratch) | End-to-end integration test | Week 4 Day 1 |
| Demo rehearsal with deliberate API failure | Confirms fallback doesn't crash a live demo | Week 4 Day 3 |

---

## 2. `main.py` Orchestration

```python
# main.py
from src import etl, analytics, insights
import json

def main():
    print("=== Layer 1: ETL ===")
    etl.run()

    print("=== Layer 2: Analytics ===")
    analytics.run()

    print("=== Layer 3: AI Insights ===")
    with open("outputs/summary_stats.json") as f:
        stats = json.load(f)
    result = insights.get_insights(stats)
    with open("outputs/insights.json", "w") as f:
        json.dump(result, f)
    print(f"Insights status: {result['status']}")

    print("=== Pipeline complete ===")
    print("Open dashboard/ecommerce_bi.pbix and refresh to view results.")
    print("Open excel/executive_summary.xlsx for the spreadsheet summary.")

if __name__ == "__main__":
    main()
```

The pipeline must never raise an unhandled exception on a clean run, even if the LLM API is unreachable — the fallback logic in Layer 3 must catch that case gracefully, per `04_AI_LAYER_SPEC.md`.

---

## 3. Required `README.md` Structure

Antigravity should generate the actual README content once the pipeline is built (Week 4 Day 1), but it must follow this exact structure:

```markdown
# E-Commerce BI & Performance Analytics System

## Overview
[2-3 sentence elevator pitch — what this does and why]

## What Makes This Different
[Explicitly call out the seller scorecard / delivery-vs-review analysis as the
differentiator vs. typical Olist RFM dashboards. This is a deliberate positioning
choice — state it directly, do not bury it.]

## Architecture
[Reproduce or link to the architecture diagram from PROJECT.md Section 3]

## Setup
1. Clone repo
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and add your LLM API key
4. Place the 9 Olist CSVs in `data/` (already present in this build)
5. Run `python main.py`

## What Was Scoped Out (and Why)
[This section is required, not optional. State explicitly:
- No Portuguese sentiment analysis on review text (numeric review scores used instead)
- No predictive churn model (RFM used as a lower-risk, interpretable proxy)
- [IF PLAN B WAS TRIGGERED] The interactive AI Q&A layer was scoped as a stretch
  goal for Week 3. State honestly whether it shipped or whether the documented
  Plan B (seller scorecard as hero visual) was activated instead, and why.
This section demonstrates deliberate scoping judgment — do not omit it even if
every stretch goal succeeded, because the discipline of the *decision process*
is itself part of the deliverable.]

## Known Limitations
[State plainly, e.g.:
- Whether Power BI connects live to SQLite or uses CSV import mode (per Week 1
  Day 3 checkpoint outcome)
- Any FK join caveats logged in docs/known_caveats.md during Week 0/Week 1
- Any other honestly-disclosed limitation]

## Tech Stack
[Table from PROJECT.md-equivalent — Python, SQLite, Power BI, Excel, LLM provider]

## Project Structure
[Reproduce the folder tree from PROJECT.md Section 4]

## Demo
[Link or reference to walkthrough.mp4]
```

**Do not skip the "What Was Scoped Out" section under any circumstances** — across all three rounds of council review, the willingness to document deliberate scope cuts was repeatedly identified as more valuable to a recruiter than any individual feature. Hiding a Plan B outcome to appear more finished is a worse outcome than disclosing it clearly.

---

## 4. Walkthrough Video Structure (5–7 minutes)

1. (30s) Problem statement — what challenge this solves, one sentence
2. (60s) Architecture overview — the 4 layers, screen-share the folder structure briefly
3. (90s) Live demo: run `python main.py` from a clean state, narrate what each layer is doing
4. (2-3 min) Power BI walkthrough — lead with the seller scorecard (hero page), then executive summary, then briefly touch the remaining pages
5. (60s) Show the AI layer — either the interactive Q&A in action, or (if Plan B) explicitly explain the scope decision and show the explanatory text box on the dashboard
6. (30s) Show the fallback in action — deliberately disconnect the API or use a bad key, demonstrate the "Stale"/"Unavailable" state instead of a crash
7. (30s) Close — what you'd build next given more time

---

## 5. Final Submission Checklist

- [ ] `python main.py` runs end-to-end with zero unhandled exceptions from a clean checkout
- [ ] All 9 CSVs load; `docs/known_caveats.md` exists (even if empty with just a header, confirming no caveats were needed)
- [ ] `docs/er_diagram.png` exists and matches the schema in `PROJECT.md` Section 5.1
- [ ] All 5 SQL queries in `sql/` run without error and return expected columns
- [ ] `tests/test_fallback.py` passes all 3 cases
- [ ] `dashboard/ecommerce_bi.pbix` has all 5 pages, seller scorecard is visually the hero page, conditional formatting applied, custom theme applied (not default)
- [ ] `excel/executive_summary.xlsx` is a single pivot page, not a full workbook
- [ ] `README.md` includes the "What Was Scoped Out" section, honestly stating the AI Q&A outcome and the Power BI connector outcome
- [ ] `walkthrough.mp4` is 5–7 minutes and follows the structure in Section 4, including a demonstrated fallback failure
- [ ] `.env` is in `.gitignore` and is NOT included in the final ZIP; `.env.example` is included instead
- [ ] `docs/plan_b_content_check.md` exists, confirming the seller scorecard content was verified presentable regardless of which Week 3 path was taken
- [ ] Final ZIP package assembled and named clearly (e.g. `E-BIAS_Project_Final.zip`)

---

*This spec was produced using a 3-round LLM Council review process (Contrarian, First Principles Thinker, Expansionist, Outsider, Executor perspectives, with anonymized peer review and chairman synthesis at each round). Every checkpoint, fallback, and timebox in this document traces back to a specific flaw identified across those three rounds — see the project's council verdict files for the full reasoning behind each decision if further context is needed.*
