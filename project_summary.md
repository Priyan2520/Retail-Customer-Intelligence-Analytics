# Project Summary
## Retail Customer Intelligence & Sales Analytics Platform

**Author:** Priya Pradeep Nakate
**Organisation:** Syntecxhub
**Role:** Data Analytics Intern
**Duration:** 23 May 2026 – 30 May 2026

---

## One-Line Summary

End-to-end analytics platform built on 541K UK e-commerce transactions — delivering RFM customer segmentation, a validated churn prediction model, SQL-powered KPI reporting, and a Power BI executive dashboard.

---

## Problem

A UK online retailer needs to:
1. Understand *who* their customers are and rank them by value
2. Predict *which* customers are about to churn (before it happens)
3. Identify *where* revenue is concentrated — and the geographic growth opportunity
4. Provide management with an actionable, visual dashboard

---

## Solution

| Layer | Tool | Output |
|---|---|---|
| Data Engineering | Python / Pandas | Clean 392K-row dataset |
| Exploratory Analysis | Matplotlib / Seaborn | 18 charts |
| Customer Segmentation | RFM methodology | 10 named segments |
| Predictive Model | Random Forest | Churn probability per customer |
| SQL Analytics | SQLite | Star schema + 10 BI queries |
| Dashboard | Power BI | 4-page executive dashboard |
| Documentation | Markdown | README + Reports + Portfolio |

---

## Key Numbers

- **£8,887,209** total revenue analysed
- **4,338** unique customers scored
- **64.7%** of revenue controlled by 21.8% of customers (Champions)
- **£162K** revenue at risk from 86 at-risk customers
- **0.745** ROC-AUC on properly evaluated churn model (holdout window)
- **37** countries represented
- **65.6%** repeat buyer rate

---

## File Inventory

```
src/utils.py                          Shared paths, styling, chart helpers
src/cleaning.py                       7-step ETL pipeline
src/feature_engineering.py            Transaction + customer feature builder
src/segmentation.py                   RFM + CLV + 7 advanced analytics charts
src/churn_model.py                    Holdout-window churn prediction model
src/sql_analysis.py                   SQLite star schema loader + 10 BI queries

sql/analysis_queries.sql              10 production BI queries (singular schema)

notebooks/01_Full_Analytics_Notebook.ipynb   End-to-end walkthrough

reports/executive_summary.md          Recruiter-ready executive summary
reports/final_report.md               Full academic project report
reports/portfolio_materials.md        LinkedIn post + GitHub description

dashboards/PowerBI_Dashboard_Spec.md  4-page Power BI layout + DAX measures
screenshots/                          18 professional chart outputs (PNG)
requirements.txt                      Python dependencies
.gitignore
```

---

## Business Recommendations (Top 3)

1. **Protect Champions immediately** — 948 customers control £5.75M. Launch a VIP loyalty programme before the next peak season to reduce concentration risk.
2. **Win-back At-Risk customers** — 86 high-LTV customers at risk. A targeted 3-email sequence costs under £5K and has the potential to recover £100K+ in revenue.
3. **Formalise the Netherlands channel** — 9 customers generating £285K signals a wholesale opportunity that has not been formalised into a B2B offering.
