# 00_POSITIONING_AND_PHILOSOPHY.md — How to Talk About This Project

Read this before `PROJECT.md`. This file has no build instructions — it's entirely about framing, vocabulary, and discipline. It exists because *how the project is described* turns out to matter almost as much as what's built, and it's easy to skip when focused on code.

---

## 1. The Elevator Pitch Rule

Always describe this project as:

> "A Business Analytics System that helps management investigate marketplace performance."

**Never** describe it as any of the following, even though they're all technically true:

- "I analyzed the Olist dataset."
- "I built a Power BI dashboard."
- "I used SQL, Python, and an LLM API."

Those three sentences describe *implementation*. They're what you did, not *why it matters*. A recruiter or interviewer has heard "I built a dashboard" a thousand times — it says nothing about judgment. "A system that helps management investigate marketplace performance" says you understand that the code is in service of a decision, not the point of the exercise.

This applies everywhere: the README opening line, the walkthrough video's first sentence, and how you answer "so what's this project" in conversation. If you catch yourself leading with a tool name, restart the sentence with the business purpose instead.

## 2. Fact Table vs. Dimension Table — Use This Vocabulary Explicitly

This is standard data-warehousing language, and using it correctly (in the README, in code comments, in conversation) signals real understanding of relational design, not just SQL syntax.

| Business Entity | Database Table | Role |
|---|---|---|
| Order / Order Item | `orders`, `order_items` | **Fact table** — stores measurable business events (order value, freight, delivery time, payment value) |
| Customer | `customers` | Dimension — answers "who?" |
| Seller | `sellers` | Dimension — answers "who?" |
| Product | `products` | Dimension — answers "what?" |
| Geolocation | `geolocation` | Dimension — answers "where?" |

**The rule of thumb:** facts answer *how much / how many / when*. Dimensions answer *who / what / where*. Almost every query in this project starts at the `orders`/`order_items` fact table and joins outward to dimensions for context. When documenting a query (in `03_ANALYTICS_SPEC.md` or in code comments), name which table is playing which role — it's a one-line addition that makes the SQL self-explanatory to anyone reviewing it.

## 3. What This Project Explicitly Does NOT Answer

State this plainly in the README (see `06_TESTING_AND_SUBMISSION.md` — add this as a subsection under "What Was Scoped Out"). Naming these limits up front is a credibility move, not a weakness — it preempts the obvious follow-up questions before they're asked, and shows you understand the data's boundaries rather than overclaiming.

The dataset **cannot** support, and this project **will not claim to answer**:

- **True profit** — the data has revenue (price, freight) but no product cost, so margin/profit is not calculable
- **Marketing ROI** — no marketing spend or channel-attribution data exists
- **Customer acquisition cost (CAC)** — no acquisition-channel or spend data
- **Inventory optimization** — no stock-level or replenishment data
- **Supplier performance** — Olist sellers are marketplace merchants, not upstream suppliers; there's no supplier layer in this dataset
- **Employee productivity** — no internal staffing or operations-team data

If a stakeholder (real or hypothetical, e.g. an interviewer) asks about any of these, the correct answer is: "the dataset doesn't support that — here's what it does support instead," not an invented approximation.

## 4. Observation → Insight → Recommendation — Apply This to Every Finding

Every AI-generated insight, every dashboard callout, and every line in the executive summary should be classifiable into exactly one of these three levels. Mixing them together (stating an opinion as if it were a fact) is the most common way analytics writing loses credibility.

| Level | Definition | Example |
|---|---|---|
| **Observation** | A factual statement, no interpretation | "Revenue increased 12% compared to the previous month." |
| **Insight** | Explains *why* the observation matters, still evidence-bound | "Growth was concentrated in two categories; several others stayed flat." |
| **Recommendation** | Suggests an action, always follows evidence, never precedes it | "Increase promotional focus on the two strongest categories; investigate why the flat ones aren't moving." |

**Hard rule: recommendations never skip the evidence step.** The dashboard and the AI insight layer should never output something like "Close Seller X." Instead, the correct output is: *"Seller X has a late-delivery rate of 22% (vs. 8% marketplace average) and an average review score of 2.9 (vs. 4.1 average) — this seller warrants operational review."* Evidence first, human decides second. This exact distinction is what separates a decision-support tool from a tool that oversteps its role — and it's also the safer, more defensible thing to actually ship.

This structure should shape the LLM prompt in `04_AI_LAYER_SPEC.md` directly (see the updated prompt template there) — insights should be written as Observation+Insight pairs, not bare recommendations.

## 5. AI Collaboration Boundaries (For Antigravity and Any AI-Assisted Work)

These boundaries apply to any AI tool used during the build — including Antigravity itself, and including the LLM calls the finished system makes internally (Layer 3).

**AI (including Antigravity) may:**
- Explain pandas/SQL/Power BI mechanics
- Debug code and suggest structural improvements
- Draft boilerplate, tests, and documentation scaffolding
- Summarize *already-validated* KPIs into readable prose (this is Layer 3's actual job)

**AI (including Antigravity) must NOT:**
- Invent business rules for how missing data should be handled — every cleaning decision (drop, retain, impute) is a business judgment call the builder makes explicitly and documents, not something inferred silently
- Invent KPIs that aren't in `03_ANALYTICS_SPEC.md` — if a new metric seems useful mid-build, flag it as a proposal, don't silently add it to the pipeline
- Generate business conclusions without evidence — every AI-written insight must trace back to an actual number in `summary_stats.json`, per the existing rule in `04_AI_LAYER_SPEC.md`
- Approximate or estimate any of the six things listed in Section 3 above (profit, CAC, etc.) even when asked to "just give a rough sense" — decline and explain the data doesn't support it, per Section 3

If Antigravity encounters an ambiguous cleaning decision not already covered in `PROJECT.md` Section 6.3's data-quirks table, the correct behavior is to document the ambiguity in `docs/known_caveats.md` and proceed with the most conservative interpretation (retain data, don't drop) — not to silently decide and move on.

---

**Continue to `PROJECT.md` for the technical build specification.**
