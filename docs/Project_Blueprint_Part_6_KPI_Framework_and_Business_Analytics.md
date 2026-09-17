# Marketplace Performance Analytics System

# Project Blueprint --- Part 6

## KPI Framework & Business Analytics Planning (v1.0)

> Purpose
>
> This document defines **what success looks like** for the business.
> Before writing SQL queries or building dashboards, we must decide
> which metrics matter, why they matter, and how they support
> decision-making.

------------------------------------------------------------------------

# 1. What is a KPI?

A Key Performance Indicator (KPI) is a measurable value that tells a
business whether it is progressing toward an objective.

A KPI is **not** simply a number.

Example:

Number of Orders = Metric

Monthly Order Growth Rate = KPI

Because growth helps management evaluate business performance.

------------------------------------------------------------------------

# 2. Project Philosophy

The project does not answer random questions.

Every SQL query, Python notebook, and dashboard visual must support at
least one KPI.

Business Objective ↓

Business Question ↓

KPI ↓

SQL / Python ↓

Dashboard ↓

Recommendation

------------------------------------------------------------------------

# 3. Business Objectives

This project focuses on four business domains:

1.  Sales Performance
2.  Customer Behaviour
3.  Seller Performance
4.  Operational Performance

Each domain has its own KPIs.

------------------------------------------------------------------------

# 4. Sales KPIs

Purpose: Understand marketplace growth.

KPIs:

-   Total Revenue
-   Number of Orders
-   Average Order Value (AOV)
-   Monthly Revenue Trend
-   Revenue by Category
-   Revenue by Seller
-   Revenue by State

Questions:

-   Which categories generate the most revenue?
-   Which regions contribute the most sales?
-   Is revenue growing consistently?

------------------------------------------------------------------------

# 5. Customer KPIs

Purpose: Understand customer behaviour.

KPIs:

-   Total Customers
-   New Customers
-   Repeat Customers
-   Average Orders per Customer
-   Customer Geographic Distribution
-   Average Review Score

Questions:

-   Are customers returning?
-   Which regions contain the largest customer base?
-   Which customers contribute the highest order value?

Note: Version 1 uses review scores instead of review text.

------------------------------------------------------------------------

# 6. Seller KPIs

Purpose: Measure marketplace seller health.

KPIs:

-   Orders per Seller
-   Revenue per Seller
-   Average Seller Rating
-   Average Delivery Time
-   Seller Revenue Share

Questions:

-   Which sellers generate the highest revenue?
-   Which sellers receive lower ratings?
-   Which sellers require operational attention?

------------------------------------------------------------------------

# 7. Operations KPIs

Purpose: Understand operational efficiency.

KPIs:

-   Average Delivery Duration
-   On-time Deliveries (where measurable)
-   Freight Value
-   Payment Method Distribution
-   Order Status Distribution

Questions:

-   Which states experience slower deliveries?
-   Which payment methods dominate?
-   Where are operational bottlenecks?

------------------------------------------------------------------------

# 8. KPI Design Principles

Every KPI must satisfy:

-   Clearly defined
-   Repeatable
-   Business relevant
-   Derived from trustworthy data
-   Explainable to managers

Avoid vanity metrics.

------------------------------------------------------------------------

# 9. KPI Ownership

Executive Dashboard

-   Revenue
-   Orders
-   Customers
-   Ratings

Sales Module

-   Category Revenue
-   Seller Revenue
-   Regional Revenue

Operations Module

-   Delivery Time
-   Freight
-   Order Status

Customer Module

-   Customer Distribution
-   Repeat Behaviour
-   Satisfaction

------------------------------------------------------------------------

# 10. Mapping KPIs to Technology

Excel

-   Initial exploration

SQL

-   KPI calculation
-   Aggregation
-   Business queries

Python

-   Validation
-   Additional calculations
-   Visual exploration

Power BI

-   Presentation
-   Drill-down
-   Executive reporting

------------------------------------------------------------------------

# 11. What We Will NOT Measure

The dataset does not support:

-   True Profit
-   Marketing ROI
-   Customer Acquisition Cost
-   Inventory Turnover
-   Supplier KPIs

Do not invent these metrics.

------------------------------------------------------------------------

# 12. Recommendation Framework

Every recommendation should follow:

Observation ↓

Evidence ↓

Business Impact ↓

Recommendation

Example

Observation: Delivery time is highest in Region X.

Evidence: Average delivery duration is 40% higher than the marketplace
average.

Business Impact: Lower customer satisfaction.

Recommendation: Review logistics partners serving Region X.

------------------------------------------------------------------------

# 13. Deliverables

-   KPI Catalogue
-   KPI Definitions
-   SQL Mapping
-   Dashboard Mapping
-   Recommendation Framework

------------------------------------------------------------------------

# 14. Exit Criteria

Proceed to SQL implementation only when:

✓ Every KPI has a business purpose.

✓ Every KPI has a calculation method.

✓ Every KPI supports at least one business question.

✓ Every dashboard visual can be linked to a KPI.

------------------------------------------------------------------------

# Next Blueprint

Part 7 --- SQL Analytics Strategy

Topics:

-   SQL development workflow
-   Business query library
-   CTEs
-   Window functions
-   Validation strategy
-   Query organization
-   SQL coding standards
-   Mapping business questions to SQL
