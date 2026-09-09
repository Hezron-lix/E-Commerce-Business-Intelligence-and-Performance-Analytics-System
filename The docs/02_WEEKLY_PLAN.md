# 02_WEEKLY_PLAN.md — Day-by-Day Build Sequence

Read `PROJECT.md` first. This file is the exact sequence Antigravity should follow. Every checkpoint below has a **pass condition** and a **fail action** — do not proceed past a checkpoint without explicitly recording which one occurred.

---

## Week 0 — ER Validation (Hard 4-Hour Timebox)

| Step | Task | Pass Condition | Fail Action |
|---|---|---|---|
| 0.1 | Load all 9 CSVs into pandas DataFrames, print `.shape` and `.dtypes` for each | All 9 load without error | If a file won't parse, check encoding (Olist CSVs are UTF-8; if garbled, retry with `encoding='utf-8-sig'`) |
| 0.2 | Verify every foreign key relationship in Section 5.2 of `PROJECT.md` resolves: for each FK, confirm the referenced ID actually exists in the parent table for ≥99% of rows | ≥99% match rate on every FK | Document the exact mismatch rate and a one-line cause in `docs/known_caveats.md`; proceed regardless — do not block on this |
| 0.3 | Generate `docs/er_diagram.png` (a simple boxes-and-arrows diagram matching Section 5.1) | File exists and visually matches the schema | N/A — this is a documentation step, not a test |
| **TIMEBOX** | If 4 hours elapse before 0.1–0.3 are complete | — | Stop immediately. Write whatever is unfinished into `docs/known_caveats.md` as "not validated — proceed with risk." Move to Week 1 regardless of completion state. |

**`docs/known_caveats.md` required content if triggered:** for each unresolved item, one line stating (a) which table/join is affected, (b) the observed mismatch rate or issue, (c) which downstream analytics query it could affect. This file must exist (even if empty with a header) before Week 1 begins.

---

## Week 1 — ETL, Schema, and De-Risked Power BI Shell

| Day | Morning | Afternoon | Deliverable | Checkpoint |
|---|---|---|---|---|
| 1 | Write `etl.py`: load 9 CSVs, apply cleaning rules from `PROJECT.md` Section 5.3 (dates, currency, dedup reviews, geolocation aggregation) | Continue: implement `customer_unique_id` grouping logic, NULL handling per table | `etl.py` (partial, not yet run end-to-end) | None |
| 2 | Finalize ETL: execute `sql/01_schema.sql` against a new `olist.db`, then load all cleaned DataFrames into their tables | Run `tests/test_joins.py` against the populated database — same checks as Week 0 Step 0.2, now against the real DB | `olist.db` fully populated | **PASS:** all 9 tables have expected row counts (see row-count table below) and FK match rates ≥99%. **FAIL:** log discrepancies to `docs/known_caveats.md`, proceed anyway — do not let this block Day 3 |
| 3 (AM) | ⚠️ **CRITICAL CHECKPOINT — Power BI Connector Test.** Run `sql/test_connection.sql` to create `test_connection` table in `olist.db`. Open Power BI Desktop → Get Data → SQLite → connect to `olist.db` → select `test_connection` → build one card visual (SUM of `value`) | — | Working connector OR documented fallback | **PASS:** card visual renders `300.0` (sum of 100.0 + 200.0). **FAIL:** switch to CSV-snapshot import mode for the rest of the project — Power BI imports `analytics_output.csv` and any needed raw tables as flat CSV exports instead of live SQLite connection. Document this switch in `README.md` under "Known Limitations." Either way, proceed to Day 3 afternoon. |
| 3 (PM) | If connector passed: build bare-bones Power BI shell — 5 blank pages, one KPI card per page, connected live. If connector failed: build the same shell using CSV import mode. | — | `dashboard/ecommerce_bi.pbix` (shell only) | None |
| 4 | Write the 5 core SQL queries in `sql/02_rfm.sql` through `sql/06_seller_scorecard.sql` (see `03_ANALYTICS_SPEC.md` for exact query logic) | Test each query directly in a SQLite browser or via `sqlite3` CLI against `olist.db` — confirm no syntax errors and non-empty, plausible results | `sql/*.sql` (5 files) | Each query must return the expected column list from `03_ANALYTICS_SPEC.md`. If a query returns zero rows, treat as a bug, not a fallback case — investigate before continuing. |
| 5 | Write `analytics.py` to execute the 5 SQL queries, apply the RFM segment-labeling logic and the delivery-vs-review t-test (see `03_ANALYTICS_SPEC.md`), and export everything to `outputs/analytics_output.csv` | Load `analytics_output.csv` into the Power BI shell, replacing the Day 3 dummy KPI cards with real metrics | `analytics_output.csv` + Power BI showing real data | **End-of-week checkpoint:** the project must be demoable right now, even if nothing else is built. If this isn't true, do not proceed to Week 2 — spend extra time here first. |

**Expected row counts (approximate, for sanity-checking Day 2's load):** customers ~99,441 · orders ~99,441 · order_items ~112,650 · products ~32,951 · sellers ~3,095 · order_payments ~103,886 · order_reviews ~99,224 (before dedup) · geolocation ~1,000,163 (before aggregation). These are approximate — if actual counts differ by more than ~5%, investigate before proceeding.

---

## Week 2 — Analytics Depth, Seller Scorecard Foreground, Fallback Testing

| Day | Task | Deliverable | Checkpoint |
|---|---|---|---|
| 1 | Polish `analytics.py`: finalize RFM segmentation, cohort retention table, category revenue trends | Enhanced `analytics_output.csv` | None |
| 2 | **Foreground the seller scorecard**: add conditional-formatting-ready fields (rank, late-delivery %, average review score, revenue tier) — this table is the project's hero differentiator, treat it with the same care as the AI layer | Seller scorecard fields finalized in `analytics_output.csv` | None |
| 3 | Write `insights.py`: build the static prompt (exact prompt in `04_AI_LAYER_SPEC.md`), call the LLM API, save to `outputs/insights.json` | Static insights working | Confirm output is 3–5 bullet points, each referencing an actual number from `analytics_output.csv` — if the LLM output is generic or doesn't cite real figures, revise the prompt before proceeding |
| 4 | ⚠️ **CRITICAL CHECKPOINT — Fallback Test.** Implement the caching/fallback logic exactly as specified in `04_AI_LAYER_SPEC.md`. Run `tests/test_fallback.py`, which exercises all 3 cases: normal flow, simulated API failure with cache present, simulated API failure with no cache | All 3 test cases in `test_fallback.py` produce the correct `status` field (`"fresh"`, `"stale"`, `"unavailable"`) and correct display text | **PASS:** all 3 cases correct → proceed. **FAIL:** do not proceed to Day 5 until fixed — this is a hard blocker, not a soft checkpoint, because an untested fallback is equivalent to no fallback |
| 5 | Build `excel/executive_summary.xlsx`: **single pivot table page only** (not a full multi-tab workbook) — pivot on category revenue and seller performance, one chart | `executive_summary.xlsx` | None |

---

## Week 3 — Interactive AI Layer (Stretch Goal, With Pre-Built Plan B)

| Day | Task | Deliverable | Checkpoint |
|---|---|---|---|
| 1–3 | Build `insights_query.py`: interactive Q&A where a user types a business question and receives an LLM answer grounded in `analytics_output.csv` and relevant SQL context (exact spec, prompt template, and grounding approach in `04_AI_LAYER_SPEC.md`) | `insights_query.py` functional in isolation (command-line or notebook test, not yet embedded in Power BI) | Test with at least 5 sample questions from `04_AI_LAYER_SPEC.md` Section 3.2 — each answer must cite specific numbers from the data, not generic text |
| 4 (AM) | ⚠️ **CRITICAL CHECKPOINT — Go/No-Go Decision.** Is `insights_query.py` producing grounded, correct answers to the 5 sample questions? | Decision recorded (in `docs/plan_b_content_check.md` regardless of outcome) | **GO:** proceed to Day 4 PM to integrate into Power BI. **NO-GO:** skip directly to Day 5 Plan B — do not spend Day 4 PM attempting integration if the underlying logic isn't solid yet |
| 4 (PM) | **If GO:** attempt Power BI integration (Python visual or Power Query custom function calling `insights_query.py`). This integration step has its own failure mode — if it does not work cleanly within this half-day, treat it as a NO-GO and fall through to Day 5 Plan B rather than burning Day 5 on it too. **If NO-GO from AM:** use this time instead for the 30-minute Plan B content check (see below), then continue polishing the static insights layer or seller scorecard formatting. | Working AI panel in Power BI, OR early start on Plan B | — |
| 5 | **If AI layer succeeded:** polish the integration — add a text input box, basic error handling for malformed questions. **If Plan B triggered:** elevate the seller scorecard to the dashboard's hero visual (largest visual, first page after the executive summary), add explanatory text: *"An interactive AI query layer was scoped for this phase; this scorecard demonstrates the same grounded-analytics approach it would have used."* Either way: spend 30 minutes explicitly confirming the seller scorecard visuals (built Week 2 Day 2) are demo-ready and record this confirmation in `docs/plan_b_content_check.md` — this check happens regardless of which path was taken. | Hero visual finalized either way | Plan B is a documented, deliberate scope decision — not a failure. State this explicitly in `README.md` if triggered. |

---

## Week 4 — Documentation, Testing, Video, Submission

| Day | Task | Deliverable | Checkpoint |
|---|---|---|---|
| 1 | Write `README.md` (full required structure in `06_TESTING_AND_SUBMISSION.md`). Run the full pipeline end-to-end via `python main.py` from a clean environment | `README.md`, verified clean run | Pipeline must complete with zero unhandled exceptions on a fresh run |
| 2 | Record 5–7 minute walkthrough video (structure in `06_TESTING_AND_SUBMISSION.md`) | `walkthrough.mp4` | None |
| 3 | ⚠️ **Demo rehearsal.** Run the full demo as if presenting live, including deliberately triggering an LLM API failure mid-demo to confirm the fallback UI displays correctly and does not crash the presentation | Rehearsal notes documenting anything that broke | Any issue found here is logged explicitly — do not silently fix without noting what was wrong |
| 4 | **Fix rehearsal issues + polish** (not polish alone — this day exists specifically to address whatever Day 3 surfaced). Apply Power BI visual polish (themes, tooltips, consistent formatting) only after functional issues from rehearsal are resolved | All rehearsal issues resolved, dashboard visually finished | Do not skip straight to visual polish if Day 3 found functional bugs |
| 5 | Buffer day. If Day 4 finished early, use remaining time for final QA. Package and submit. | Final ZIP package | Final checklist in `06_TESTING_AND_SUBMISSION.md` fully checked off |

---

**Continue to `03_ANALYTICS_SPEC.md` for exact SQL and Python logic for every metric referenced above.**
