# Portfolio Materials
## Retail Customer Intelligence & Sales Analytics Platform

**Author:** Priya Pradeep Nakate
**Organisation:** Syntecxhub — Data Analytics Internship
**Duration:** 23 May 2026 – 30 May 2026

---

## GitHub Repository Description

> Retail Customer Intelligence Platform: RFM segmentation, cohort retention, CLV tiering, seasonal decomposition, churn prediction (Random Forest, AUC 0.745), and Power BI dashboard — built on 541K real retail transactions. Python · Pandas · Scikit-learn · SQLite · Power BI.

---

## LinkedIn Post

📊 **Internship project — retail analytics, built the way a professional would do it.**

I just wrapped up my Data Analytics internship at Syntecxhub by shipping a **Retail Customer Intelligence & Sales Analytics Platform** on the UCI Online Retail dataset. Not as a classroom exercise — as a real analytics delivery.

The business question: a UK e-commerce retailer has 541K transactions but no structured view of their customers. Who are the best ones? Who is about to leave? Where is the growth?

**Here's what the data actually showed:**

**22% of customers control 65% of revenue.** 948 people. No formal loyalty programme exists for them. That is a £5.75M concentration risk sitting unmanaged.

**65.6% of customers came back for a second purchase.** But cohort analysis shows Month-1 retention averages only 20.6% — meaning 80% of new customers do not return within their first month. That timing mismatch explains why standard 30-day reactivation campaigns underperform.

**Netherlands: 9 customers, £285K revenue.** Average LTV of £31,716 versus £1,873 for UK customers. That is a wholesale buyer cluster the business is not formally serving. An untapped B2B channel hiding in plain sight.

**What I built to find all this:**

- Python ETL pipeline (541K → 392K clean records, 7-step process)
- RFM segmentation across 10 behavioural archetypes
- Cohort retention matrix (12 acquisition cohorts × 12 months)
- 12-month projected CLV with tier classification (Bronze / Silver / Gold / Platinum)
- Seasonal decomposition with automated anomaly detection
- Churn prediction model using a proper holdout-window design (ROC-AUC 0.745 — not an inflated number)
- Basket size and repeat purchase funnel analysis
- SQLite star schema with 10 analytical queries
- Power BI dashboard — 4 pages, 20+ DAX measures

The churn model deliberately uses a feature window through September 2011 and predicts behaviour in October–December 2011. That is how you get a real 0.745 AUC instead of a misleading 100% from a leaky design.

**Tech:** Python · Pandas · Scikit-learn · Matplotlib · Seaborn · SQLite · Power BI

#DataAnalytics #BusinessIntelligence #Python #PowerBI #CustomerSegmentation #MachineLearning #Portfolio #Internship #RFM

---

## LinkedIn Project Section

**Project Title:**
Retail Customer Intelligence & Sales Analytics Platform | Python · SQL · Power BI · Machine Learning

**Organisation:** Syntecxhub

**Date:** May 2026

**Description:**
Built an end-to-end retail analytics platform on 541K+ real transactions as part of my Data Analytics Internship at Syntecxhub. Delivered RFM customer segmentation, cohort retention analysis, 12-month CLV projections, seasonal decomposition, and a churn prediction model (ROC-AUC 0.745, proper holdout evaluation). Identified that 22% of customers drive 65% of revenue and discovered a wholesale buyer cluster in the Netherlands generating 17× the average UK customer LTV. Full pipeline: Python ETL → SQLite star schema → Power BI dashboard.

---

## Resume Bullet Points

**Retail Customer Intelligence & Sales Analytics Platform** | Syntecxhub Internship | May 2026

- Built end-to-end analytics platform on 541K+ retail transactions using Python, Pandas, Scikit-learn, SQLite, and Power BI
- Engineered 7-step ETL pipeline reducing 541K raw records to 392K analysis-ready rows with documented quality gates
- Designed RFM quintile segmentation across 4,338 customers; identified Champions segment (21.8% of customers) driving 64.7% of revenue (£5.75M)
- Developed Random Forest churn model with holdout-window design achieving ROC-AUC 0.745 and 77.8% recall; correctly identified 86 at-risk customers with £162K combined lifetime value
- Authored 10 production SQL queries on SQLite star schema (fact_sales + 3 dimension tables) for executive BI reporting
- Delivered 4-page Power BI dashboard with 20+ DAX measures for C-suite stakeholder communication
- Discovered Netherlands wholesale signal: 9 customers generating £285K revenue at 17× average UK customer LTV — flagged as unformalized B2B channel

---

## Key Metrics for Profiles

| Achievement | Value |
|---|---|
| Dataset size | 541,909 transactions |
| Clean records | 392,692 rows |
| Revenue analysed | £8,887,209 |
| Customers scored | 4,338 |
| Segments created | 10 RFM segments |
| ML model AUC | 0.745 (holdout) |
| Charts generated | 18 professional visualisations |
| SQL queries | 10 production BI queries |
| Dashboard pages | 4 (Power BI) |
