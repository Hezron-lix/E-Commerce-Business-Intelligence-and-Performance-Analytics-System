# Marketplace Performance Analytics System

# Project Blueprint --- Part 9

## Power BI Dashboard Design & Executive Storytelling (v1.0)

> **Purpose**
>
> This document defines how analytical results will be communicated to
> decision makers. The dashboard is not built to impress with
> visuals---it is built to help managers understand the business and
> decide what to do next.

------------------------------------------------------------------------

# 1. Dashboard Philosophy

The dashboard is the **last stage** of the analytics workflow.

Business Problem → Data → Cleaning → SQL → Python → KPIs → Dashboard →
Decision

Power BI does not create insights.

It communicates insights already discovered.

------------------------------------------------------------------------

# 2. Primary Audience

The dashboard is designed for:

-   Executive Leadership
-   Business Intelligence Manager
-   Marketplace Operations Manager
-   Category Managers

Not data scientists. Not database administrators.

Every visual must be understandable by a business stakeholder.

------------------------------------------------------------------------

# 3. Design Principles

Every visual must answer three questions:

1.  What happened?
2.  Why does it matter?
3.  What should I investigate next?

If a visual cannot answer at least one of these, it should not exist.

------------------------------------------------------------------------

# 4. Dashboard Architecture

The dashboard will consist of five logical pages.

Page 1 -- Executive Overview

Page 2 -- Sales Performance

Page 3 -- Customer Analytics

Page 4 -- Seller Analytics

Page 5 -- Operations Analytics

Each page has a specific business purpose.

------------------------------------------------------------------------

# 5. Executive Overview

Purpose:

Provide a 30-second understanding of marketplace health.

Recommended KPI Cards

-   Total Revenue
-   Total Orders
-   Total Customers
-   Average Review Score
-   Average Delivery Time

Recommended visuals

-   Monthly revenue trend
-   Revenue by category
-   Order status summary

Questions answered

-   Is the marketplace healthy?
-   Which KPIs changed?
-   Which area deserves deeper investigation?

------------------------------------------------------------------------

# 6. Sales Dashboard

Purpose

Understand commercial performance.

Suggested visuals

-   Revenue trend
-   Revenue by category
-   Revenue by seller
-   Revenue by state
-   Average Order Value

Business questions

-   Where does revenue come from?
-   Which categories dominate?
-   Which regions underperform?

------------------------------------------------------------------------

# 7. Customer Dashboard

Purpose

Understand customer behaviour.

Suggested visuals

-   Customer distribution by state
-   Repeat customers
-   Orders per customer
-   Average review score

Questions

-   Where are customers located?
-   Are customers returning?
-   Which regions show weaker satisfaction?

------------------------------------------------------------------------

# 8. Seller Dashboard

Purpose

Evaluate marketplace sellers.

Suggested visuals

-   Seller ranking
-   Revenue contribution
-   Average ratings
-   Average delivery duration

Questions

-   Which sellers perform well?
-   Which sellers need attention?

Version 1 remains descriptive rather than predictive.

------------------------------------------------------------------------

# 9. Operations Dashboard

Purpose

Monitor operational efficiency.

Suggested visuals

-   Delivery duration
-   Freight value
-   Payment methods
-   Order status

Questions

-   Where are delays occurring?
-   Which payment methods dominate?
-   Are operational bottlenecks visible?

------------------------------------------------------------------------

# 10. Slicers & Filters

Recommended global filters

-   Date
-   State
-   Product Category
-   Seller
-   Order Status

Filters should simplify exploration, not overwhelm users.

------------------------------------------------------------------------

# 11. Visual Selection

Choose visuals because they communicate clearly.

Examples

Line Chart - trends over time

Bar Chart - ranking

Map - geographic distribution

Card - KPI summary

Table - detailed inspection

Avoid unnecessary pie charts and decorative visuals.

------------------------------------------------------------------------

# 12. Storytelling Framework

Every dashboard page should naturally tell a story.

Observation ↓

Supporting evidence ↓

Possible cause ↓

Business recommendation

Example

Revenue increased.

↓

Electronics contributed most growth.

↓

Average ratings remained stable.

↓

Maintain current strategy while monitoring delivery performance.

------------------------------------------------------------------------

# 13. Dashboard Quality Checklist

Every page should satisfy:

✓ Clear title

✓ Clear purpose

✓ Consistent colours

✓ Appropriate labels

✓ Logical layout

✓ No visual clutter

✓ KPI definitions documented

------------------------------------------------------------------------

# 14. Common Mistakes

Too many visuals.

Tiny fonts.

Unnecessary colours.

Duplicate charts.

Showing every metric available.

Building dashboards before understanding the business.

------------------------------------------------------------------------

# 15. Deliverables

dashboard/

Marketplace_Performance.pbix

Dashboard documentation

KPI mapping

Screenshot library

Presentation notes

------------------------------------------------------------------------

# 16. Acceptance Criteria

The dashboard is complete when:

-   A manager can answer key business questions in under five minutes.
-   Every visual maps to a KPI.
-   Every KPI maps to a business objective.
-   Every page supports a management decision.

------------------------------------------------------------------------

# 17. Transition to Part 10

The next blueprint covers:

Executive recommendations, business reporting, AI-assisted summaries,
and communicating analytical findings to stakeholders.
