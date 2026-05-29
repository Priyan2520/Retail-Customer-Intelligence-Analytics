<<<<<<< HEAD
# Retail Customer Intelligence & Sales Analytics Platform

> **End-to-End Business Intelligence Solution** using Python · SQL · Machine Learning · Power BI

**Author:** Priya Pradeep Nakate | **Organisation:** Syntecxhub | **Role:** Data Analytics Intern | **Duration:** 23 May 2026 – 30 May 2026

![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)
![Pandas](https://img.shields.io/badge/Pandas-2.x-green)
![Scikit--learn](https://img.shields.io/badge/ScikitLearn-1.4-orange)
![SQLite](https://img.shields.io/badge/SQLite-3.x-lightblue)
![PowerBI](https://img.shields.io/badge/PowerBI-Dashboard-yellow)

---

## Business Problem

A UK-based online retailer has 541K+ transactions but no structured customer intelligence. Management cannot answer:

- **Who are the highest-value customers** — and are we actively protecting them?
- **Which customers are about to churn** — before we lose the revenue?
- **Where is geographic revenue concentrated** — and what is the expansion path?
- **How does the sales cycle behave** — and are seasonal spikes being capitalised on?

This platform transforms raw transaction data into decision-ready intelligence across segmentation, prediction, SQL analytics, and executive dashboarding.

---

## Key Outcomes

| Metric | Result |
|---|---|
| Revenue analysed | £8,887,209 |
| Customers scored | 4,338 |
| Total orders | 18,532 |
| Countries | 37 |
| Avg order value | £479.56 |
| Champion customers | 948 → 64.7% of revenue |
| At-risk revenue | £162K (86 customers) |
| Avg Month-1 retention | 20.6% |
| Repeat buyer rate | 65.6% |
| Churn model ROC-AUC | 0.745 (holdout evaluation) |
| Median basket size | £302.57 |

---

## Dashboard Preview

### Revenue Trend
![Monthly Revenue](screenshots/01_monthly_revenue_trend.png)

Revenue grows 103% from the annual low to peak month — a seasonal ramp the business is not yet fully capitalising on.

### Cohort Retention Analysis
![Cohort Retention](screenshots/12_cohort_retention.png)

Month-1 retention averages 20.6% — meaning 80% of first-time buyers do not return in month 2. This is the single highest-leverage metric for profitability improvement.

### Customer Segmentation Map
![RFM Scatter](screenshots/05_rfm_scatter.png)

Champions (top-right cluster) are recent AND high-value. At-risk customers (left side, high monetary) represent revenue in danger.

### Pareto 80/20 Analysis
![Pareto](screenshots/13_pareto_analysis.png)

~17% of customers drive 80% of revenue. Product concentration is even sharper: ~10% of SKUs drive 80% of revenue. Both demand focused retention and inventory strategy.

### Seasonal Trend & Anomaly Detection
![Seasonal](screenshots/14_seasonal_anomaly.png)

Q4 acceleration is clear. The algorithm detected anomaly weeks — including two major November spikes that align with the UK gift-buying season.

### Basket Size Analysis
![Basket](screenshots/15_basket_analysis.png)

Most orders fall in the £100–500 medium tier. Enterprise baskets (£2K+) represent a disproportionate share of total revenue.

### Repeat Purchase Analysis
![Repeat](screenshots/16_repeat_purchase.png)

65.6% of customers are repeat buyers, generating significantly more revenue per customer than one-time buyers.

### Geographic Intelligence
![Geographic](screenshots/18_geographic_analysis.png)

Netherlands shows the highest avg LTV — 9 customers generating £285K signals an unformalized wholesale channel.

---

## Project Architecture

```
Retail-Customer-Intelligence-Analytics/
│
├── data/
│   ├── raw/                              # OnlineRetail.csv (gitignored — place here)
│   │   └── .gitkeep
│   ├── cleaned/
│   │   ├── clean_online_retail.csv       # 392,692 rows × 15 cols
│   │   ├── rfm_segmented.csv             # 4,338 customers + RFM + CLV
│   │   └── churn_scores.csv             # ML churn probability + risk tier
│   └── retail_intelligence.db           # SQLite star schema database
│
├── src/
│   ├── utils.py                          # Shared: paths, styling, chart helpers
│   ├── cleaning.py                       # 7-step ETL pipeline
│   ├── feature_engineering.py            # Transaction + customer feature builder
│   ├── segmentation.py                   # RFM + CLV + 7 advanced analytics charts
│   ├── churn_model.py                    # Holdout-window churn prediction model
│   └── sql_analysis.py                   # SQLite star schema loader + 10 BI queries
│
├── sql/
│   └── analysis_queries.sql             # 10 production analytical queries
│
├── notebooks/
│   └── 01_Full_Analytics_Notebook.ipynb  # End-to-end walkthrough notebook
│
├── dashboards/
│   └── PowerBI_Dashboard_Spec.md         # 4-page Power BI layout + DAX measures
│
├── reports/
│   ├── executive_summary.md              # Recruiter-ready executive summary
│   ├── final_report.md                   # Full academic project report
│   └── portfolio_materials.md            # LinkedIn post + GitHub description
│
├── screenshots/                          # 18 professional chart outputs
├── requirements.txt                      # Python dependencies
├── .gitignore
└── project_summary.md
```

---

## Data Pipeline

### Setup

```bash
git clone https://github.com/your-username/Retail-Customer-Intelligence-Analytics.git
cd Retail-Customer-Intelligence-Analytics
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Place OnlineRetail.csv in data/raw/ then run the pipeline in order:
python src/cleaning.py
python src/segmentation.py      # also regenerates all advanced analytics charts
python src/churn_model.py
python src/sql_analysis.py
```

### Cleaning Summary

| Step | Action | Records Affected |
|---|---|---|
| Duplicates | Dropped exact duplicates | 5,268 |
| Cancellations | Removed invoices prefixed 'C' | 9,251 |
| Invalid quantity | Removed rows with Quantity ≤ 0 | 1,336 |
| Invalid price | Removed rows with UnitPrice ≤ 0 | 1,176 |
| Missing CustomerID | Dropped (cannot segment) | 132,186 |
| **Result** | **Clean analysis-ready dataset** | **392,692 rows** |

---

## RFM Customer Segmentation + CLV

RFM quintile scoring (1–5 per dimension) + rule-based segment assignment:

| Segment | Customers | Revenue | Avg CLV | Priority Action |
|---|---|---|---|---|
| 🥇 Champions | 948 (21.8%) | £5.75M | £72,650 | VIP programme |
| 💛 Loyal Customers | 967 (22.3%) | £1.63M | £73,773 | Upsell / rewards |
| 🔒 Cannot Lose Them | 173 (4.0%) | £386K | £67,169 | Emergency retention |
| 🌱 Potential Loyalists | 530 (12.2%) | £309K | £67,942 | Nurture sequence |
| ⚠️ At Risk | 86 (2.0%) | £162K | £108,779 | Win-back campaign |
| 😴 Hibernating | 762 (17.6%) | £167K | £33,647 | Seasonal reactivation |

---

## Machine Learning — Churn Prediction

### Holdout-Window Design

```
Feature Window : Dec 2010 – Sep 2011   ← build behavioural profiles
Holdout Window : Oct 2011 – Dec 2011   ← observe actual future behaviour
Churn Label    : 1 = no purchase in holdout window (churned)
                 0 = purchased in holdout window (retained)
```

This design separates features from labels — preventing data leakage that inflates accuracy to unrealistic levels.

### Model Results

```
Model       : Random Forest (300 trees, max depth 6, balanced weights)
Training    : 80% stratified split + 5-fold cross-validation

Accuracy    : 67.3%
Precision   : 63.7%
Recall      : 77.8%   ← high recall is intentional (catch more churners)
F1 Score    : 70.1%
ROC-AUC     : 0.745
CV AUC      : 0.752 ± 0.012

Top predictors: Frequency (20.1%) · Monetary (13.8%) · Tenure (13.3%)
```

---

## SQL Analytics — Star Schema

```
fact_sales    — transaction-level fact table
dim_customer  — customer RFM, CLV, and churn scores
dim_product   — product revenue and order aggregates
dim_country   — geographic revenue summary
```

### Sample — Win-Back Target List

```sql
SELECT customer_id, segment,
       recency AS days_inactive,
       ROUND(monetary, 2) AS lifetime_value,
       churn_risk,
       ROUND(churn_prob * 100, 1) AS churn_probability_pct
FROM dim_customer
WHERE churn_risk IN ('High', 'Critical')
  AND monetary > 500
ORDER BY monetary DESC, churn_prob DESC
LIMIT 20;
```

### Sample — Monthly Revenue Trend

```sql
SELECT year_month,
       ROUND(SUM(revenue), 2)                                AS monthly_revenue,
       COUNT(DISTINCT invoice_no)                            AS orders,
       ROUND(SUM(revenue) / COUNT(DISTINCT invoice_no), 2)  AS avg_order_value
FROM fact_sales
GROUP BY year_month
ORDER BY year_month;
```

---

## Power BI Dashboard — 4 Pages

| Page | Content |
|---|---|
| Executive Summary | Revenue, Orders, AOV, Churn Rate KPI cards · Monthly trend |
| Country Analysis | Map visual · Revenue table with market share % · Avg LTV by market |
| Customer Segmentation | RFM scatter · Segment donut · Cohort retention heatmap |
| Churn Risk | Churn probability distribution · High-risk customer table · Feature importance |

**Key DAX:**
```
Total Revenue    = SUM(fact_sales[revenue])
Avg Order Value  = DIVIDE([Total Revenue], DISTINCTCOUNT(fact_sales[invoice_no]))
Churn Rate       = DIVIDE(
                     CALCULATE(COUNTROWS(dim_customer),
                               dim_customer[churn_risk] IN {"High","Critical"}),
                     COUNTROWS(dim_customer))
```

---

## Business Insights

1. **Champions concentration risk** — 21.8% of customers drive 64.7% of revenue. No formal VIP retention programme exists. Revenue at stake: £5.75M.
2. **Month-1 retention crisis** — Only 20.6% of new customers return in month 2. Solving the first repeat purchase is the highest-ROI retention opportunity.
3. **Netherlands wholesale signal** — 9 customers, £285K revenue, avg LTV 17× the UK average. An unformalized B2B channel is generating enterprise-level revenue.
4. **Seasonal under-optimisation** — November revenue is 103% above the annual low. Marketing budget allocation does not match this seasonal reality.
5. **Basket size opportunity** — Median basket is £302. Bundling and upsell strategies could shift customers from medium (£100–500) to large (£500–2K) tier.
6. **Repeat buyer economics** — 65.6% of customers place repeat orders, generating significantly higher lifetime revenue than one-time buyers.

---

## Skills Demonstrated

| Skill | Evidence |
|---|---|
| Data Engineering | 7-step ETL pipeline, encoding handling, modular src/ architecture |
| Exploratory Analysis | 18+ charts with business commentary, anomaly detection |
| Customer Analytics | RFM segmentation, cohort retention, CLV modelling |
| Machine Learning | Holdout-window churn model, 5-fold CV evaluation, feature importance |
| SQL | Star schema design, 10 production BI queries across 4 tables |
| Business Intelligence | Power BI 4-page dashboard with DAX measures |
| Communication | Executive summary, academic report, portfolio materials |

---

*Dataset: UCI Online Retail — [Kaggle](https://www.kaggle.com/datasets/vijayuv/onlineretail)*
*Internship: Syntecxhub · Data Analytics Intern · 23 May 2026 – 30 May 2026*
=======
# Retail-Customer-Intelligence-Analytics
>>>>>>> 12f051b2116f14324483f06226e226611b805c59
