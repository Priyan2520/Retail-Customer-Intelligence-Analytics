# Power BI Dashboard Design Specification
## Retail Customer Intelligence & Sales Analytics Platform

**Author:** Priya Pradeep Nakate
**Organisation:** Syntecxhub — Data Analytics Internship
**Duration:** 23 May 2026 – 30 May 2026

---

## Dashboard Overview

**File:** `dashboards/RetailAnalytics.pbix`
**Theme:** Dark executive (Midnight Navy + Crimson Red accents)
**Pages:** 4
**Target audience:** C-suite, VP of Marketing, Head of Customer Success
**Refresh cadence:** Weekly (monthly for RFM segment recalculation)
**Database:** `data/retail_intelligence.db` (SQLite)

---

## Star Schema (Source Tables)

| Table | Rows | Purpose |
|---|---|---|
| `fact_sales` | 392,692 | Transaction-level fact table |
| `dim_customer` | 4,338 | Customer RFM, CLV, and churn scores |
| `dim_product` | ~3,900 | Product revenue and order aggregates |
| `dim_country` | 37 | Geographic revenue summary |

**Relationships:**
```
fact_sales[customer_id] → dim_customer[customer_id]  (Many:1)
fact_sales[stock_code]  → dim_product[stock_code]    (Many:1)
fact_sales[country]     → dim_country[country]        (Many:1)
```

---

## Global Design System

### Colour Palette
```
Background       : #16213E (Midnight Navy)
Card Background  : #0F3460 (Deep Navy)
Primary Accent   : #E94560 (Crimson)
Secondary Accent : #F5A623 (Amber)
Success          : #00D4AA (Teal)
Info             : #4CC9F0 (Sky Blue)
Neutral          : #ADB5BD (Grey)
Text Primary     : #FFFFFF
Text Muted       : #8892A4
```

### Typography
- **Headers:** Segoe UI Semibold, 18–24pt
- **KPI Values:** Segoe UI Light, 32–40pt
- **Body / Labels:** Segoe UI, 10–12pt

### Components Used
- KPI Cards with trend arrows
- Line charts (revenue trends)
- Bar/Column charts (segment breakdown)
- Donut charts (revenue share)
- Map visual (country analysis)
- Matrix table (top customers)
- Scatter plot (RFM positioning)
- Slicers (Year, Month, Country, Segment)

---

## PAGE 1: Executive Summary

### Layout
```
┌─────────────────────────────────────────────────────┐
│  [LOGO]  Customer Intelligence Platform    [Date]   │
├──────────┬──────────┬──────────┬────────────────────┤
│ Total    │ Total    │ Avg Order│ Churn Rate         │
│ Revenue  │ Customers│ Value    │                    │
│ £8.89M   │ 4,338    │ £479.56  │ 33.6%              │
├──────────┴──────────┴──────────┴────────────────────┤
│                                                     │
│     Monthly Revenue Trend (Line + Area)             │
│     Dec 2010 → Dec 2011                             │
│                                                     │
├───────────────────────┬─────────────────────────────┤
│  Revenue by Segment   │  Top 5 Countries            │
│  (Donut Chart)        │  (Horizontal Bar)           │
│                       │                             │
└───────────────────────┴─────────────────────────────┘
```

### KPI Cards (Row 1)
| Card | Value | Trend | Colour |
|---|---|---|---|
| Total Revenue | £8,887,209 | ↑ | Crimson |
| Total Customers | 4,338 | → | Amber |
| Avg Order Value | £479.56 | ↑ | Teal |
| Churn Rate | 33.6% | ↓ (target) | Red warning |
| Total Orders | 18,532 | ↑ | Sky Blue |

### Slicers
- Year slicer (2010, 2011)
- Month slicer (1–12)
- Country dropdown

### DAX Measures
```dax
Total Revenue =
SUM(fact_sales[revenue])

Avg Order Value =
DIVIDE(
    SUM(fact_sales[revenue]),
    DISTINCTCOUNT(fact_sales[invoice_no])
)

Total Customers =
DISTINCTCOUNT(fact_sales[customer_id])

Total Orders =
DISTINCTCOUNT(fact_sales[invoice_no])

Churn Rate % =
DIVIDE(
    CALCULATE(
        COUNTROWS(dim_customer),
        dim_customer[churn_risk] IN {"High", "Critical"}
    ),
    COUNTROWS(dim_customer)
) * 100

Revenue MoM Growth =
VAR CurrentMonth = SUM(fact_sales[revenue])
VAR PrevMonth =
    CALCULATE(
        SUM(fact_sales[revenue]),
        DATEADD(fact_sales[invoice_date], -1, MONTH)
    )
RETURN DIVIDE(CurrentMonth - PrevMonth, PrevMonth)
```

### Storytelling Text
> "The business generated £8.89M across 37 countries with an average basket value of £479. Revenue peaked in November 2011 — 103% higher than the weakest month — indicating strong seasonal dependency. One-third of customers show High or Critical churn risk."

---

## PAGE 2: Sales Trends & Temporal Analysis

### Layout
```
┌─────────────────────────────────────────────────────┐
│  Sales Performance & Temporal Analysis              │
├─────────────────────────────────────────────────────┤
│                                                     │
│  Monthly Revenue + Order Count (Dual Axis Line)     │
│                                                     │
├───────────────────┬─────────────────────────────────┤
│  Revenue Heatmap  │  Top 10 Products by Revenue     │
│  (Day × Hour)     │  (Horizontal bar, scrollable)   │
│                   │                                 │
├───────────────────┴─────────────────────────────────┤
│  Revenue by Day of Week (Column Chart)              │
└─────────────────────────────────────────────────────┘
```

### Key Insights
- Tuesday–Thursday are peak revenue days
- 10am–3pm drives 70%+ of daily revenue
- November is the single highest revenue month

### DAX for Heatmap
```dax
Revenue by Hour =
CALCULATE(
    SUM(fact_sales[revenue]),
    FILTER(
        fact_sales,
        fact_sales[hour] = SELECTEDVALUE(fact_sales[hour])
    )
)

Revenue by Weekday =
CALCULATE(
    SUM(fact_sales[revenue]),
    FILTER(
        fact_sales,
        fact_sales[weekday] = SELECTEDVALUE(fact_sales[weekday])
    )
)
```

---

## PAGE 3: Customer Segmentation

### Layout
```
┌─────────────────────────────────────────────────────┐
│  RFM Customer Intelligence                          │
├──────────┬──────────┬──────────┬────────────────────┤
│ Champions│ At Risk  │ Cannot   │ New Customers      │
│ 948      │ 86       │ Lose Them│ count              │
│ avg CLV  │ avg CLV  │ 173      │                    │
├──────────┴──────────┴──────────┴────────────────────┤
│  Segment Revenue Share (Donut) │ Customer Count Bar  │
├────────────────────────────────┴────────────────────┤
│  RFM Scatter: Recency vs Monetary (by segment)      │
│  [Drillthrough: click segment → customer list]      │
├─────────────────────────────────────────────────────┤
│  At-Risk High-Value Customers (Table)               │
│  customer_id | LTV | Recency | Churn% | Segment     │
└─────────────────────────────────────────────────────┘
```

### Interactivity
- Click any segment in donut → filter entire page to that segment
- Click customer in table → drillthrough to customer detail
- Segment slicer synced across all visuals on page

### DAX Measures
```dax
Champions Count =
CALCULATE(COUNTROWS(dim_customer), dim_customer[segment] = "Champions")

Champions Revenue =
CALCULATE(SUM(dim_customer[monetary]), dim_customer[segment] = "Champions")

Revenue at Risk =
CALCULATE(
    SUM(dim_customer[monetary]),
    dim_customer[churn_risk] IN {"High", "Critical"}
)

Segment Revenue % =
DIVIDE(
    SUM(dim_customer[monetary]),
    CALCULATE(SUM(dim_customer[monetary]), ALL(dim_customer[segment]))
) * 100

Avg CLV by Segment =
AVERAGE(dim_customer[clv])

Avg Churn Probability =
AVERAGE(dim_customer[churn_prob]) * 100
```

---

## PAGE 4: Country Analysis

### Layout
```
┌─────────────────────────────────────────────────────┐
│  Geographic Revenue Intelligence                    │
├──────────────────────┬──────────────────────────────┤
│                      │  Revenue Table               │
│  World Map           │  country | rev | % | cust    │
│  (bubble size =      │  ─────────────────────────   │
│   revenue)           │  United Kingdom│7.29M│82%    │
│                      │  Netherlands   │ 285K│ 3%    │
│                      │  Eire (Ireland)│ 265K│ 3%    │
│                      │  ...                         │
├──────────────────────┴──────────────────────────────┤
│  Avg LTV by Country (ex-UK, min 5 customers)        │
│  [Identifies wholesale vs retail country profiles]  │
└─────────────────────────────────────────────────────┘
```

### Business Insight Callouts
- **Netherlands:** 9 customers → £285K = £31,716 avg LTV (wholesale signal — 17× UK average)
- **Germany:** Largest international retail customer base
- **Australia:** High-value export opportunity

### DAX for Country KPIs
```dax
International Revenue =
CALCULATE(
    SUM(fact_sales[revenue]),
    fact_sales[country] <> "United Kingdom"
)

International Revenue % =
DIVIDE([International Revenue], [Total Revenue]) * 100

Avg Basket by Country =
DIVIDE(
    SUM(fact_sales[revenue]),
    DISTINCTCOUNT(fact_sales[invoice_no])
)

Avg Customer LTV =
DIVIDE(
    SUM(dim_country[total_revenue]),
    SUM(dim_country[total_customers])
)
```

---

## Power BI Setup Instructions

### Step 1: Data Connection
1. Open Power BI Desktop
2. Get Data → More → Database → ODBC → SQLite → select `data/retail_intelligence.db`
3. Import tables: `fact_sales`, `dim_customer`, `dim_product`, `dim_country`

### Step 2: Relationships
```
fact_sales[customer_id] → dim_customer[customer_id]  (Many:1)
fact_sales[stock_code]  → dim_product[stock_code]    (Many:1)
fact_sales[country]     → dim_country[country]        (Many:1)
```

### Step 3: Apply Theme
- View → Themes → Browse → import `dashboards/RetailAnalytics_Theme.json`

### Step 4: Create Measures Table
- Modelling → New Table → `Measures = {}`
- Add all DAX measures from this specification into the Measures table

### Step 5: Enable Cross-Filtering
- Format → Edit Interactions → set bidirectional cross-filtering on key visuals

---

*Specification prepared by Priya Pradeep Nakate · Syntecxhub · May 2026*
