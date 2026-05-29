# Executive Summary
## Retail Customer Intelligence & Sales Analytics Platform

**Author:** Priya Pradeep Nakate
**Organisation:** Syntecxhub — Data Analytics Internship
**Duration:** 23 May 2026 – 30 May 2026
**Dataset:** UCI Online Retail (541,909 transactions · Dec 2010 – Dec 2011)

---

## Overview

This project delivers an end-to-end customer intelligence platform for a UK-based online retailer. Using Python-based data engineering, RFM segmentation, machine learning churn prediction, SQLite analytics, and Power BI dashboarding, the platform converts raw transactional data into actionable business intelligence across four strategic dimensions: customer value, retention risk, geographic opportunity, and seasonal behaviour.

---

## Business Findings

### 1. Revenue Concentration (Pareto Risk)

A small customer base controls the majority of revenue:

| Segment | Customers | % of Total | Revenue | % of Total |
|---|---|---|---|---|
| Champions | 948 | 21.8% | £5,750,000 | 64.7% |
| Loyal Customers | 967 | 22.3% | £1,630,000 | 18.3% |
| Cannot Lose Them | 173 | 4.0% | £386,000 | 4.3% |
| At Risk | 86 | 2.0% | £162,000 | 1.8% |

**Strategic implication:** The top 21.8% of customers control 64.7% of revenue. The absence of a formal VIP retention programme represents the single largest unmanaged business risk.

### 2. Retention Crisis — Month-1 Cohort Data

Customer cohort analysis across 12 acquisition months reveals:
- **Average Month-1 retention: 20.6%** — meaning 79.4% of new customers do not return within 30 days
- Month-3 retention drops to approximately 12–15% across most cohorts
- Only a small subset of cohorts (typically Q4 acquistions) sustain retention above 25% at Month-1

**Strategic implication:** Improving the first repeat purchase rate is the highest-ROI lever available. Even a 5-percentage-point improvement in Month-1 retention would materially increase revenue without additional acquisition spend.

### 3. Churn Prediction Model

A Random Forest classifier was trained using a proper holdout-window design:

```
Feature Window : Dec 2010 – Sep 2011   (9-month behavioural profile)
Holdout Window : Oct 2011 – Dec 2011   (3-month future observation)
Churn Label    : 1 = no purchase in holdout period
```

| Metric | Value |
|---|---|
| Accuracy | 67.3% |
| Precision | 63.7% |
| Recall | 77.8% |
| F1 Score | 70.1% |
| ROC-AUC | 0.745 |
| CV AUC (5-fold) | 0.752 ± 0.012 |

The model intentionally prioritises recall (catching more at-risk customers) over precision — appropriate for a retention intervention context where the cost of a missed churn exceeds the cost of a false positive.

**Top predictors:** Purchase frequency (20.1%) · Total monetary value (13.8%) · Customer tenure (13.3%)

### 4. Geographic Intelligence

| Market | Customers | Revenue | Avg LTV |
|---|---|---|---|
| United Kingdom | ~3,900 | £7,308,000 | £1,873 |
| Netherlands | 9 | £285,000 | £31,667 |
| Eire (Ireland) | ~136 | £265,000 | £1,948 |
| Germany | ~95 | £228,000 | £2,400 |

**Strategic implication:** The Netherlands cluster of 9 customers generating £285K at 17× the average UK LTV is almost certainly a wholesale buyer group. Formalising this into a structured B2B channel represents a significant, low-effort revenue expansion opportunity.

### 5. Seasonal Pattern

Revenue exhibits a clear Q4 acceleration:
- Peak month revenue is 103% above the annual low
- November spikes are consistent across years and align with UK gift-buying behaviour
- The anomaly detection algorithm identified 6 weeks with statistically unusual revenue — all concentrated in Q4

**Strategic implication:** Current marketing budget allocation likely does not reflect this seasonal distribution. Shifting spend toward Q3 lead-in and Q4 peak would improve conversion against existing intent.

---

## Recommendations

| Priority | Action | Impact | Effort |
|---|---|---|---|
| 1 | Launch VIP programme for Champions (948 customers) | £5.75M protected | Low |
| 2 | Deploy win-back campaign for At-Risk + Cannot Lose Them | £548K recovery potential | Low |
| 3 | Implement post-purchase email sequence (day 15, 30, 45) | +5pp Month-1 retention | Medium |
| 4 | Formalise Netherlands wholesale channel | New B2B revenue stream | Medium |
| 5 | Realign marketing spend toward Q3–Q4 | Improved seasonal conversion | Low |

---

## Technical Platform

| Component | Technology | Output |
|---|---|---|
| ETL Pipeline | Python, Pandas | 392,692 clean records |
| Segmentation | RFM quintile scoring | 10 named customer segments |
| CLV Model | Historical AOV × frequency × lifespan | Tier classification per customer |
| Churn Model | Random Forest, holdout window | Probability score + risk tier |
| SQL Analytics | SQLite star schema | 10 BI queries across 4 tables |
| Dashboard | Power BI | 4-page executive dashboard |
| Visualisations | Matplotlib, Seaborn | 18 professional charts |

---

*Prepared by Priya Pradeep Nakate · Data Analytics Intern · Syntecxhub · May 2026*
