"""
feature_engineering.py
Retail Customer Intelligence & Sales Analytics Platform
--------------------------------------------------------
Creates all derived features used across EDA, segmentation, and ML:
  - Transaction-level: Revenue, temporal fields
  - Customer-level: RFM base metrics, CLV inputs, basket signals
  - Cohort label: acquisition month per customer
"""

import pandas as pd
import numpy as np
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from utils import get_logger, CLEAN_PATH

log = get_logger("feature_engineering")


def add_transaction_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Transaction-level features every analysis layer uses.
    These are deterministic derivations — no business assumptions needed.
    """
    df = df.copy()
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

    # Revenue is the core monetary fact
    df["Revenue"]    = df["Quantity"] * df["UnitPrice"]

    # Time decomposition for trend and heatmap analysis
    df["Year"]       = df["InvoiceDate"].dt.year
    df["Month"]      = df["InvoiceDate"].dt.month
    df["Day"]        = df["InvoiceDate"].dt.day
    df["Weekday"]    = df["InvoiceDate"].dt.day_name()
    df["Hour"]       = df["InvoiceDate"].dt.hour
    df["YearMonth"]  = df["InvoiceDate"].dt.to_period("M").astype(str)
    df["Quarter"]    = df["InvoiceDate"].dt.quarter

    # Weekend flag — useful for basket analysis
    df["IsWeekend"]  = df["InvoiceDate"].dt.dayofweek.isin([5, 6]).astype(int)

    log.info("Transaction features added: Revenue, Year, Month, Day, Weekday, Hour, YearMonth, Quarter, IsWeekend")
    return df


def build_customer_features(df: pd.DataFrame, snapshot_date: pd.Timestamp = None) -> pd.DataFrame:
    """
    Aggregate transaction-level data into customer-level behavioral features.
    snapshot_date defaults to day after last transaction (simulates 'as of today').
    """
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    if snapshot_date is None:
        snapshot_date = df["InvoiceDate"].max() + pd.Timedelta(days=1)

    # Invoice-level order values (needed for avg basket)
    order_vals = df.groupby("InvoiceNo")["Revenue"].sum().rename("OrderValue")
    df = df.join(order_vals, on="InvoiceNo")

    cust = df.groupby("CustomerID").agg(
        TotalRevenue      = ("Revenue",     "sum"),
        OrderCount        = ("InvoiceNo",   "nunique"),
        TotalItems        = ("Quantity",    "sum"),
        UniqueProducts    = ("StockCode",   "nunique"),
        AvgBasketSize     = ("OrderValue",  "mean"),
        FirstPurchase     = ("InvoiceDate", "min"),
        LastPurchase      = ("InvoiceDate", "max"),
        UniqueCountries   = ("Country",     "nunique"),
    ).reset_index()

    cust["Recency"]           = (snapshot_date - cust["LastPurchase"]).dt.days
    cust["TenureDays"]        = (cust["LastPurchase"] - cust["FirstPurchase"]).dt.days
    cust["RevenuePerOrder"]   = cust["TotalRevenue"] / cust["OrderCount"]
    cust["ItemsPerOrder"]     = cust["TotalItems"]   / cust["OrderCount"]
    cust["ProductBreadth"]    = cust["UniqueProducts"] / cust["OrderCount"]
    cust["PurchaseVelocity"]  = np.where(
        cust["OrderCount"] > 1,
        cust["TenureDays"] / (cust["OrderCount"] - 1),
        cust["TenureDays"] + 1,
    )
    # Cohort: month of first purchase (used in cohort retention analysis)
    cust["CohortMonth"] = cust["FirstPurchase"].dt.to_period("M").astype(str)

    log.info(f"Customer features built for {len(cust):,} customers (snapshot: {snapshot_date.date()})")
    return cust


if __name__ == "__main__":
    df = pd.read_csv(CLEAN_PATH, dtype={"CustomerID": str, "InvoiceNo": str, "StockCode": str})
    df = add_transaction_features(df)
    cust = build_customer_features(df)
    print(cust.describe().round(2).T)
