# Marketplace Performance Analytics System

# Project Blueprint --- Part 3

## Dataset Strategy, Olist Deep Dive & Phase 0 (v1.0)

> **Purpose**
>
> Before writing SQL or Python, an analyst must understand the data.
> This document explains why the Olist dataset was selected, what every
> important table represents, how the tables relate, what the dataset
> can and cannot answer, and exactly what should happen during Phase 0.

------------------------------------------------------------------------

# 1. Why Olist?

The project is **not** an Olist analysis.

Olist is a **case study dataset** selected because it best supports an
end-to-end Business Analytics workflow.

Selection criteria:

-   Multiple related tables
-   Transaction-level data
-   Customer dimension
-   Seller dimension
-   Product dimension
-   Payment information
-   Review scores
-   Operational timestamps
-   Enough data for SQL, Python and Power BI

------------------------------------------------------------------------

# 2. Alternatives Considered

  Dataset          Why Rejected
  ---------------- ------------------------------------------------------
  Yelp             No transactional sales or seller operations
  Google Reviews   Reviews only, weak BI coverage
  Instacart        Strong transactions but no seller dimension
  Walmart M5       Excellent forecasting, limited marketplace analytics
  Superstore       Too small and overused

Olist offered the best balance for the project objectives.

------------------------------------------------------------------------

# 3. Phase 0 Objective

Phase 0 is **Business & Data Understanding**.

It is NOT coding.

It is NOT cleaning.

It is NOT building dashboards.

The goal is to become familiar with the business domain and understand
how the raw data represents real marketplace operations.

Deliverables:

-   Data Dictionary
-   Relationship Sketch
-   Notes on data quality
-   Questions for investigation

------------------------------------------------------------------------

# 4. Dataset Overview

The dataset contains separate CSV files representing different business
entities.

Core entities:

-   Customers
-   Orders
-   Order Items
-   Products
-   Sellers
-   Payments
-   Reviews
-   Geolocation
-   Product Category Translation

These tables together simulate a transactional marketplace database.

------------------------------------------------------------------------

# 5. Tables Explained

## Orders

Represents one purchase made by one customer.

Important columns:

-   order_id
-   customer_id
-   order_status
-   purchase_timestamp
-   delivered_customer_date

Business meaning:

The Orders table is the centre of the entire dataset.

Almost every business question eventually joins through Orders.

------------------------------------------------------------------------

## Customers

Represents marketplace customers.

Important columns:

-   customer_id
-   customer_unique_id
-   customer_state
-   customer_city

Business questions:

-   Where are customers located?
-   Which states contribute most orders?
-   How many repeat customers exist?

------------------------------------------------------------------------

## Sellers

Represents merchants selling on the marketplace.

Business questions:

-   Which sellers contribute highest revenue?
-   Which sellers have lower ratings?
-   Which sellers experience operational issues?

------------------------------------------------------------------------

## Order Items

Represents products inside an order.

Important because:

One order may contain multiple products.

Business questions:

-   Revenue by category
-   Revenue by seller
-   Average basket composition

------------------------------------------------------------------------

## Products

Contains product metadata.

Useful for:

-   Category analysis
-   Product distribution
-   Category-level KPIs

------------------------------------------------------------------------

## Payments

Contains payment transactions.

Business questions:

-   Preferred payment methods
-   Installment usage
-   Payment value

------------------------------------------------------------------------

## Reviews

Contains:

-   review_score
-   review title
-   review text

Important decision:

Version 1 uses only **review_score**.

Reason:

The review text is Portuguese and sentiment analysis is outside the core
scope.

------------------------------------------------------------------------

## Geolocation

Supports:

-   Geographic analysis
-   Regional dashboards

Not every analysis requires this table.

------------------------------------------------------------------------

# 6. Relationship Understanding

Think of the database like this:

Customer ↓

Order ↓

Order Items ↓

Product

and

Order ↓

Payments

and

Order ↓

Reviews

and

Order Items ↓

Seller

This mental model should be understood before writing SQL.

------------------------------------------------------------------------

# 7. Questions the Dataset CAN Answer

Sales

-   Revenue trend
-   Orders over time
-   Category performance

Customers

-   Geographic distribution
-   Purchase behaviour
-   Review score trends

Sellers

-   Revenue contribution
-   Ratings
-   Delivery performance

Operations

-   Delivery duration
-   Payment methods
-   Order status

------------------------------------------------------------------------

# 8. Questions the Dataset CANNOT Answer

The following are impossible without making assumptions:

-   True profit
-   Marketing ROI
-   Customer acquisition cost
-   Inventory optimisation
-   Supplier performance
-   Employee productivity

The project must never claim to answer these.

------------------------------------------------------------------------

# 9. Data Quality Issues Expected

During exploration expect to find:

-   Missing values
-   Null delivery dates
-   Cancelled orders
-   Multiple payments for one order
-   Multiple items within one order
-   Category translation requirements
-   Timestamp formatting issues

These are not errors in the project.

They are realistic business data problems.

------------------------------------------------------------------------

# 10. Manual Exploration Checklist

Before opening Python:

□ Open every CSV in Excel

□ Count rows

□ Observe column names

□ Identify IDs

□ Identify possible primary keys

□ Guess relationships

□ Identify missing values

□ Record observations in an analyst journal

Only after completing this should implementation begin.

------------------------------------------------------------------------

# 11. Phase 0 Outputs

By the end of Phase 0 you should have:

-   Data Dictionary
-   Initial ER sketch
-   Business glossary
-   Dataset observations
-   Candidate KPIs
-   Candidate business questions

No code is required for Phase 0 success.

------------------------------------------------------------------------

# 12. Transition to Part 4

The next blueprint begins implementation.

Topics:

-   Project folder structure
-   Development environment
-   Git workflow
-   Excel exploration
-   Python preprocessing pipeline
-   Data cleaning philosophy
-   ETL architecture
-   PostgreSQL loading strategy
