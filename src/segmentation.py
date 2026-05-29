"""
segmentation.py
Retail Customer Intelligence & Sales Analytics Platform
--------------------------------------------------------
Author      : Priya Pradeep Nakate
Organization: Syntecxhub
Role        : Data Analytics Intern
Duration    : 23 May 2026 – 30 May 2026
--------------------------------------------------------
RFM scoring, customer segmentation, Customer Lifetime Value (CLV),
and all advanced analytics visualisations:
  CLV = AvgOrderValue × PurchaseFrequencyRate × AvgCustomerLifespan

Advanced analytics (formerly in advanced_analytics.py — merged here):
  cohort_retention, pareto_analysis, seasonal_and_anomaly,
  basket_size_analysis, repeat_purchase_analysis,
  clv_distribution, geographic_analysis
"""

import pandas as pd
import numpy as np
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import sys
import os
import warnings

matplotlib.use("Agg")
warnings.filterwarnings("ignore")

sys.path.insert(0, os.path.dirname(__file__))
from utils import (
    get_logger, CLEAN_PATH, RFM_PATH, CLV_PATH,
    PALETTE as P, CHART_PALETTE, SEGMENT_COLORS,
    apply_dark_style, gbp_formatter, save_chart,
)

log = get_logger("segmentation")

SNAPSHOT_DATE = pd.Timestamp("2011-12-10")


# ── RFM ───────────────────────────────────────────────────────────────────

def compute_rfm(df: pd.DataFrame) -> pd.DataFrame:
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["Revenue"]     = df["Quantity"] * df["UnitPrice"]

    rfm = df.groupby("CustomerID").agg(
        LastPurchase = ("InvoiceDate", "max"),
        Frequency    = ("InvoiceNo",   "nunique"),
        Monetary     = ("Revenue",     "sum"),
    ).reset_index()

    rfm["Recency"] = (SNAPSHOT_DATE - rfm["LastPurchase"]).dt.days
    rfm = rfm.drop(columns="LastPurchase")

    # Quintile scores 1–5
    rfm["R"] = pd.qcut(rfm["Recency"],   q=5, labels=[5, 4, 3, 2, 1]).astype(int)
    rfm["F"] = pd.qcut(rfm["Frequency"].rank(method="first"), q=5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["M"] = pd.qcut(rfm["Monetary"].rank(method="first"),  q=5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["RFM_Score"] = rfm["R"] + rfm["F"] + rfm["M"]

    log.info(f"RFM computed for {len(rfm):,} customers")
    return rfm


def assign_segment(rfm: pd.DataFrame) -> pd.DataFrame:
    """Rule-based segmentation — priority-ordered, first match wins."""
    rules = [
        ("Champions",           lambda r, f, m: (r >= 4) & (f >= 4) & (m >= 4)),
        ("Cannot Lose Them",    lambda r, f, m: (r <= 2) & (f >= 4) & (m >= 4)),
        ("Loyal Customers",     lambda r, f, m: (f >= 3) & (m >= 3) & (r >= 2)),
        ("At Risk",             lambda r, f, m: (r <= 2) & (f >= 3) & (m >= 3)),
        ("Potential Loyalists", lambda r, f, m: (r >= 3) & (f <= 3) & (m >= 2)),
        ("New Customers",       lambda r, f, m: (r >= 4) & (f <= 1)),
        ("Promising",           lambda r, f, m: (r >= 3) & (f <= 2) & (m <= 2)),
        ("Needs Attention",     lambda r, f, m: (r == 2) & (f >= 2) & (m >= 2)),
        ("Hibernating",         lambda r, f, m: (r <= 2) & (f <= 2) & (m <= 2)),
        ("Lost",                lambda r, f, m: (r == 1) & (f == 1) & (m == 1)),
    ]
    rfm["Segment"] = "Other"
    for name, rule in rules:
        mask = rule(rfm["R"], rfm["F"], rfm["M"]) & (rfm["Segment"] == "Other")
        rfm.loc[mask, "Segment"] = name

    log.info("Segments assigned:\n" + rfm["Segment"].value_counts().to_string())
    return rfm


# ── CLV ───────────────────────────────────────────────────────────────────

def compute_clv(rfm: pd.DataFrame, df_raw: pd.DataFrame,
                avg_lifespan_years: float = 3.0) -> pd.DataFrame:
    """
    Simple historical CLV model:
        CLV = AvgOrderValue × PurchaseFrequencyRate × AvgCustomerLifespan

    PurchaseFrequencyRate = total orders / total customers
    AvgCustomerLifespan   = analyst input (default 3 years based on industry avg)

    This is a transparent, defensible model appropriate for a portfolio project.
    Production would use Pareto/NBD or BG/NBD for probabilistic CLV.
    """
    df_raw["Revenue"] = df_raw["Quantity"] * df_raw["UnitPrice"]

    order_val       = df_raw.groupby("InvoiceNo")["Revenue"].sum()
    avg_order_value = order_val.mean()
    purchase_freq   = rfm["Frequency"].sum() / len(rfm)

    rfm = rfm.copy()
    rfm["AvgOrderValue"] = df_raw.groupby("CustomerID").apply(
        lambda g: g.groupby("InvoiceNo")["Revenue"].sum().mean()
    ).reindex(rfm["CustomerID"].values).values

    rfm["CLV"] = (
        rfm["AvgOrderValue"].fillna(avg_order_value)
        * purchase_freq
        * avg_lifespan_years * 365 / 30   # annual frequency
    ).round(2)

    # CLV tier
    rfm["CLV_Tier"] = pd.qcut(
        rfm["CLV"], q=4,
        labels=["Bronze", "Silver", "Gold", "Platinum"]
    )

    log.info(f"CLV computed. Avg CLV: £{rfm['CLV'].mean():.2f} | Max CLV: £{rfm['CLV'].max():.2f}")
    return rfm


# ── Summary ───────────────────────────────────────────────────────────────

def segment_summary(rfm: pd.DataFrame) -> pd.DataFrame:
    summary = rfm.groupby("Segment").agg(
        Customers    = ("CustomerID", "count"),
        AvgRecency   = ("Recency",    "mean"),
        AvgFrequency = ("Frequency",  "mean"),
        AvgMonetary  = ("Monetary",   "mean"),
        TotalRevenue = ("Monetary",   "sum"),
        AvgCLV       = ("CLV",        "mean"),
    ).reset_index()
    summary["RevenuePct"]  = (summary["TotalRevenue"] / summary["TotalRevenue"].sum() * 100).round(2)
    summary["CustomerPct"] = (summary["Customers"]    / summary["Customers"].sum()    * 100).round(2)
    return summary.sort_values("TotalRevenue", ascending=False).reset_index(drop=True)


# ═══════════════════════════════════════════════════════════════════════════
# ADVANCED ANALYTICS VISUALISATIONS
# (merged from advanced_analytics.py)
# ═══════════════════════════════════════════════════════════════════════════

def cohort_retention(df: pd.DataFrame):
    """Generate cohort retention heatmap (screenshot 12)."""
    df = df.copy()
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["Revenue"]     = df["Quantity"] * df["UnitPrice"]
    df["OrderMonth"]  = df["InvoiceDate"].dt.to_period("M")

    cohort_map = df.groupby("CustomerID")["OrderMonth"].min().rename("CohortMonth")
    df = df.join(cohort_map, on="CustomerID")
    df["CohortIndex"] = (df["OrderMonth"] - df["CohortMonth"]).apply(lambda x: x.n)

    pivot     = df.groupby(["CohortMonth", "CohortIndex"])["CustomerID"].nunique().reset_index()
    pivot     = pivot.pivot(index="CohortMonth", columns="CohortIndex", values="CustomerID")
    retention = pivot.divide(pivot.iloc[:, 0], axis=0) * 100
    retention = retention.iloc[:, :12]

    fig, ax = plt.subplots(figsize=(16, 9), facecolor=P["bg"])
    ax.set_facecolor(P["bg"])
    sns.heatmap(
        retention, ax=ax, cmap="YlOrRd", linewidths=0.4, linecolor=P["bg"],
        annot=True, fmt=".0f", annot_kws={"size": 8, "color": "white"},
        cbar_kws={"label": "Retention %", "shrink": 0.6}, vmin=0, vmax=100,
    )
    ax.set_title(
        "Customer Cohort Retention Analysis\n% of cohort still active N months after first purchase",
        color=P["text"], fontsize=15, fontweight="bold", pad=20,
    )
    ax.set_xlabel("Months Since First Purchase", color=P["muted"], fontsize=11)
    ax.set_ylabel("Acquisition Cohort",          color=P["muted"], fontsize=11)
    plt.setp(ax.get_xticklabels(), color=P["text"], fontsize=9)
    plt.setp(ax.get_yticklabels(), color=P["text"], fontsize=9, rotation=0)
    ax.collections[0].colorbar.ax.tick_params(colors=P["text"])
    ax.collections[0].colorbar.ax.yaxis.label.set_color(P["text"])
    save_chart(fig, "12_cohort_retention.png")
    log.info(f"  Avg Month-1 retention: {retention.iloc[:, 1].mean():.1f}%")


def pareto_analysis(df: pd.DataFrame, rfm: pd.DataFrame):
    """Generate Pareto 80/20 analysis (screenshot 13)."""
    df["Revenue"] = df["Quantity"] * df["UnitPrice"]

    fig, axes = plt.subplots(1, 2, figsize=(16, 6), facecolor=P["bg"])
    for ax in axes:
        ax.set_facecolor(P["surface"])

    def _pareto(ax, series, xlabel, title):
        s   = series.sort_values(ascending=False).reset_index(drop=True)
        cum = s.cumsum() / s.sum() * 100
        pct = (s.index + 1) / len(s) * 100
        ax.fill_between(pct, cum, alpha=0.15, color=P["primary"])
        ax.plot(pct, cum, color=P["primary"], linewidth=2.5)
        ax.axhline(80, color=P["amber"], linestyle="--", linewidth=1.5, label="80% Revenue")
        ax.axvline(20, color=P["teal"],  linestyle="--", linewidth=1.5, label="Top 20%")
        idx80 = int((cum >= 80).values.argmax())
        ax.annotate(
            f"{pct[idx80]:.1f}% of {xlabel}\ndrives 80% of revenue",
            xy=(pct[idx80], 80), xytext=(pct[idx80] + 8, 60),
            fontsize=9, color=P["text"],
            arrowprops=dict(arrowstyle="->", color=P["amber"]),
            bbox=dict(boxstyle="round", facecolor=P["surface"], edgecolor=P["border"]),
        )
        apply_dark_style(ax, title, f"Cumulative % of {xlabel}", "Cumulative % of Revenue")
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 102)
        ax.legend(fontsize=10, framealpha=0.3, labelcolor=P["text"],
                  facecolor=P["surface"], edgecolor=P["border"])

    _pareto(axes[0], rfm.set_index("CustomerID")["Monetary"], "Customers", "Revenue Concentration by Customer")
    _pareto(axes[1], df.groupby("StockCode")["Revenue"].sum(),  "Products",  "Revenue Concentration by Product")
    fig.suptitle("Pareto 80/20 Analysis", fontsize=18, color=P["text"], fontweight="bold", y=1.02)
    save_chart(fig, "13_pareto_analysis.png")
    log.info("Pareto analysis saved")


def seasonal_and_anomaly(df: pd.DataFrame):
    """Generate seasonal trend and anomaly detection chart (screenshot 14)."""
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["Revenue"]     = df["Quantity"] * df["UnitPrice"]

    weekly         = df.groupby(df["InvoiceDate"].dt.to_period("W").dt.start_time)["Revenue"].sum().reset_index()
    weekly.columns = ["Week", "Revenue"]
    weekly         = weekly.sort_values("Week").reset_index(drop=True)
    weekly["Roll4"]   = weekly["Revenue"].rolling(4, center=True).mean()
    weekly["RStd"]    = weekly["Revenue"].rolling(4, center=True).std()
    weekly["Upper"]   = weekly["Roll4"] + 1.5 * weekly["RStd"]
    weekly["Lower"]   = weekly["Roll4"] - 1.5 * weekly["RStd"]
    weekly["Anomaly"] = (weekly["Revenue"] > weekly["Upper"]) | (weekly["Revenue"] < weekly["Lower"])

    fig, axes = plt.subplots(2, 1, figsize=(16, 11), facecolor=P["bg"],
                              gridspec_kw={"height_ratios": [2.5, 1]})
    for ax in axes:
        ax.set_facecolor(P["surface"])

    ax = axes[0]
    ax.fill_between(weekly["Week"], weekly["Upper"], weekly["Lower"],
                    alpha=0.15, color=P["sky"], label="Normal Range (±1.5σ)")
    ax.plot(weekly["Week"], weekly["Revenue"], color=P["primary"], linewidth=2, alpha=0.9, label="Weekly Revenue")
    ax.plot(weekly["Week"], weekly["Roll4"],   color=P["amber"],  linewidth=2.5, linestyle="--", label="4-Week Trend")
    anom = weekly[weekly["Anomaly"]]
    ax.scatter(anom["Week"], anom["Revenue"], color=P["purple"], s=80, zorder=5,
               label=f"Anomaly ({len(anom)} weeks)", edgecolors="white")
    apply_dark_style(ax, "Weekly Revenue — Trend & Anomaly Detection", "", "Revenue")
    gbp_formatter(ax)
    ax.legend(fontsize=10, framealpha=0.3, labelcolor=P["text"],
              facecolor=P["surface"], edgecolor=P["border"])
    for lbl in ax.get_xticklabels():
        lbl.set_rotation(30)
        lbl.set_ha("right")

    ax2 = axes[1]
    weekly["Growth"] = weekly["Revenue"].pct_change() * 100
    gc = [P["teal"] if v >= 0 else P["primary"] for v in weekly["Growth"].fillna(0)]
    ax2.bar(weekly["Week"], weekly["Growth"].fillna(0), color=gc, width=5, edgecolor="none", alpha=0.85)
    ax2.axhline(0, color=P["border"], linewidth=1)
    apply_dark_style(ax2, "Week-over-Week Revenue Growth Rate", "", "Growth %")
    for lbl in ax2.get_xticklabels():
        lbl.set_rotation(30)
        lbl.set_ha("right")

    save_chart(fig, "14_seasonal_anomaly.png")
    log.info(f"  Anomaly weeks: {len(anom)}")


def basket_size_analysis(df: pd.DataFrame):
    """Generate basket size distribution chart (screenshot 15)."""
    df["Revenue"] = df["Quantity"] * df["UnitPrice"]
    basket = df.groupby("InvoiceNo")["Revenue"].sum()

    fig, axes = plt.subplots(1, 2, figsize=(16, 6), facecolor=P["bg"])
    for ax in axes:
        ax.set_facecolor(P["surface"])

    capped = basket.clip(upper=basket.quantile(0.95))
    axes[0].hist(capped, bins=50, color=P["sky"], edgecolor=P["bg"], alpha=0.85)
    axes[0].axvline(basket.median(), color=P["amber"],   linewidth=2, linestyle="--",
                    label=f"Median £{basket.median():.0f}")
    axes[0].axvline(basket.mean(),   color=P["primary"], linewidth=2, linestyle="--",
                    label=f"Mean £{basket.mean():.0f}")
    apply_dark_style(axes[0], "Basket Size Distribution (95th pct cap)", "Order Value (£)", "Orders")
    gbp_formatter(axes[0], "x")
    axes[0].legend(fontsize=10, framealpha=0.3, labelcolor=P["text"],
                   facecolor=P["surface"], edgecolor=P["border"])

    tiers = pd.cut(basket, bins=[0, 100, 500, 2000, np.inf],
                   labels=["Small\n£0-100", "Medium\n£100-500", "Large\n£500-2K", "Enterprise\n£2K+"])
    tr = basket.groupby(tiers).sum()
    tc = basket.groupby(tiers).count()
    bars = axes[1].bar(tr.index, tr.values,
                       color=[P["sky"], P["teal"], P["amber"], P["primary"]],
                       edgecolor="none", width=0.6)
    for bar, cnt in zip(bars, tc.values):
        axes[1].text(
            bar.get_x() + bar.get_width() / 2, bar.get_height() * 1.02,
            f"{cnt:,} orders", ha="center", va="bottom", color=P["text"], fontsize=10,
        )
    apply_dark_style(axes[1], "Revenue by Basket Size Tier", "Basket Tier", "Total Revenue")
    gbp_formatter(axes[1])
    save_chart(fig, "15_basket_analysis.png")
    log.info(f"  Median basket: £{basket.median():.2f}")


def repeat_purchase_analysis(df: pd.DataFrame):
    """Generate repeat purchase analysis chart (screenshot 16)."""
    df["Revenue"] = df["Quantity"] * df["UnitPrice"]
    oc  = df.groupby("CustomerID")["InvoiceNo"].nunique()
    one = (oc == 1).sum()
    rep = (oc > 1).sum()
    tot = len(oc)

    fig, axes = plt.subplots(1, 2, figsize=(16, 6), facecolor=P["bg"])
    for ax in axes:
        ax.set_facecolor(P["surface"])

    ax = axes[0]
    wedges, _, at = ax.pie(
        [one, rep],
        colors=[P["muted"], P["primary"]],
        labels=[f"One-Time\n{one:,} ({one/tot*100:.1f}%)", f"Repeat\n{rep:,} ({rep/tot*100:.1f}%)"],
        autopct="%.1f%%", startangle=90, pctdistance=0.75,
        wedgeprops=dict(width=0.55, edgecolor=P["bg"], linewidth=2),
    )
    for a in at:
        a.set_color(P["text"])
        a.set_fontsize(11)
    for t in ax.texts:
        t.set_color(P["text"])
    ax.set_title("One-Time vs Repeat Buyers", color=P["text"], fontsize=13, fontweight="bold")
    rev_ratio = (
        df[df["CustomerID"].isin(oc[oc > 1].index)]["Revenue"].sum()
        / max(1, df[df["CustomerID"].isin(oc[oc == 1].index)]["Revenue"].sum())
    )
    ax.text(0, 0, f"{rev_ratio:.1f}×\nrevenue\nper repeat\nbuyer",
            ha="center", va="center", color=P["text"], fontsize=10, fontweight="bold")

    ax2 = axes[1]
    pb  = df.groupby("StockCode")["CustomerID"].nunique()
    po  = df.groupby("StockCode")["InvoiceNo"].nunique()
    rr  = (po / pb).sort_values(ascending=False)
    el  = pb[pb >= 50].index
    top = rr[el].head(10)
    dm  = df.drop_duplicates("StockCode").set_index("StockCode")["Description"]
    lbs = [dm.get(c, c)[:30] for c in top.index]
    bars = ax2.barh(range(len(top)), top.values, color=CHART_PALETTE[:len(top)], height=0.65, edgecolor="none")
    ax2.set_yticks(range(len(top)))
    ax2.set_yticklabels(lbs, color=P["text"], fontsize=9)
    for bar, val in zip(bars, top.values):
        ax2.text(bar.get_width() + 0.05, bar.get_y() + bar.get_height() / 2,
                 f"{val:.1f}×", va="center", color=P["text"], fontsize=9)
    apply_dark_style(ax2, "Top Products by Orders-per-Buyer\n(min 50 unique buyers)", "Avg Orders per Buyer", "")
    ax2.invert_yaxis()
    save_chart(fig, "16_repeat_purchase.png")
    log.info(f"  Repeat buyer rate: {rep/tot*100:.1f}%")


def clv_distribution(rfm: pd.DataFrame):
    """Generate CLV distribution by segment and tier (screenshot 17)."""
    fig, axes = plt.subplots(1, 2, figsize=(16, 6), facecolor=P["bg"])
    for ax in axes:
        ax.set_facecolor(P["surface"])

    seg_ord  = rfm.groupby("Segment")["CLV"].median().sort_values(ascending=False).index
    data_bp  = [rfm[rfm["Segment"] == s]["CLV"].clip(upper=rfm["CLV"].quantile(0.95)).values
                for s in seg_ord]
    bp = axes[0].boxplot(data_bp, patch_artist=True, notch=False,
                          medianprops=dict(color="white", linewidth=2))
    for patch, seg in zip(bp["boxes"], seg_ord):
        patch.set_facecolor(SEGMENT_COLORS.get(seg, P["muted"]))
        patch.set_alpha(0.8)
    for el in ["whiskers", "caps", "fliers"]:
        for item in bp[el]:
            item.set_color(P["muted"])
    axes[0].set_xticks(range(1, len(seg_ord) + 1))
    axes[0].set_xticklabels([s.replace(" ", "\n") for s in seg_ord], fontsize=8, color=P["text"])
    apply_dark_style(axes[0], "CLV by Segment (95th pct cap)", "", "CLV (£)")
    gbp_formatter(axes[0])

    tier_data = rfm.groupby("CLV_Tier").agg(
        Customers=("CustomerID", "count"), TotalCLV=("CLV", "sum")
    ).reset_index()
    bars = axes[1].bar(
        tier_data["CLV_Tier"], tier_data["TotalCLV"],
        color=[P["muted"], P["sky"], P["amber"], P["primary"]], edgecolor="none", width=0.6,
    )
    for bar, row in zip(bars, tier_data.itertuples()):
        axes[1].text(
            bar.get_x() + bar.get_width() / 2, bar.get_height() * 1.02,
            f"{row.Customers:,} customers", ha="center", va="bottom", color=P["text"], fontsize=10,
        )
    apply_dark_style(axes[1], "Total CLV by Customer Tier", "CLV Tier", "Total Projected CLV (£)")
    gbp_formatter(axes[1])
    save_chart(fig, "17_clv_distribution.png")
    log.info("CLV distribution saved")


def geographic_analysis(df: pd.DataFrame):
    """Generate geographic revenue and LTV chart (screenshot 18)."""
    df["Revenue"] = df["Quantity"] * df["UnitPrice"]
    cr = df.groupby("Country").agg(
        Revenue   = ("Revenue",     "sum"),
        Orders    = ("InvoiceNo",   "nunique"),
        Customers = ("CustomerID",  "nunique"),
    ).reset_index()
    cr["Share"]  = cr["Revenue"] / cr["Revenue"].sum() * 100
    cr["AvgLTV"] = cr["Revenue"] / cr["Customers"]
    intl = cr[cr["Country"] != "United Kingdom"].sort_values("Revenue", ascending=False).head(12)

    fig, axes = plt.subplots(1, 2, figsize=(18, 7), facecolor=P["bg"])
    for ax in axes:
        ax.set_facecolor(P["surface"])

    clrs = [P["primary"] if i == 0 else P["amber"] if i < 3 else P["teal"] for i in range(len(intl))]
    bars = axes[0].barh(intl["Country"][::-1], intl["Revenue"][::-1],
                         color=clrs[::-1], height=0.65, edgecolor="none")
    for bar in bars:
        axes[0].text(bar.get_width() * 1.01, bar.get_y() + bar.get_height() / 2,
                     f"£{bar.get_width()/1000:.0f}K", va="center", color=P["text"], fontsize=9)
    apply_dark_style(axes[0], "International Revenue\n(excl. United Kingdom)", "Revenue (£)", "")
    gbp_formatter(axes[0], "x")
    axes[0].set_yticklabels(intl["Country"][::-1], color=P["text"], fontsize=10)

    top_ltv = intl.sort_values("AvgLTV", ascending=True).tail(10)
    clrs2   = [P["primary"] if v > 10000 else P["amber"] if v > 3000 else P["sky"] for v in top_ltv["AvgLTV"]]
    bars2   = axes[1].barh(top_ltv["Country"], top_ltv["AvgLTV"], color=clrs2, height=0.65, edgecolor="none")
    for bar, row in zip(bars2, top_ltv.itertuples()):
        axes[1].text(bar.get_width() * 1.01, bar.get_y() + bar.get_height() / 2,
                     f"£{bar.get_width():,.0f} ({row.Customers} cust)",
                     va="center", color=P["text"], fontsize=8.5)
    apply_dark_style(axes[1], "Avg Customer LTV by Country\n(international markets)",
                     "Avg Revenue per Customer (£)", "")
    gbp_formatter(axes[1], "x")
    axes[1].set_yticklabels(top_ltv["Country"], color=P["text"], fontsize=10)
    save_chart(fig, "18_geographic_analysis.png")

    top = intl.sort_values("AvgLTV", ascending=False).iloc[0]
    log.info(f"  Top LTV market: {top.Country} — £{top.AvgLTV:,.0f} avg ({int(top.Customers)} customers)")


# ── Main ──────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    df  = pd.read_csv(CLEAN_PATH, dtype={"CustomerID": str, "InvoiceNo": str})
    rfm = compute_rfm(df)
    rfm = assign_segment(rfm)
    rfm = compute_clv(rfm, df)
    rfm.to_csv(RFM_PATH, index=False)
    print(segment_summary(rfm).to_string(index=False))

    # Regenerate all advanced analytics screenshots
    print("\n[1/7] Cohort retention …");   cohort_retention(df)
    print("[2/7] Pareto …");              pareto_analysis(df, rfm)
    print("[3/7] Seasonal + anomaly …");  seasonal_and_anomaly(df)
    print("[4/7] Basket size …");         basket_size_analysis(df)
    print("[5/7] Repeat purchase …");     repeat_purchase_analysis(df)
    print("[6/7] CLV distribution …");    clv_distribution(rfm)
    print("[7/7] Geographic …");          geographic_analysis(df)
    print("\n✅ All segmentation and advanced analytics charts generated.")
