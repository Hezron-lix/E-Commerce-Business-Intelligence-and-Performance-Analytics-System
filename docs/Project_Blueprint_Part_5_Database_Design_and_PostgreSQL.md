# Marketplace Performance Analytics System

# Project Blueprint --- Part 5

## Database Design, PostgreSQL & SQL Foundation (v1.0)

> Purpose:
>
> This document explains how the analytical database will be designed,
> why each table exists, how the tables relate to one another, and the
> philosophy behind writing SQL for business analytics rather than
> simply retrieving data.

------------------------------------------------------------------------

# 1. Why a Database?

Raw CSV files are excellent for storage but poor for analysis.

A relational database allows us to:

-   connect business entities
-   enforce relationships
-   write reusable SQL
-   calculate KPIs consistently
-   support dashboards

The database becomes the **single source of truth** for every analysis.

------------------------------------------------------------------------

# 2. Business Entity vs Database Table

Every table represents a real business object.

  Business Entity   Database Table
  ----------------- ----------------
  Customer          customers
  Seller            sellers
  Product           products
  Order             orders
  Purchased Item    order_items
  Payment           order_payments
  Review            order_reviews

Before creating a table ask:

**"What real-world object does this represent?"**

------------------------------------------------------------------------

# 3. Fact Table vs Dimension Tables

## Fact Table

A fact table stores measurable business events.

For this project:

**orders** (with order_items) forms the analytical center because almost
every KPI traces back to an order.

Examples of facts:

-   order value
-   freight value
-   delivery time
-   payment value

## Dimension Tables

Dimension tables provide context.

Examples:

-   customers
-   sellers
-   products
-   geolocation

Dimensions answer questions like:

-   Who?
-   What?
-   Where?

Facts answer:

-   How much?
-   How many?
-   When?

------------------------------------------------------------------------

# 4. Database Relationships

Conceptually:

Customer → Orders

Orders → Order Items

Order Items → Products

Order Items → Sellers

Orders → Payments

Orders → Reviews

Most SQL queries begin with Orders and progressively join outward.

------------------------------------------------------------------------

# 5. Primary Keys

Every table must have a unique identifier.

Examples:

customers.customer_id

orders.order_id

products.product_id

sellers.seller_id

Primary keys:

-   uniquely identify rows
-   prevent duplicates
-   support joins

Never join on descriptive text if a key exists.

------------------------------------------------------------------------

# 6. Foreign Keys

Foreign keys represent relationships.

Example:

orders.customer_id

references

customers.customer_id

Benefits:

-   maintain referential integrity
-   simplify joins
-   prevent orphan records

------------------------------------------------------------------------

# 7. Normalisation

Version 1 follows a normalized relational design.

Advantages:

-   reduced redundancy
-   easier maintenance
-   realistic SQL practice

We intentionally avoid denormalising because learning joins is one of
the goals of the project.

------------------------------------------------------------------------

# 8. SQL Philosophy

Every SQL query should answer a business question.

Bad:

"Show every order."

Good:

"What are the top 10 categories by revenue this quarter?"

Bad:

"Count sellers."

Good:

"Which sellers contribute the highest share of marketplace revenue?"

Business question first.

SQL second.

------------------------------------------------------------------------

# 9. Planned SQL Topics

The project should naturally use:

-   SELECT
-   WHERE
-   ORDER BY
-   GROUP BY
-   HAVING
-   INNER JOIN
-   LEFT JOIN
-   CASE
-   Common Table Expressions (CTEs)
-   Window Functions
-   Views

Not because they are advanced, but because they solve genuine business
questions.

------------------------------------------------------------------------

# 10. Planned Database Objects

Schema

Tables

Views

Business Query Library

Views will encapsulate commonly used business calculations so Power BI
can reuse them.

------------------------------------------------------------------------

# 11. Data Integrity Checks

Before analytics begins verify:

✓ No duplicate primary keys

✓ Foreign keys match parent tables

✓ Expected row counts

✓ Date fields imported correctly

✓ Numeric columns stored as numeric

------------------------------------------------------------------------

# 12. Common Beginner Mistakes

-   Joining on names instead of IDs
-   Using SELECT \*
-   Ignoring NULL values
-   Hardcoding business logic repeatedly
-   Writing one massive SQL query instead of building it step-by-step
-   Forgetting to validate intermediate results

------------------------------------------------------------------------

# 13. Deliverables

By the end of this phase:

-   PostgreSQL database
-   schema.sql
-   table creation scripts
-   relationship diagram
-   SQL views
-   initial business query library

------------------------------------------------------------------------

# 14. Exit Criteria

Proceed to Python analytics only when:

-   database rebuild succeeds
-   joins work correctly
-   relationships are validated
-   first business KPIs can be calculated entirely in SQL

------------------------------------------------------------------------

# Next Blueprint

Part 6 --- KPI Framework & Business Analytics Planning

Topics include:

-   KPI definitions
-   business metrics
-   executive questions
-   analysis modules
-   mapping KPIs to SQL and Python
-   dashboard planning
