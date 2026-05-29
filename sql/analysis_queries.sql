-- =============================================================================
-- analysis_queries.sql
-- Retail Customer Intelligence & Sales Analytics Platform
-- -----------------------------------------------------------------------------
-- Author      : Priya Pradeep Nakate
-- Organization: Syntecxhub
-- Role        : Data Analytics Intern
-- Duration    : 23 May 2026 – 30 May 2026
-- -----------------------------------------------------------------------------
-- Star Schema Tables:
--   fact_sales    — transaction-level fact table
--   dim_customer  — customer RFM, CLV, and churn scores
--   dim_product   — product revenue and order aggregates
--   dim_country   — geographic revenue summary
--
-- All 10 queries are production-ready for Power BI DirectQuery or SQLite CLI.
-- =============================================================================


-- ---------------------------------------------------------------------------
-- Q1. Executive KPI Dashboard
-- Expected output: Single row with all top-level business metrics
-- Business use  : Header KPI cards on the executive dashboard
-- ---------------------------------------------------------------------------
SELECT
    ROUND(SUM(revenue), 2)                                          AS total_revenue_gbp,
    COUNT(DISTINCT customer_id)                                     AS total_customers,
    COUNT(DISTINCT invoice_no)                                      AS total_orders,
    COUNT(DISTINCT stock_code)                                      AS total_products,
    COUNT(DISTINCT country)                                         AS total_countries,
    ROUND(SUM(revenue) / COUNT(DISTINCT invoice_no), 2)             AS avg_order_value_gbp,
    ROUND(SUM(quantity) * 1.0 / COUNT(DISTINCT invoice_no), 1)     AS avg_items_per_order
FROM fact_sales;


-- ---------------------------------------------------------------------------
-- Q2. Monthly Revenue Trend
-- Expected output: 13 rows (Dec 2010 – Dec 2011), ordered chronologically
-- Business use  : Revenue trend line on executive dashboard
-- ---------------------------------------------------------------------------
SELECT
    year_month,
    ROUND(SUM(revenue), 2)                                          AS monthly_revenue,
    COUNT(DISTINCT invoice_no)                                      AS order_count,
    COUNT(DISTINCT customer_id)                                     AS active_customers,
    ROUND(SUM(revenue) / COUNT(DISTINCT invoice_no), 2)             AS avg_order_value
FROM fact_sales
GROUP BY year_month
ORDER BY year_month;


-- ---------------------------------------------------------------------------
-- Q3. Top 10 Customers by Lifetime Revenue
-- Expected output: 10 rows — useful for VIP programme management
-- Business use  : High-value customer table on segmentation dashboard
-- ---------------------------------------------------------------------------
SELECT
    s.customer_id,
    c.segment,
    c.rfm_score,
    c.churn_risk,
    COUNT(DISTINCT s.invoice_no)                                    AS total_orders,
    ROUND(SUM(s.revenue), 2)                                        AS lifetime_value,
    MIN(s.invoice_date)                                             AS first_purchase,
    MAX(s.invoice_date)                                             AS last_purchase,
    c.recency                                                       AS days_since_last_purchase
FROM fact_sales s
JOIN dim_customer c ON s.customer_id = c.customer_id
GROUP BY s.customer_id, c.segment, c.rfm_score, c.churn_risk, c.recency
ORDER BY lifetime_value DESC
LIMIT 10;


-- ---------------------------------------------------------------------------
-- Q4. Revenue by Country + Market Share
-- Expected output: All countries sorted by revenue desc
-- Business use  : Geographic expansion and market concentration analysis
-- ---------------------------------------------------------------------------
SELECT
    country,
    ROUND(total_revenue, 2)                                         AS total_revenue,
    total_orders,
    total_customers,
    ROUND(revenue_pct, 2)                                           AS revenue_share_pct,
    ROUND(avg_ltv, 2)                                               AS avg_customer_ltv
FROM dim_country
ORDER BY total_revenue DESC;


-- ---------------------------------------------------------------------------
-- Q5. Top 15 Products by Revenue
-- Expected output: 15 product rows
-- Business use  : Inventory prioritisation, marketing spotlight
-- ---------------------------------------------------------------------------
SELECT
    stock_code,
    description,
    total_qty                                                       AS units_sold,
    order_count                                                     AS order_appearances,
    ROUND(avg_price, 2)                                             AS avg_unit_price,
    ROUND(total_rev, 2)                                             AS total_revenue
FROM dim_product
ORDER BY total_rev DESC
LIMIT 15;


-- ---------------------------------------------------------------------------
-- Q6. Customer Segment Revenue Distribution
-- Expected output: Segment-level business summary for BI dashboard
-- Business use  : Segment donut chart and priority action table
-- ---------------------------------------------------------------------------
SELECT
    segment,
    COUNT(*)                                                        AS customer_count,
    ROUND(AVG(recency), 1)                                          AS avg_recency_days,
    ROUND(AVG(frequency), 1)                                        AS avg_frequency,
    ROUND(AVG(monetary), 2)                                         AS avg_monetary,
    ROUND(SUM(monetary), 2)                                         AS segment_revenue,
    ROUND(SUM(monetary) * 100.0 /
        (SELECT SUM(monetary) FROM dim_customer), 2)                AS revenue_pct,
    ROUND(COUNT(*) * 100.0 /
        (SELECT COUNT(*) FROM dim_customer), 2)                     AS customer_pct,
    ROUND(AVG(clv), 2)                                              AS avg_clv
FROM dim_customer
GROUP BY segment
ORDER BY segment_revenue DESC;


-- ---------------------------------------------------------------------------
-- Q7. At-Risk High-Value Customers (Priority Win-Back List)
-- Expected output: Customers with High/Critical churn risk and high monetary
-- Business use  : Targeted retention campaign — sales team action list
-- ---------------------------------------------------------------------------
SELECT
    customer_id,
    segment,
    recency                                                         AS days_inactive,
    frequency                                                       AS total_orders,
    ROUND(monetary, 2)                                              AS lifetime_value,
    churn_risk,
    ROUND(churn_prob * 100, 1)                                      AS churn_probability_pct,
    rfm_score
FROM dim_customer
WHERE churn_risk IN ('High', 'Critical')
  AND monetary > 500
ORDER BY monetary DESC, churn_prob DESC
LIMIT 25;


-- ---------------------------------------------------------------------------
-- Q8. Average Basket Size by Country (ex-UK)
-- Expected output: Non-UK country basket analysis
-- Business use  : International pricing and bundling strategy
-- ---------------------------------------------------------------------------
SELECT
    country,
    COUNT(DISTINCT invoice_no)                                      AS total_orders,
    ROUND(SUM(revenue) / COUNT(DISTINCT invoice_no), 2)             AS avg_basket_size,
    ROUND(AVG(quantity), 1)                                         AS avg_items_per_line,
    COUNT(DISTINCT customer_id)                                     AS customer_count
FROM fact_sales
WHERE country != 'United Kingdom'
GROUP BY country
HAVING total_orders >= 10
ORDER BY avg_basket_size DESC;


-- ---------------------------------------------------------------------------
-- Q9. Revenue by Hour of Day (operational insights)
-- Expected output: 24 rows — used for staffing and promotion timing
-- ---------------------------------------------------------------------------
SELECT
    hour,
    COUNT(DISTINCT invoice_no)                                      AS order_count,
    ROUND(SUM(revenue), 2)                                          AS total_revenue,
    ROUND(SUM(revenue) / COUNT(DISTINCT invoice_no), 2)             AS avg_basket
FROM fact_sales
GROUP BY hour
ORDER BY hour;


-- ---------------------------------------------------------------------------
-- Q10. Product Repeat Purchase Rate (customer stickiness by product)
-- Expected output: Products with high repeat buyer counts
-- Business use  : Identify subscription / high-loyalty products
-- ---------------------------------------------------------------------------
SELECT
    p.stock_code,
    p.description,
    p.order_count                                                   AS total_orders,
    COUNT(DISTINCT s.customer_id)                                   AS unique_buyers,
    ROUND(p.order_count * 1.0 /
          NULLIF(COUNT(DISTINCT s.customer_id), 0), 2)              AS orders_per_buyer,
    ROUND(p.total_rev, 2)                                           AS total_revenue
FROM dim_product p
JOIN fact_sales s ON p.stock_code = s.stock_code
GROUP BY p.stock_code, p.description, p.order_count, p.total_rev
HAVING unique_buyers >= 20
ORDER BY orders_per_buyer DESC
LIMIT 15;
