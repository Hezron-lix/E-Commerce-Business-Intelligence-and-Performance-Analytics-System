# Marketplace Performance Analytics System

# Project Blueprint --- Part 7

## SQL Analytics Strategy & Business Query Framework (v1.0)

> **Purpose**
>
> SQL is the heart of this project.
>
> Power BI only visualizes data. Python helps automate and analyze data.
>
> SQL is where business questions become answers.
>
> This document defines **how analytical thinking is translated into
> SQL**, how queries should be written, organized, validated and
> maintained.

------------------------------------------------------------------------

# 1. SQL is NOT Programming

One of the biggest misconceptions students have is that SQL is simply
another programming language.

It isn't.

SQL is a language for asking questions about data.

Every SQL query should answer a business question.

Never write SQL because you want to practice SQL.

Write SQL because management wants an answer.

------------------------------------------------------------------------

# 2. Business Question → SQL Workflow

Every analysis follows the exact same lifecycle.

    Business Problem
            │
            ▼
    Business Question
            │
            ▼
    Identify Required Tables
            │
            ▼
    Understand Relationships
            │
            ▼
    Write SQL
            │
            ▼
    Validate Results
            │
            ▼
    Business Insight
            │
            ▼
    Dashboard / Recommendation

Notice something important.

SQL is **not** the first step.

Understanding the business question is.

------------------------------------------------------------------------

# 3. SQL Development Philosophy

Never begin with:

> "Let's write a query."

Instead ask:

> "What decision is someone trying to make?"

Example:

Bad

> Show every seller.

Good

> Which sellers contribute the highest revenue?

Bad

> Count customers.

Good

> Which states contain the largest customer base?

------------------------------------------------------------------------

# 4. SQL Folder Structure

    sql/

    schema.sql

    load_tables.sql

    views.sql

    business_queries.sql

    validation_queries.sql

    README.md

Each file has a single responsibility.

------------------------------------------------------------------------

# 5. Query Categories

Instead of random SQL files, every query belongs to one category.

## Sales

Examples

Monthly revenue

Revenue by category

Revenue by seller

Revenue by state

Average order value

------------------------------------------------------------------------

## Customers

Customer count

Repeat customers

Orders per customer

Geographic distribution

Average review score

------------------------------------------------------------------------

## Sellers

Revenue contribution

Average ratings

Orders handled

Delivery duration

Seller ranking

------------------------------------------------------------------------

## Operations

Order status

Delivery time

Payment methods

Freight analysis

------------------------------------------------------------------------

## Validation

Null checks

Duplicate checks

Relationship checks

Missing foreign keys

Unexpected values

------------------------------------------------------------------------

# 6. SQL Standards

Every query should be readable.

Example principles

Use aliases

    orders AS o
    customers AS c

Never

    SELECT *

Always select required columns.

Indent joins.

Comment complex calculations.

Use meaningful aliases.

Group related logic.

SQL should read like a story.

------------------------------------------------------------------------

# 7. Query Development Process

Step 1

Understand the business question.

Step 2

Sketch required tables.

Step 3

Sketch joins.

Step 4

Write the simplest possible query.

Step 5

Validate row counts.

Step 6

Add calculations.

Step 7

Validate again.

Step 8

Interpret results.

------------------------------------------------------------------------

# 8. SQL Validation

Every query should answer:

Did I accidentally duplicate rows?

Did my join increase row count?

Did I lose records?

Do totals match expectations?

Never trust SQL because it runs.

Trust SQL because it has been validated.

------------------------------------------------------------------------

# 9. SQL Objects We'll Use

Tables

Views

CTEs

Window Functions

CASE Statements

Aggregations

Subqueries (where appropriate)

The goal is not to use every SQL feature.

The goal is to use the simplest feature that solves the problem
correctly.

------------------------------------------------------------------------

# 10. Planned Business Questions

The project should answer questions such as:

## Sales

How has revenue changed over time?

Which categories generate the highest revenue?

Which states contribute most sales?

Which sellers generate the most revenue?

------------------------------------------------------------------------

## Customers

How many unique customers exist?

Which customers purchase repeatedly?

Where are customers located?

What is the average customer rating?

------------------------------------------------------------------------

## Sellers

Who are the top-performing sellers?

Which sellers receive lower ratings?

Which sellers have longer delivery times?

------------------------------------------------------------------------

## Operations

How long do deliveries take?

Which order statuses occur most often?

Which payment methods dominate?

------------------------------------------------------------------------

# 11. SQL vs Python

Many beginners calculate everything in Python.

That is not our approach.

SQL should perform:

-   filtering
-   joins
-   aggregations
-   KPI calculations

Python should perform:

-   additional analytics
-   statistical exploration
-   automation
-   report generation

Power BI should perform:

-   presentation

Each tool has one responsibility.

------------------------------------------------------------------------

# 12. Common SQL Mistakes

Joining on names instead of IDs.

Using SELECT \*.

Ignoring NULL values.

Hardcoding filters.

Writing one enormous query.

Skipping validation.

Ignoring business meaning.

------------------------------------------------------------------------

# 13. Deliverables

At the end of this phase we should have:

✓ schema.sql

✓ business_queries.sql

✓ views.sql

✓ validation_queries.sql

✓ SQL documentation

✓ Query catalogue

------------------------------------------------------------------------

# 14. Exit Criteria

The SQL phase is complete when:

Every KPI can be calculated.

Every business question has at least one SQL query.

Every query is validated.

Every dashboard requirement has supporting SQL.

------------------------------------------------------------------------

# 15. Interview Readiness

After completing this phase you should comfortably explain:

-   Why SQL is used before Power BI.
-   Why joins are necessary.
-   Why normalization matters.
-   Why some calculations belong in SQL instead of Python.
-   How you validated your queries.
-   How your SQL supports business decisions.

These explanations are often more valuable in interviews than simply
writing the query.

------------------------------------------------------------------------

# 16. Transition to Part 8

The next blueprint covers Python Analytics.

Topics include:

-   Project architecture
-   pandas workflow
-   Analytical modules
-   Feature engineering
-   KPI validation
-   Statistical summaries
-   Report generation
-   Folder organization
-   Coding standards
-   Unit testing philosophy
