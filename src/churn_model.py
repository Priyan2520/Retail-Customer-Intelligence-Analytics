"""
churn_model.py
Retail Customer Intelligence & Sales Analytics Platform
--------------------------------------------------------
Author      : Priya Pradeep Nakate
Organization: Syntecxhub
Role        : Data Analytics Intern
Duration    : 23 May 2026 – 30 May 2026
--------------------------------------------------------
Genuine predictive churn model using a proper holdout-window design.

Design rationale:
  Feature window : Dec 2010 – Sep 2011  (9 months of transactional history)
  Churn window   : Oct 2011 – Dec 2011  (3-month future observation period)
  Churn label    : 1 if customer did NOT purchase during the churn window
                   0 if customer DID purchase during the churn window

  This architecture avoids the common mistake of using recency (derived from
  all historical data) as both a feature AND an indirect label proxy, which
  produces artificially inflated accuracy. Here, features are computed from
  the feature window only; the label is derived from the separate future window.
"""

import pandas as pd
import numpy as np
import os
import sys
import warnings

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    classification_report, confusion_matrix,
    roc_auc_score, accuracy_score, f1_score,
    precision_score, recall_score,
)

warnings.filterwarnings("ignore")

sys.path.insert(0, os.path.dirname(__file__))
from utils import get_logger, CLEAN_PATH, CHURN_PATH

log = get_logger("churn_model")

# ---------------------------------------------------------------------------
# Window Definitions
# ---------------------------------------------------------------------------
FEATURE_WINDOW_END = pd.Timestamp("2011-09-30")
CHURN_WINDOW_START = pd.Timestamp("2011-10-01")
CHURN_WINDOW_END   = pd.Timestamp("2011-12-09")
SNAPSHOT_DATE      = FEATURE_WINDOW_END + pd.Timedelta(days=1)  # Oct 1 2011

FEATURE_COLS = [
    "Recency", "Frequency", "Monetary", "TotalItems",
    "UniqueProducts", "AvgOrderValue", "TenureDays",
    "RevenuePerOrder", "ProductBreadth", "PurchaseVelocity",
]


# ---------------------------------------------------------------------------
# 1. Feature Engineering (Feature Window Only)
# ---------------------------------------------------------------------------

def build_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute behavioral features from the feature window only (Dec 2010 – Sep 2011).
    Recency here is relative to Sep 30, 2011 — not the full dataset max.
    """
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df_feat = df[df["InvoiceDate"] <= FEATURE_WINDOW_END].copy()
    df_feat["Revenue"] = df_feat["Quantity"] * df_feat["UnitPrice"]
    df["Revenue"]      = df["Quantity"] * df["UnitPrice"]

    log.info(f"Feature window: {df_feat['InvoiceDate'].min().date()} → {FEATURE_WINDOW_END.date()}")
    log.info(f"Customers in feature window: {df_feat['CustomerID'].nunique():,}")

    per_invoice = df_feat.groupby("InvoiceNo")["Revenue"].sum().reset_index()
    per_invoice.columns = ["InvoiceNo", "InvoiceValue"]
    df_feat = df_feat.merge(per_invoice, on="InvoiceNo", how="left")

    features = df_feat.groupby("CustomerID").agg(
        Recency        = ("InvoiceDate", lambda x: (SNAPSHOT_DATE - x.max()).days),
        Frequency      = ("InvoiceNo",   "nunique"),
        Monetary       = ("Revenue",     "sum"),
        TotalItems     = ("Quantity",    "sum"),
        UniqueProducts = ("StockCode",   "nunique"),
        AvgOrderValue  = ("InvoiceValue","mean"),
        TenureDays     = ("InvoiceDate", lambda x: (x.max() - x.min()).days),
    ).reset_index()

    features["RevenuePerOrder"]  = (features["Monetary"] / features["Frequency"]).fillna(0)
    features["ProductBreadth"]   = (features["UniqueProducts"] / features["Frequency"]).fillna(0)
    features["PurchaseVelocity"] = np.where(
        features["Frequency"] > 1,
        features["TenureDays"] / (features["Frequency"] - 1),
        features["TenureDays"] + 1,
    )
    return features


# ---------------------------------------------------------------------------
# 2. Churn Label (Future Holdout Window)
# ---------------------------------------------------------------------------

def attach_churn_label(features: pd.DataFrame, df: pd.DataFrame) -> pd.DataFrame:
    """
    Label = 1 if customer made ZERO purchases in Oct–Dec 2011 (churned).
    Label = 0 if customer DID purchase in Oct–Dec 2011 (retained).
    """
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    churn_window = df[
        (df["InvoiceDate"] >= CHURN_WINDOW_START) &
        (df["InvoiceDate"] <= CHURN_WINDOW_END)
    ]
    active_in_future = set(churn_window["CustomerID"].unique())
    features["Churned"] = (~features["CustomerID"].isin(active_in_future)).astype(int)

    churn_rate = features["Churned"].mean()
    log.info(
        f"Churn label attached (Oct–Dec 2011 holdout). "
        f"Churn rate: {churn_rate:.1%} "
        f"({features['Churned'].sum():,} churned / {len(features):,} customers)"
    )
    return features


# ---------------------------------------------------------------------------
# 3. Train Model
# ---------------------------------------------------------------------------

def train_model(features: pd.DataFrame):
    """
    Train Random Forest churn classifier.
    Returns model, scaler, test split, predictions and evaluation dict.
    """
    X = features[FEATURE_COLS].copy().fillna(features[FEATURE_COLS].median())
    y = features["Churned"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    scaler  = StandardScaler()
    X_tr_sc = scaler.fit_transform(X_train)
    X_te_sc = scaler.transform(X_test)

    model = RandomForestClassifier(
        n_estimators     = 300,
        max_depth        = 6,
        min_samples_leaf = 8,
        class_weight     = "balanced",
        random_state     = 42,
        n_jobs           = -1,
    )
    model.fit(X_tr_sc, y_train)

    y_pred = model.predict(X_te_sc)
    y_prob = model.predict_proba(X_te_sc)[:, 1]

    cv_scores = cross_val_score(model, X_tr_sc, y_train, cv=5, scoring="roc_auc")

    metrics = {
        "accuracy"          : round(accuracy_score(y_test, y_pred) * 100, 2),
        "precision"         : round(precision_score(y_test, y_pred) * 100, 2),
        "recall"            : round(recall_score(y_test, y_pred) * 100, 2),
        "f1"                : round(f1_score(y_test, y_pred) * 100, 2),
        "roc_auc"           : round(roc_auc_score(y_test, y_prob), 4),
        "cv_auc_mean"       : round(cv_scores.mean(), 4),
        "cv_auc_std"        : round(cv_scores.std(), 4),
        "confusion_matrix"  : confusion_matrix(y_test, y_pred),
        "feature_importance": pd.Series(
            model.feature_importances_, index=FEATURE_COLS
        ).sort_values(ascending=False),
    }

    _print_evaluation(metrics, y_test, y_pred)
    return model, scaler, X_test, y_test, y_pred, y_prob, metrics


def _print_evaluation(metrics: dict, y_test, y_pred):
    cm = metrics["confusion_matrix"]
    print("\n" + "=" * 62)
    print("  CHURN PREDICTION — MODEL EVALUATION")
    print("=" * 62)
    print(f"  Model          : Random Forest (300 trees, depth 6)")
    print(f"  Train Period   : Dec 2010 – Sep 2011")
    print(f"  Predict Period : Oct 2011 – Dec 2011 (held out)")
    print()
    print(f"  Accuracy       : {metrics['accuracy']}%")
    print(f"  Precision      : {metrics['precision']}%")
    print(f"  Recall         : {metrics['recall']}%")
    print(f"  F1 Score       : {metrics['f1']}%")
    print(f"  ROC-AUC        : {metrics['roc_auc']}")
    print(f"  CV AUC (5-fold): {metrics['cv_auc_mean']} ± {metrics['cv_auc_std']}")
    print()
    print(f"  Confusion Matrix:")
    print(f"    TN={cm[0,0]:4d}  FP={cm[0,1]:4d}  (Actual Active)")
    print(f"    FN={cm[1,0]:4d}  TP={cm[1,1]:4d}  (Actual Churned)")
    print()
    print(f"  Top Feature Importances:")
    for feat, imp in metrics["feature_importance"].head(6).items():
        print(f"    {feat:<22}: {imp:.3f} ({imp*100:.1f}%)")
    print("=" * 62)


# ---------------------------------------------------------------------------
# 4. Score All Customers
# ---------------------------------------------------------------------------

def score_all_customers(model, scaler, features: pd.DataFrame) -> pd.DataFrame:
    """Apply trained model to all customers. Adds ChurnProbability + ChurnRisk."""
    X = features[FEATURE_COLS].copy().fillna(features[FEATURE_COLS].median())
    features = features.copy()
    features["ChurnProbability"] = model.predict_proba(scaler.transform(X))[:, 1]
    features["ChurnRisk"] = pd.cut(
        features["ChurnProbability"],
        bins=[0, 0.35, 0.55, 0.75, 1.01],
        labels=["Low", "Medium", "High", "Critical"],
    )
    return features


# ---------------------------------------------------------------------------
# 5. Main
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    try:
        df = pd.read_csv(CLEAN_PATH, dtype={"CustomerID": str})
    except FileNotFoundError:
        log.error(f"Clean data not found at {CLEAN_PATH}. Run cleaning.py first.")
        raise

    features = build_features(df)
    features = attach_churn_label(features, df)
    model, scaler, X_test, y_test, y_pred, y_prob, metrics = train_model(features)
    features = score_all_customers(model, scaler, features)
    features.to_csv(CHURN_PATH, index=False)

    print(f"\nChurn scores saved for {len(features):,} customers → {CHURN_PATH}")
    print(features["ChurnRisk"].value_counts())
