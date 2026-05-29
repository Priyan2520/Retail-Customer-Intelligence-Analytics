# Retail Customer Intelligence & Sales Analytics Platform
## Final Project Report

**Author:** Priya Pradeep Nakate
**Organisation:** Syntecxhub
**Role:** Data Analytics Intern
**Duration:** 23 May 2026 – 30 May 2026

---

## Abstract

This project presents a production-grade data analytics platform built on the UCI Online Retail dataset. Using Python-based data engineering, RFM customer segmentation, machine learning-based churn prediction, SQL analytics, and Power BI dashboarding, the platform delivers actionable business intelligence across customer, product, and geographic dimensions. The platform processes 541,909 raw transactions, applies a systematic 7-step cleaning pipeline, and generates segmentation, predictive, and reporting outputs suitable for use by a real e-commerce management team.

---

## 1. Introduction

E-commerce businesses generate large volumes of transactional data that often remain underutilised for strategic decision-making. This project applies the discipline of business intelligence to the UCI Online Retail dataset — a real-world dataset containing over half a million retail transactions from a UK-based online retailer. The objective is to build an end-to-end analytics platform that transforms raw data into customer intelligence, revenue insights, and predictive risk scores.

---

## 2. Problem Statement

The business faces four unanswered questions:

1. Who are the highest-value customers, and are they being protected?
2. Which customers are most likely to stop purchasing?
3. Where is revenue geographically concentrated, and what is the international growth opportunity?
4. How does revenue vary across time — and how should this inform marketing investment?

---

## 3. Objectives

- Design and implement a modular data cleaning and transformation pipeline
- Perform exploratory data analysis with business-oriented insights
- Build an RFM-based customer segmentation system
- Develop a validated machine learning model for churn risk prediction
- Integrate data into a SQL database for analytical querying
- Design a Power BI dashboard for executive reporting
- Deliver actionable business recommendations backed by data

---

## 4. Dataset Description

| Attribute | Detail |
|---|---|
| Source | UCI Machine Learning Repository / Kaggle |
| File | OnlineRetail.csv |
| Rows | 541,909 |
| Columns | 8 (InvoiceNo, StockCode, Description, Quantity, InvoiceDate, UnitPrice, CustomerID, Country) |
| Period | December 2010 – December 2011 |
| Geography | 38 countries |
| Known Issues | Missing CustomerIDs (~25%), cancellation invoices, duplicates, negative quantities |

---

## 5. Methodology

### 5.1 Data Engineering Pipeline (`src/cleaning.py`)

A modular Python pipeline processes the raw dataset through 7 sequential steps:

1. **Duplicate removal** — 5,268 exact duplicate rows eliminated
2. **Cancellation filtering** — 9,251 rows with invoice prefix 'C' removed
3. **Negative quantity removal** — 1,336 rows with Quantity ≤ 0 removed
4. **Invalid price removal** — 1,176 rows with UnitPrice ≤ 0 removed
5. **Missing CustomerID** — 132,186 rows dropped (cannot attribute to customer)
6. **Date parsing** — InvoiceDate converted to datetime; Year, Month, Hour, YearMonth extracted
7. **Text standardisation** — Description, Country, and StockCode normalised

**Final dataset:** 392,692 rows × 14 columns

### 5.2 Exploratory Data Analysis & Advanced Analytics (`src/segmentation.py`)

Eighteen analytical charts were produced covering:

- Monthly revenue trend (time series)
- Geographic revenue distribution (top 10 countries)
- Top products by revenue
- RFM segment overview (customer count + revenue)
- Customer segmentation scatter (Recency vs Monetary)
- Revenue heatmap (Day of Week × Hour)
- Feature importance (ML model)
- RFM score distribution matrix
- Segment revenue donut chart
- Confusion matrix (churn model)
- Cohort retention heatmap (12-month × 12-cohort)
- Pareto 80/20 — customer and product concentration
- Seasonal trend + anomaly detection
- Basket size distribution by tier
- Repeat purchase analysis (one-time vs repeat buyers)
- CLV distribution by segment and tier
- Geographic LTV by international market

### 5.3 RFM Segmentation (`src/segmentation.py`)

The RFM (Recency, Frequency, Monetary) framework assigns each customer a quintile score (1–5) on each dimension. A priority rule set assigns customers to one of 10 named segments.

**Snapshot date:** December 10, 2011 (one day after the last transaction)

| Dimension | Definition | Score Direction |
|---|---|---|
| Recency | Days since last purchase | Lower recency → higher score |
| Frequency | Number of distinct invoices | Higher → higher score |
| Monetary | Total revenue generated | Higher → higher score |

### 5.4 Churn Prediction Model (`src/churn_model.py`)

**Architecture:** Holdout-window design to ensure genuine predictive validity.

```
Feature Window : Dec 2010 – Sep 2011  (9 months of behavioural history)
Holdout Window : Oct 2011 – Dec 2011  (3-month observation of future behaviour)
Churn Label    : 1 = customer did not purchase in holdout window
                 0 = customer did purchase in holdout window
```

This architecture prevents the data leakage that occurs when recency (a direct proxy for the churn label) is included as a model feature computed over the full dataset.

**Algorithm:** Random Forest Classifier (300 trees, max depth 6, balanced class weights)

**Features:** Recency, Frequency, Monetary, TotalItems, UniqueProducts, AvgOrderValue, TenureDays, RevenuePerOrder, ProductBreadth, PurchaseVelocity

### 5.5 SQL Star Schema (`src/sql_analysis.py`)

A SQLite database with a star schema was built to support analytical querying:

| Table | Purpose |
|---|---|
| `fact_sales` | Transaction-level fact table (392,692 rows) |
| `dim_customer` | Customer RFM scores, CLV, and churn probability |
| `dim_product` | Product revenue and order aggregates |
| `dim_country` | Geographic revenue summary |

Ten production SQL queries cover: executive KPIs, monthly trends, top customers, geographic analysis, segment performance, at-risk win-back targeting, hourly patterns, and repeat purchase behaviour.

---

## 6. Tools and Technologies

| Tool | Purpose |
|---|---|
| Python 3.12 | Core programming language |
| Pandas | Data manipulation and transformation |
| NumPy | Numerical computing |
| Matplotlib / Seaborn | Data visualisation |
| Scikit-learn | Machine learning |
| SQLite | Analytical database |
| Power BI Desktop | Executive dashboard |
| Jupyter Notebook | Interactive analysis walkthrough |
| Git / GitHub | Version control and portfolio hosting |

---

## 7. Results

### Revenue Performance
- Total revenue: £8,887,209
- Peak month: November 2011 (~£1,156,000)
- Revenue variance lowest–highest month: 103%
- Average order value: £479.56
- Median basket size: £302.57

### Geographic Insights
- United Kingdom: ~82% of revenue (dominant market)
- Netherlands: 3.2% from only 9 customers (avg LTV £31,716 — 17× UK average)
- Germany: Largest non-UK retail customer base

### Customer Segmentation

| Segment | Customers | Revenue |
|---|---|---|
| Champions | 948 (21.8%) | £5,750,000 (64.7%) |
| Loyal Customers | 967 (22.3%) | £1,630,000 (18.3%) |
| Cannot Lose Them | 173 (4.0%) | £386,000 (4.3%) |
| At Risk | 86 (2.0%) | £162,000 (1.8%) |
| Hibernating | 762 (17.6%) | £167,000 (1.9%) |

### Churn Model Results

| Metric | Value | Notes |
|---|---|---|
| Accuracy | 67.3% | Realistic — reflects genuine uncertainty |
| Precision | 63.7% | |
| Recall | 77.8% | Intentionally high — catch more churners |
| F1 Score | 70.1% | |
| ROC-AUC | 0.745 | Proper holdout evaluation |
| CV AUC (5-fold) | 0.752 ± 0.012 | Consistent across folds |

---

## 8. Business Insights

1. **Champions concentration risk** — 21.8% of customers generate 64.7% of revenue. No formal VIP retention programme exists for this group. This is the most critical business risk identified.
2. **Month-1 retention crisis** — Cohort analysis shows average Month-1 retention of 20.6%. Improving this single metric would have the greatest impact on long-term revenue without additional acquisition spend.
3. **Netherlands wholesale signal** — 9 customers generating £285K at 17× average UK LTV. This appears to be an informal wholesale channel that has not been formalised into a structured B2B offering.
4. **Seasonal concentration** — Revenue in peak months is 103% above the annual low. Marketing investment does not currently reflect this seasonal distribution.
5. **Pareto product concentration** — Approximately 10% of SKUs drive 80% of revenue. Inventory and marketing resources should be concentrated on this high-performing product subset.
6. **Repeat buyer economics** — 65.6% of customers place repeat orders. These customers generate significantly higher lifetime value than one-time buyers.

---

## 9. Conclusion

This project demonstrates a complete analytics consulting workflow applied to a real-world retail dataset. The platform delivers predictive insight (churn modelling with holdout validation), prescriptive guidance (segment-specific strategies), and executive reporting (Power BI dashboard and written reports). The modular Python codebase, standardised SQL schema, and documented recommendations make this suitable for real business deployment with minimal modification.

---

## 10. Future Scope

- Real-time RFM scoring pipeline using Airflow or Prefect with cloud database
- Product recommendation engine using collaborative filtering on purchase history
- Probabilistic CLV model using Pareto/NBD or BG/NBD methodology
- Extend churn model with session-level behavioural features for earlier intervention
- Row-level security in Power BI for country-specific manager dashboards

---

## 11. References

1. UCI Machine Learning Repository — Online Retail Dataset
2. RFM Analysis — Recency, Frequency, Monetary framework (Hughes, 1994)
3. Scikit-learn Documentation — RandomForestClassifier
4. Power BI Documentation — Microsoft
5. SQLite Documentation — sqlite.org

---

*Submitted by Priya Pradeep Nakate · Data Analytics Intern · Syntecxhub · May 2026*
