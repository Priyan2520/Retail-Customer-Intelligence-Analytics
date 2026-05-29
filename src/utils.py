"""
utils.py
Retail Customer Intelligence & Sales Analytics Platform
--------------------------------------------------------
Author      : Priya Pradeep Nakate
Organization: Syntecxhub
Role        : Data Analytics Intern
Duration    : 23 May 2026 – 30 May 2026
--------------------------------------------------------
Shared utilities: styling constants, reusable chart helpers,
logging setup, and path management.
"""

import os
import logging
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd


# ── Project paths ─────────────────────────────────────────────────────────
BASE_DIR    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_PATH    = os.path.join(BASE_DIR, "data", "raw",     "OnlineRetail.csv")
CLEAN_PATH  = os.path.join(BASE_DIR, "data", "cleaned", "clean_online_retail.csv")
RFM_PATH    = os.path.join(BASE_DIR, "data", "cleaned", "rfm_segmented.csv")
CLV_PATH    = os.path.join(BASE_DIR, "data", "cleaned", "clv_scores.csv")
CHURN_PATH  = os.path.join(BASE_DIR, "data", "cleaned", "churn_scores.csv")
SS_DIR      = os.path.join(BASE_DIR, "screenshots")
DB_PATH     = os.path.join(BASE_DIR, "data", "retail_intelligence.db")


# ── Design system ─────────────────────────────────────────────────────────
PALETTE = {
    "bg":      "#0D1117",   # GitHub dark background
    "surface": "#161B22",   # Card surface
    "border":  "#30363D",   # Subtle border
    "primary": "#E94560",   # Crimson — primary accent
    "amber":   "#F5A623",   # Amber — secondary
    "teal":    "#00D4AA",   # Teal — positive
    "sky":     "#4CC9F0",   # Sky blue
    "purple":  "#C77DFF",   # Purple
    "text":    "#E6EDF3",   # Primary text
    "muted":   "#8B949E",   # Muted text
}

SEGMENT_COLORS = {
    "Champions":           "#E94560",
    "Loyal Customers":     "#F5A623",
    "Potential Loyalists": "#00D4AA",
    "New Customers":       "#4CC9F0",
    "Promising":           "#8ECAE6",
    "Needs Attention":     "#FB8500",
    "At Risk":             "#F72585",
    "Cannot Lose Them":    "#FF006E",
    "Hibernating":         "#6C757D",
    "Lost":                "#343A40",
    "Other":               "#ADB5BD",
}

CHART_PALETTE = [
    "#E94560", "#F5A623", "#00D4AA", "#4CC9F0",
    "#C77DFF", "#F72585", "#FB8500", "#8ECAE6",
    "#48CAE4", "#90E0EF",
]


# ── Logging ───────────────────────────────────────────────────────────────
def get_logger(name: str) -> logging.Logger:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(message)s",
        datefmt="%H:%M:%S",
    )
    return logging.getLogger(name)


# ── Chart helpers ─────────────────────────────────────────────────────────
def apply_dark_style(ax, title: str = "", xlabel: str = "", ylabel: str = ""):
    """Apply consistent dark theme to any Axes object."""
    P = PALETTE
    ax.set_facecolor(P["surface"])
    ax.figure.set_facecolor(P["bg"])
    ax.tick_params(colors=P["text"], labelsize=10)
    for spine in ax.spines.values():
        spine.set_edgecolor(P["border"])
    if title:
        ax.set_title(title, color=P["text"], fontsize=14,
                     fontweight="bold", pad=16)
    if xlabel:
        ax.set_xlabel(xlabel, color=P["muted"], fontsize=11)
    if ylabel:
        ax.set_ylabel(ylabel, color=P["muted"], fontsize=11)
    ax.grid(axis="y", alpha=0.08, color=P["text"], linestyle="--")


def gbp_formatter(ax, axis="y"):
    """Format axis ticks as £ values (K/M abbreviated)."""
    def _fmt(x, _):
        if abs(x) >= 1_000_000:
            return f"£{x/1_000_000:.1f}M"
        if abs(x) >= 1_000:
            return f"£{x/1_000:.0f}K"
        return f"£{x:.0f}"
    if axis == "y":
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(_fmt))
    else:
        ax.xaxis.set_major_formatter(mticker.FuncFormatter(_fmt))


def pct_formatter(ax, axis="y"):
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:.0f}%"))


def save_chart(fig, filename: str, tight: bool = True):
    os.makedirs(SS_DIR, exist_ok=True)
    path = os.path.join(SS_DIR, filename)
    if tight:
        fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    return path


def annotate_bars_h(ax, bars, fmt="£{:.0f}K", divisor=1000):
    """Annotate horizontal bars with value labels."""
    for bar in bars:
        w = bar.get_width()
        label = fmt.format(w / divisor)
        ax.text(
            w * 1.01, bar.get_y() + bar.get_height() / 2,
            label, va="center", color=PALETTE["text"], fontsize=9,
        )
