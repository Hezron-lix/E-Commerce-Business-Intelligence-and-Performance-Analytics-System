# Marketplace Performance Analytics System

# Project Blueprint --- Part 4

## Data Engineering, ETL & Data Preparation (v1.0)

> Purpose: Define how raw business data becomes analytics-ready data.

# 1. Why Data Engineering Comes First

Dashboards, SQL queries and KPIs are only as good as the data underneath
them.

The objective of this phase is to build a repeatable pipeline that
converts raw CSV files into a trusted analytical database.

## Core Principle

**Do not automate what you do not understand.**

Discover every issue manually before writing Python.

# 2. ETL Workflow

Raw CSV Files → Excel Exploration → Business Understanding → Python
Cleaning → Data Validation → Processed Dataset → PostgreSQL → SQL
Analytics

Every run should produce the same result.

# 3. Project Structure

data/ raw/ processed/

etl/ clean_data.py validate_data.py load_database.py

sql/ docs/

Raw data is never modified.

# 4. Manual Exploration

Before coding:

-   Open every CSV
-   Count rows
-   Understand each column
-   Identify IDs
-   Sketch relationships
-   Record missing values
-   Keep an analyst journal

# 5. Cleaning Categories

## Missing Values

Decide whether each missing value should be: - retained - removed -
replaced

Every decision must be documented.

## Data Types

Convert text dates, numeric fields and categories into appropriate
formats.

## Duplicate Investigation

Never delete duplicates blindly.

Determine whether they represent: - duplicate records - multiple
payments - multiple order items - legitimate business events

## Standardisation

Standardise: - dates - text casing - category names

# 6. Validation

After cleaning verify:

-   row counts
-   data types
-   primary keys
-   foreign keys
-   null values
-   date parsing

Cleaning is incomplete until validation passes.

# 7. Loading PostgreSQL

Steps:

1.  Create schema
2.  Create tables
3.  Import processed data
4.  Verify counts
5.  Verify joins

The database should be rebuildable at any time.

# 8. Responsibilities

You: - define business rules - inspect anomalies - validate outputs -
explain every transformation

AI: - explain pandas - debug code - suggest improvements

AI must not invent cleaning rules.

# 9. Risks

-   Over-cleaning
-   Manual edits to raw data
-   Hidden datatype errors
-   Broken foreign keys

Mitigation: Document every transformation and keep raw files unchanged.

# 10. Deliverables

-   Processed dataset
-   clean_data.py
-   validate_data.py
-   load_database.py
-   Data Quality Report
-   Cleaning Log

# 11. Exit Criteria

Proceed only when:

-   processed data is reproducible
-   database loads successfully
-   relationships are preserved
-   cleaning decisions are documented

# Next Blueprint

Part 5 --- Database Design & PostgreSQL

It will cover: - ER diagrams - keys - normalization - schema design -
indexing - SQL design philosophy
