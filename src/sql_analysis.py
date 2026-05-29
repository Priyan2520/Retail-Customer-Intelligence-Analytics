"""
sql_analysis.py
Retail Customer Intelligence & Sales Analytics Platform
--------------------------------------------------------
Author      : Priya Pradeep Nakate
Organization: Syntecxhub
Role        : Data Analytics Intern
Duration    : 23 May 2026 – 30 May 2026
--------------------------------------------------------
Builds SQLite star schema, loads all data, and runs 10 analytical BI queries.

Star Schema:
  fact_sales    — transaction-level fact table
  dim_customer  — customer RFM, CLV, and churn scores
  dim_product   — product revenue and order aggregates
  dim_country   — geographic revenue summary
"""

import pandas as pd
import sqlite3
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from utils import get_logger, CLEAN_PATH, RFM_PATH, CHURN_PATH, DB_PATH

log = get_logger("sql_analysis")


def get_conn():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn


def create_schema(conn):
    """Create all tables and indexes. Uses IF NOT EXISTS so re-runs are safe."""
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS fact_sales (
            row_id       INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_no   TEXT,
            stock_code   TEXT,
            description  TEXT,
            quantity     INTEGER,
            invoice_date TEXT,
            unit_price   REAL,
            customer_id  TEXT,
            country      TEXT,
            revenue      REAL,
            year         INTEGER,
            month        INTEGER,
            year_month   TEXT,
            weekday      TEXT,
            hour         INTEGER
        );
        CREATE TABLE IF NOT EXISTS dim_customer (
            customer_id  TEXT PRIMARY KEY,
            recency      INTEGER,
            frequency    INTEGER,
            monetary     REAL,
            r_score      INTEGER,
            f_score      INTEGER,
            m_score      INTEGER,
            rfm_score    INTEGER,
            segment      TEXT,
            clv          REAL,
            clv_tier     TEXT,
            churn_prob   REAL,
            churn_risk   TEXT
        );
        CREATE TABLE IF NOT EXISTS dim_product (
            stock_code   TEXT PRIMARY KEY,
            description  TEXT,
            total_qty    INTEGER,
            total_rev    REAL,
            order_count  INTEGER,
            avg_price    REAL
        );
        CREATE TABLE IF NOT EXISTS dim_country (
            country         TEXT PRIMARY KEY,
            total_revenue   REAL,
            total_orders    INTEGER,
            total_customers INTEGER,
            revenue_pct     REAL,
            avg_ltv         REAL
        );
        CREATE INDEX IF NOT EXISTS idx_sales_cust    ON fact_sales(customer_id);
        CREATE INDEX IF NOT EXISTS idx_sales_ym      ON fact_sales(year_month);
        CREATE INDEX IF NOT EXISTS idx_sales_country ON fact_sales(country);
        CREATE INDEX IF NOT EXISTS idx_cust_seg      ON dim_customer(segment);
    """)
    conn.commit()
    log.info("Schema created / verified")


def load_data(conn):
    """Load all four tables. Deletes existing records before reloading."""

    # ── fact_sales ──────────────────────────────────────────────────────────
    df = pd.read_csv(CLEAN_PATH, dtype={"CustomerID": str, "InvoiceNo": str, "StockCode": str})
    df["Revenue"]      = df["Quantity"] * df["UnitPrice"]
    df["InvoiceDate"]  = pd.to_datetime(df["InvoiceDate"])
    df["Year"]         = df["InvoiceDate"].dt.year
    df["Month"]        = df["InvoiceDate"].dt.month
    df["YearMonth"]    = df["InvoiceDate"].dt.to_period("M").astype(str)
    df["Weekday"]      = df["InvoiceDate"].dt.day_name()
    df["Hour"]         = df["InvoiceDate"].dt.hour

    # Standardise column names to snake_case
    rename_map = {
        "InvoiceNo":   "invoice_no",
        "StockCode":   "stock_code",
        "Description": "description",
        "Quantity":    "quantity",
        "InvoiceDate": "invoice_date",
        "UnitPrice":   "unit_price",
        "CustomerID":  "customer_id",
        "Country":     "country",
        "Revenue":     "revenue",
        "Year":        "year",
        "Month":       "month",
        "YearMonth":   "year_month",
        "Weekday":     "weekday",
        "Hour":        "hour",
    }
    df = df.rename(columns=rename_map)

    cols = ["invoice_no", "stock_code", "description", "quantity", "invoice_date",
            "unit_price", "customer_id", "country", "revenue",
            "year", "month", "year_month", "weekday", "hour"]

    conn.execute("DELETE FROM fact_sales;")
    conn.commit()
    df[cols].to_sql("fact_sales", conn, if_exists="append", index=False, chunksize=10000)
    log.info(f"fact_sales  → {len(df):,} rows")

    # ── dim_customer ─────────────────────────────────────────────────────────
    rfm = pd.read_csv(RFM_PATH, dtype={"CustomerID": str})
    try:
        churn = pd.read_csv(CHURN_PATH, dtype={"CustomerID": str})
        rfm   = rfm.merge(
            churn[["CustomerID", "ChurnProbability", "ChurnRisk"]],
            on="CustomerID", how="left",
        )
    except FileNotFoundError:
        log.warning("churn_scores.csv not found — churn columns will be NULL")
        rfm["ChurnProbability"] = None
        rfm["ChurnRisk"]        = None

    # Rename to snake_case and align to schema
    rfm = rfm.rename(columns={
        "CustomerID":       "customer_id",
        "Recency":          "recency",
        "Frequency":        "frequency",
        "Monetary":         "monetary",
        "R":                "r_score",
        "F":                "f_score",
        "M":                "m_score",
        "RFM_Score":        "rfm_score",
        "Segment":          "segment",
        "CLV":              "clv",
        "CLV_Tier":         "clv_tier",
        "ChurnProbability": "churn_prob",
        "ChurnRisk":        "churn_risk",
    })

    keep = ["customer_id", "recency", "frequency", "monetary",
            "r_score", "f_score", "m_score", "rfm_score",
            "segment", "clv", "clv_tier", "churn_prob", "churn_risk"]
    keep = [c for c in keep if c in rfm.columns]

    conn.execute("DELETE FROM dim_customer;")
    conn.commit()
    rfm[keep].to_sql("dim_customer", conn, if_exists="append", index=False)
    log.info(f"dim_customer → {len(rfm):,} rows")

    # ── dim_product ──────────────────────────────────────────────────────────
    # Aggregate by stock_code only; pick the most frequent description per code
    prod_agg = df.groupby("stock_code").agg(
        total_qty   = ("quantity",   "sum"),
        total_rev   = ("revenue",    "sum"),
        order_count = ("invoice_no", "nunique"),
        avg_price   = ("unit_price", "mean"),
    ).reset_index()
    # Most common description per stock_code
    top_desc = (
        df.groupby(["stock_code", "description"])
        .size()
        .reset_index(name="n")
        .sort_values("n", ascending=False)
        .drop_duplicates("stock_code")[["stock_code", "description"]]
    )
    prod = prod_agg.merge(top_desc, on="stock_code", how="left")
    conn.execute("DELETE FROM dim_product;")
    conn.commit()
    prod[["stock_code", "description", "total_qty", "total_rev", "order_count", "avg_price"]].to_sql(
        "dim_product", conn, if_exists="append", index=False
    )

    # ── dim_country ──────────────────────────────────────────────────────────
    ctry = df.groupby("country").agg(
        total_revenue   = ("revenue",     "sum"),
        total_orders    = ("invoice_no",  "nunique"),
        total_customers = ("customer_id", "nunique"),
    ).reset_index()
    ctry["revenue_pct"] = ctry["total_revenue"] / ctry["total_revenue"].sum() * 100
    ctry["avg_ltv"]     = ctry["total_revenue"] / ctry["total_customers"]
    conn.execute("DELETE FROM dim_country;")
    conn.commit()
    ctry.to_sql("dim_country", conn, if_exists="append", index=False)
    log.info("dim_product + dim_country loaded")


def run_query(conn, sql: str, label: str) -> pd.DataFrame:
    result = pd.read_sql_query(sql, conn)
    print(f"\n{'═'*60}\n  {label}\n{'═'*60}")
    print(result.to_string(index=False))
    return result


def run_all_queries(conn):
    """Run all 10 BI queries against the star schema."""
    queries = {
        "Q1 — Executive KPI Dashboard": """
            SELECT ROUND(SUM(revenue), 2)                                   AS total_revenue_gbp,
                   COUNT(DISTINCT customer_id)                              AS total_customers,
                   COUNT(DISTINCT invoice_no)                               AS total_orders,
                   COUNT(DISTINCT stock_code)                               AS total_products,
                   COUNT(DISTINCT country)                                  AS total_countries,
                   ROUND(SUM(revenue)/COUNT(DISTINCT invoice_no), 2)        AS avg_order_value
            FROM fact_sales""",

        "Q2 — Monthly Revenue Trend": """
            SELECT year_month,
                   ROUND(SUM(revenue), 2)                                   AS monthly_revenue,
                   COUNT(DISTINCT invoice_no)                               AS orders,
                   COUNT(DISTINCT customer_id)                              AS active_customers,
                   ROUND(SUM(revenue)/COUNT(DISTINCT invoice_no), 2)        AS aov
            FROM fact_sales
            GROUP BY year_month ORDER BY year_month""",

        "Q3 — Top 10 Customers by LTV": """
            SELECT s.customer_id,
                   c.segment,
                   c.churn_risk,
                   COUNT(DISTINCT s.invoice_no)                             AS orders,
                   ROUND(SUM(s.revenue), 2)                                 AS lifetime_value,
                   ROUND(c.churn_prob*100, 1)                               AS churn_pct
            FROM fact_sales s
            JOIN dim_customer c ON s.customer_id = c.customer_id
            GROUP BY s.customer_id, c.segment, c.churn_risk, c.churn_prob
            ORDER BY lifetime_value DESC LIMIT 10""",

        "Q4 — Revenue by Country": """
            SELECT country,
                   ROUND(total_revenue, 2)                                  AS revenue,
                   total_orders,
                   total_customers,
                   ROUND(revenue_pct, 2)                                    AS share_pct,
                   ROUND(avg_ltv, 2)                                        AS avg_customer_ltv
            FROM dim_country ORDER BY revenue DESC""",

        "Q5 — Top 15 Products": """
            SELECT stock_code,
                   description,
                   total_qty AS units_sold,
                   order_count,
                   ROUND(avg_price, 2)  AS avg_price,
                   ROUND(total_rev, 2)  AS revenue
            FROM dim_product
            ORDER BY revenue DESC LIMIT 15""",

        "Q6 — Segment Revenue Summary": """
            SELECT segment,
                   COUNT(*)                     AS customers,
                   ROUND(AVG(recency), 1)        AS avg_recency,
                   ROUND(AVG(frequency), 1)      AS avg_frequency,
                   ROUND(SUM(monetary), 2)       AS total_revenue,
                   ROUND(AVG(clv), 2)            AS avg_clv
            FROM dim_customer
            GROUP BY segment ORDER BY total_revenue DESC""",

        "Q7 — At-Risk High-Value Customers (Win-Back List)": """
            SELECT customer_id,
                   segment,
                   recency AS days_inactive,
                   ROUND(monetary, 2)            AS lifetime_value,
                   churn_risk,
                   ROUND(churn_prob*100, 1)      AS churn_pct
            FROM dim_customer
            WHERE churn_risk IN ('High','Critical')
              AND monetary > 500
            ORDER BY monetary DESC, churn_prob DESC LIMIT 20""",

        "Q8 — Revenue by Hour of Day": """
            SELECT hour,
                   COUNT(DISTINCT invoice_no)    AS orders,
                   ROUND(SUM(revenue), 2)         AS revenue,
                   ROUND(AVG(revenue), 2)         AS avg_line_rev
            FROM fact_sales
            GROUP BY hour ORDER BY hour""",

        "Q9 — Repeat Purchase Rate by Country": """
            SELECT country,
                   COUNT(DISTINCT invoice_no)    AS total_orders,
                   COUNT(DISTINCT customer_id)   AS customers,
                   ROUND(COUNT(DISTINCT invoice_no)*1.0 /
                         COUNT(DISTINCT customer_id), 2) AS orders_per_customer,
                   ROUND(SUM(revenue)/COUNT(DISTINCT invoice_no), 2) AS avg_basket
            FROM fact_sales
            WHERE country != 'United Kingdom'
            GROUP BY country HAVING customers >= 5
            ORDER BY orders_per_customer DESC LIMIT 12""",

        "Q10 — Average Basket Size by Weekday": """
            SELECT weekday,
                   COUNT(DISTINCT invoice_no)    AS orders,
                   ROUND(SUM(revenue)/COUNT(DISTINCT invoice_no), 2) AS avg_basket,
                   ROUND(SUM(revenue), 2)        AS total_revenue
            FROM fact_sales
            GROUP BY weekday ORDER BY total_revenue DESC""",
    }

    for label, sql in queries.items():
        run_query(conn, sql, label)


if __name__ == "__main__":
    conn = get_conn()
    create_schema(conn)
    load_data(conn)
    run_all_queries(conn)
    conn.close()
    log.info(f"Database saved: {DB_PATH}")
