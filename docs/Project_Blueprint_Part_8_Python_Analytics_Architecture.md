# Marketplace Performance Analytics System

# Project Blueprint --- Part 8

## Python Analytics Architecture & Analytical Engine (v1.0)

> **Purpose**
>
> SQL answers business questions by querying the database. Python
> extends those answers into reusable analytical workflows, automation,
> validation, reporting, and business storytelling.
>
> This document defines how Python will be used in the project and,
> equally importantly, what Python will **not** be responsible for.

------------------------------------------------------------------------

# 1. Why Python?

Python is not replacing SQL.

SQL is optimized for:

-   Joining tables
-   Filtering
-   Aggregation
-   Retrieving structured business data

Python is optimized for:

-   Data manipulation
-   Reusable functions
-   Statistical summaries
-   Automation
-   Report generation
-   Exporting data
-   Building an analytics pipeline

Use the right tool for the right task.

------------------------------------------------------------------------

# 2. Responsibilities

## SQL Owns

-   Data retrieval
-   Joins
-   KPIs
-   Views
-   Business aggregations

## Python Owns

-   Data cleaning pipeline
-   Data validation
-   Advanced calculations
-   KPI verification
-   Business analysis modules
-   Charts for exploration
-   Exporting outputs
-   Automation

## Power BI Owns

-   Interactive dashboards
-   Executive presentation
-   Drill-down analysis

------------------------------------------------------------------------

# 3. Architecture

Raw CSV ↓

Python ETL

↓

PostgreSQL

↓

SQL

↓

Python Analytics

↓

Business Insights

↓

Power BI

Python sits between engineering and business intelligence.

------------------------------------------------------------------------

# 4. Project Structure

analytics/

sales.py

customers.py

sellers.py

operations.py

kpi_engine.py

report_builder.py

utils.py

Each file has one responsibility.

Avoid one giant notebook.

------------------------------------------------------------------------

# 5. Development Philosophy

Every script should answer one question.

Bad

analysis.py

Good

seller_analysis.py

customer_analysis.py

sales_analysis.py

This improves readability and maintenance.

------------------------------------------------------------------------

# 6. Coding Standards

Every module should contain:

Purpose

Inputs

Outputs

Dependencies

Functions

Validation

Avoid writing executable code at the top level.

Use functions.

Keep logic modular.

------------------------------------------------------------------------

# 7. Sales Analytics Module

Responsibilities:

-   Revenue trends
-   Monthly growth
-   Category contribution
-   Regional performance
-   Seller contribution
-   Average order value

Expected outputs:

Tables

CSV exports

Exploratory charts

Business observations

------------------------------------------------------------------------

# 8. Customer Analytics Module

Responsibilities:

-   Customer counts
-   Repeat behaviour
-   Geographic distribution
-   Review score summaries

Potential analyses:

Top customers

Orders per customer

Customer segmentation (simple RFM if feasible)

------------------------------------------------------------------------

# 9. Seller Analytics Module

Responsibilities:

-   Seller rankings
-   Revenue contribution
-   Delivery performance
-   Review score summaries

Important:

Version 1 performs descriptive analytics.

No predictive seller modelling.

------------------------------------------------------------------------

# 10. Operations Module

Responsibilities:

Delivery duration

Order status

Freight analysis

Payment methods

Regional logistics

Goal:

Identify operational bottlenecks.

------------------------------------------------------------------------

# 11. KPI Engine

The KPI engine centralises metric calculations.

Instead of calculating revenue five different ways, define one trusted
function.

Benefits:

Consistency

Maintainability

Validation

Reusability

------------------------------------------------------------------------

# 12. Validation Philosophy

Every Python output should be checked against SQL.

Example:

SQL Revenue

=

Python Revenue

If results differ:

Investigate.

Never assume Python is correct.

------------------------------------------------------------------------

# 13. Error Handling

Handle:

Missing files

Incorrect datatypes

Empty datasets

Unexpected NULL values

Invalid dates

Errors should be descriptive.

------------------------------------------------------------------------

# 14. Logging

Major pipeline steps should print progress.

Examples:

Loading data...

Cleaning orders...

Validating dates...

Export complete.

This makes debugging easier.

------------------------------------------------------------------------

# 15. AI Usage Guidelines

Use AI for:

Understanding pandas

Debugging

Improving readability

Explaining errors

Do NOT use AI to:

Invent KPIs

Invent business conclusions

Guess cleaning rules

Write reports without evidence

Business thinking remains your responsibility.

------------------------------------------------------------------------

# 16. Deliverables

analytics/

sales.py

customers.py

sellers.py

operations.py

kpi_engine.py

report_builder.py

Documentation for each module

Validation outputs

------------------------------------------------------------------------

# 17. Exit Criteria

Proceed to dashboard development only when:

✓ SQL and Python outputs agree.

✓ KPIs are validated.

✓ Each analytics module runs independently.

✓ Reports can be regenerated automatically.

------------------------------------------------------------------------

# 18. Transition to Part 9

The next blueprint covers Power BI.

Topics include:

-   Dashboard philosophy
-   Executive storytelling
-   Page design
-   KPI cards
-   Slicers
-   Drill-through
-   Visual selection
-   Dashboard validation
-   Presentation strategy
