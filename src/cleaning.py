"""
cleaning.py
Retail Customer Intelligence & Sales Analytics Platform
--------------------------------------------------------
Author      : Priya Pradeep Nakate
Organization: Syntecxhub
Role        : Data Analytics Intern
Duration    : 23 May 2026 – 30 May 2026
--------------------------------------------------------
Modular, production-quality ETL pipeline.
Every cleaning step is documented with business rationale.
"""

import pandas as pd
import numpy as np
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))
from utils import get_logger, RAW_PATH, CLEAN_PATH

log = get_logger("cleaning")


# ── 1. Load ───────────────────────────────────────────────────────────────

def load_raw(path: str = RAW_PATH) -> pd.DataFrame:
    """
    Load the raw CSV. latin-1 encoding is required because UK product
    descriptions contain special characters (umlauts, accents, symbols).
    Falls back to utf-8 with error replacement if latin-1 fails.
    Explicit dtype for ID fields avoids silent integer coercion.
    """
    try:
        df = pd.read_csv(
            path, encoding="latin-1",
            dtype={"InvoiceNo": str, "StockCode": str, "CustomerID": str},
        )
    except UnicodeDecodeError:
        log.warning("latin-1 encoding failed — retrying with utf-8 (errors=replace)")
        df = pd.read_csv(
            path, encoding="utf-8", errors="replace",
            dtype={"InvoiceNo": str, "StockCode": str, "CustomerID": str},
        )
    log.info(f"Loaded  {df.shape[0]:>9,} rows × {df.shape[1]} cols from raw file")
    return df


# ── 2. Audit ──────────────────────────────────────────────────────────────

def audit(df: pd.DataFrame) -> dict:
    result = {
        "rows":             len(df),
        "duplicates":       int(df.duplicated().sum()),
        "cancellations":    int(df["InvoiceNo"].str.startswith("C", na=False).sum()),
        "neg_qty":          int((df["Quantity"] < 0).sum()),
        "zero_price":       int((df["UnitPrice"] <= 0).sum()),
        "null_customerid":  int(df["CustomerID"].isna().sum()),
        "unique_customers": int(df["CustomerID"].nunique()),
        "unique_countries": int(df["Country"].nunique()),
        "date_min":         df["InvoiceDate"].min(),
        "date_max":         df["InvoiceDate"].max(),
    }
    print("\n" + "─" * 52)
    print("  DATA QUALITY AUDIT")
    print("─" * 52)
    for k, v in result.items():
        label = k.replace("_", " ").title()
        print(f"  {label:<24}: {v:,}" if isinstance(v, int) else f"  {label:<24}: {v}")
    print("─" * 52 + "\n")
    return result


# ── 3. Cleaning steps ─────────────────────────────────────────────────────

def _drop_duplicates(df):
    before = len(df)
    df = df.drop_duplicates()
    log.info(f"Duplicates removed     : {before - len(df):>6,}")
    return df


def _drop_cancellations(df):
    before = len(df)
    df = df[~df["InvoiceNo"].str.startswith("C", na=False)].copy()
    log.info(f"Cancellations removed  : {before - len(df):>6,}")
    return df


def _drop_invalid_qty(df):
    before = len(df)
    df = df[df["Quantity"] > 0].copy()
    log.info(f"Invalid quantity rows  : {before - len(df):>6,}")
    return df


def _drop_invalid_price(df):
    before = len(df)
    df = df[df["UnitPrice"] > 0].copy()
    log.info(f"Invalid price rows     : {before - len(df):>6,}")
    return df


def _drop_missing_customer(df):
    before = len(df)
    df = df.dropna(subset=["CustomerID"]).copy()
    log.info(f"Missing CustomerID     : {before - len(df):>6,}")
    return df


def _parse_dates(df):
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    return df


def _standardize_text(df):
    df["Description"] = df["Description"].str.strip().str.title()
    df["Country"]     = df["Country"].str.strip().str.title()
    df["StockCode"]   = df["StockCode"].str.strip().str.upper()
    return df


# ── 4. Pipeline ───────────────────────────────────────────────────────────

def run_pipeline(df: pd.DataFrame) -> pd.DataFrame:
    log.info("Starting cleaning pipeline …")
    df = _drop_duplicates(df)
    df = _drop_cancellations(df)
    df = _drop_invalid_qty(df)
    df = _drop_invalid_price(df)
    df = _drop_missing_customer(df)
    df = _parse_dates(df)
    df = _standardize_text(df)
    df = df.reset_index(drop=True)
    log.info(f"Pipeline complete → {len(df):,} rows remaining")
    return df


def export(df: pd.DataFrame, path: str = CLEAN_PATH):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=False)
    log.info(f"Exported → {path}")


# ── Main ──────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    df_raw   = load_raw()
    audit(df_raw)
    df_clean = run_pipeline(df_raw)
    export(df_clean)
