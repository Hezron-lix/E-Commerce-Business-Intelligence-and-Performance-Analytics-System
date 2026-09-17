# Marketplace Performance Analytics System

# Project Blueprint --- Part 2

## Business Understanding, Stakeholders, Scope & Success Criteria (v1.0)

> **Purpose**
>
> This document defines the business problem before any technical work
> begins. A successful analytics project starts with understanding *why*
> the business needs a solution. SQL, Python and Power BI are
> implementation tools---not the project itself.

------------------------------------------------------------------------

# 1. The Mindset

This project should always be explained like this:

> "I built a Business Analytics System that helps management investigate
> marketplace performance."

Never explain it as:

-   "I analysed the Olist dataset."
-   "I built a dashboard."
-   "I used SQL and Python."

Those describe implementation, not purpose.

------------------------------------------------------------------------

# 2. Business Scenario

Imagine a medium-to-large online marketplace.

The company connects:

-   Customers
-   Sellers
-   Products
-   Payments
-   Logistics partners

Every day thousands of transactions are generated.

The company already stores data, but information is fragmented across
multiple tables and operational systems.

Managers spend significant time manually preparing reports before they
can even begin analysing performance.

The company therefore asks the Analytics Team to design a repeatable
analytics solution.

------------------------------------------------------------------------

# 3. The Real Problem

The problem is NOT "we don't have dashboards."

The problem is:

-   Data exists.
-   Reports exist.
-   Questions still require manual investigation.

Examples:

"Why are ratings lower in some regions?"

"Which sellers require operational attention?"

"Which categories contribute most revenue?"

"What KPIs should executives monitor every month?"

------------------------------------------------------------------------

# 4. Why Existing Systems Are Not Enough

Typical workflow inside many organisations:

ERP ↓

CSV Export

↓

Excel

↓

Manual Cleaning

↓

Pivot Tables

↓

PowerPoint

↓

Management Meeting

Problems:

-   repetitive
-   inconsistent
-   time consuming
-   difficult to reproduce
-   difficult to validate

This project replaces the manual workflow with a structured analytics
workflow.

------------------------------------------------------------------------

# 5. Proposed Solution

The Marketplace Performance Analytics System performs five logical
functions.

1.  Understand raw data.
2.  Prepare analytics-ready data.
3.  Store data in a relational database.
4.  Generate business KPIs.
5.  Present findings for decision making.

The emphasis is repeatability rather than one-time analysis.

------------------------------------------------------------------------

# 6. Stakeholders

## Executive Leadership

Needs: - overall marketplace health - strategic KPIs - trends -
recommendations

Questions: - Is the marketplace improving? - Which areas require
investment? - Which areas require intervention?

------------------------------------------------------------------------

## Business Intelligence Manager

Needs: - reliable reporting - consistent KPI definitions - trustworthy
data

Questions: - Are reports reproducible? - Are KPIs calculated
consistently?

------------------------------------------------------------------------

## Marketplace Operations Manager

Needs: - operational efficiency

Questions: - Where are delivery delays occurring? - Which operational
issues affect customers?

------------------------------------------------------------------------

## Seller Success Team

Needs: - seller performance

Questions: - Which sellers consistently underperform? - Which sellers
receive poor ratings? - Which sellers require operational support?

------------------------------------------------------------------------

## Customer Experience Team

Needs: - customer satisfaction indicators

Important:

Version 1 measures customer satisfaction using **review scores**.

Portuguese review text is NOT required for the core project.

Questions:

-   Which categories receive lower ratings?
-   Do delivery delays correlate with lower ratings?
-   Which regions show weaker customer experience?

------------------------------------------------------------------------

# 7. Business Objectives

Primary Objective

Build an end-to-end analytics workflow capable of transforming
marketplace transaction data into actionable business intelligence.

Secondary Objectives

-   Learn industry analytics workflow.
-   Practice SQL.
-   Practice Python.
-   Practice PostgreSQL.
-   Practice Power BI.
-   Build a portfolio-quality project.

------------------------------------------------------------------------

# 8. Success Criteria

The project succeeds if a manager can answer the following without
manually opening CSV files.

Sales

-   Revenue trend
-   Category performance
-   Regional performance

Customers

-   Customer distribution
-   Repeat purchase behaviour
-   Satisfaction score

Sellers

-   Revenue contribution
-   Average ratings
-   Delivery performance

Operations

-   Delivery duration
-   Freight trends
-   Order status
-   Payment behaviour

Management

-   Top opportunities
-   Operational bottlenecks
-   Recommended actions

------------------------------------------------------------------------

# 9. Scope Definition

## Included

Business understanding

Data understanding

Data cleaning

Relational modelling

SQL analytics

Python analytics

Business KPIs

Power BI dashboards

Business recommendations

Documentation

------------------------------------------------------------------------

## Explicitly Excluded (Version 1)

Forecasting

Real-time streaming

Kafka

Spark

Docker

Airflow

ML pipelines

Production APIs

Complex NLP

These exclusions are deliberate.

Version 1 prioritises depth of analytics over breadth of technologies.

------------------------------------------------------------------------

# 10. Business Questions

Every SQL query, KPI and dashboard visual must answer one of these
questions.

Sales

-   How has revenue changed over time?
-   Which product categories contribute most?
-   Which regions generate highest revenue?

Customers

-   Who are our highest-value customers?
-   How frequently do customers purchase?
-   How satisfied are customers?

Sellers

-   Which sellers contribute most revenue?
-   Which sellers have operational problems?
-   Which sellers receive lower ratings?

Operations

-   What is the average delivery time?
-   Which regions experience delays?
-   Which payment methods dominate?

Management

-   What should be investigated first?
-   What evidence supports the recommendation?

------------------------------------------------------------------------

# 11. Risks Identified Before Development

Risk 1 True profit cannot be calculated.

Reason: Dataset contains revenue but not product cost.

Mitigation: Focus on revenue and operational KPIs.

------------------------------------------------------------------------

Risk 2 Portuguese review text.

Mitigation: Use numeric review scores in Version 1. Treat NLP as an
optional enhancement.

------------------------------------------------------------------------

Risk 3 Sparse seller activity.

Mitigation: Avoid predictive seller modelling. Focus on descriptive
analytics.

------------------------------------------------------------------------

Risk 4 Scope creep.

Mitigation: Every new feature must answer: 'Does this improve the
business decision-making process?'

If not, postpone it.

------------------------------------------------------------------------

# 12. Definition of Done

The project is complete when:

✓ Raw data can be imported.

✓ Data can be cleaned reproducibly.

✓ Database can be rebuilt.

✓ KPIs can be recalculated.

✓ Business questions can be answered.

✓ Dashboard communicates findings.

✓ Recommendations are evidence-based.

If one of these is missing, the project is not finished.

------------------------------------------------------------------------

# 13. Transition to Blueprint Part 3

Only after the business problem is fully understood should
implementation begin.

The next document will cover:

-   Complete Olist dataset walkthrough
-   Every table explained
-   Primary and foreign keys
-   Relationship analysis
-   Data dictionary
-   Dataset limitations
-   Why each table exists
-   Which tables will actually be used
-   Phase 0 Business & Data Understanding in implementation detail
