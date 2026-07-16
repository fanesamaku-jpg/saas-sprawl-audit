"""
SaaS Subscription Sprawl Audit — quantifies a cost almost every business
carries but rarely measures: monthly spend on tools nobody's using,
duplicate tools covering the same job, and licensed seats sitting empty.
"""
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "meridian_saas_subscriptions.csv"

UNUSED_THRESHOLD_DAYS = 60
SEAT_WASTE_COST_THRESHOLD = 0.3  # flag if less than 30% of licensed seats are active


def load_data():
    return pd.read_csv(DATA_PATH)


def total_spend_summary(df):
    return {
        "total_monthly_spend": round(df["monthly_cost_zar"].sum(), 2),
        "total_annual_spend": round(df["monthly_cost_zar"].sum() * 12, 2),
        "n_tools": len(df),
    }


def unused_tools(df):
    """Tools nobody's logged into in 60+ days — pure cost, no value."""
    unused = df[df["last_login_days_ago"] >= UNUSED_THRESHOLD_DAYS].copy()
    return unused.sort_values("monthly_cost_zar", ascending=False)


def duplicate_categories(df):
    """Categories with more than one tool — a real consolidation
    opportunity, since most companies don't need 2-3 tools doing the
    same job."""
    category_counts = df.groupby("category").size()
    duplicate_cats = category_counts[category_counts > 1].index.tolist()

    duplicates = df[df["category"].isin(duplicate_cats)].copy()
    return duplicates.sort_values(["category", "monthly_cost_zar"], ascending=[True, False])


def seat_waste(df):
    """Licensed seats sitting empty — you're paying per-seat pricing for
    people who aren't there."""
    df = df.copy()
    df["utilization_pct"] = (df["active_users_30d"] / df["licensed_seats"] * 100).round(1)
    df["wasted_seats"] = df["licensed_seats"] - df["active_users_30d"]
    df["cost_per_seat"] = df["monthly_cost_zar"] / df["licensed_seats"]
    df["wasted_seat_cost"] = (df["wasted_seats"] * df["cost_per_seat"]).round(2)

    underutilized = df[df["utilization_pct"] < SEAT_WASTE_COST_THRESHOLD * 100]
    return underutilized.sort_values("wasted_seat_cost", ascending=False)


def sprawl_checklist(df):
    """
    Data Science for Business checklist — Expected Value Framework:
    converts three separate sprawl patterns (unused tools, duplicate
    categories, wasted seats) into one defensible total savings figure,
    since that's the number that actually justifies a cleanup effort.
    """
    unused = unused_tools(df)
    duplicates = duplicate_categories(df)
    wasted = seat_waste(df)

    unused_monthly = unused["monthly_cost_zar"].sum()

    # For duplicates, assume the LOWEST-cost tool per category could be
    # cancelled if consolidating onto the highest-usage one — a defensible,
    # conservative savings estimate, not "cancel everything"
    duplicate_savings = 0
    for category, group in duplicates.groupby("category"):
        if len(group) > 1:
            # keep the tool with the highest active users, sum the rest as recoverable
            sorted_group = group.sort_values("active_users_30d", ascending=False)
            recoverable = sorted_group.iloc[1:]["monthly_cost_zar"].sum()
            duplicate_savings += recoverable

    wasted_seat_monthly = wasted["wasted_seat_cost"].sum()

    # avoid double-counting: a tool that's both unused AND duplicate only
    # counted once, under "unused" (the stronger, more certain signal)
    duplicate_savings_adjusted = duplicates[~duplicates["tool_name"].isin(unused["tool_name"])]
    duplicate_savings_final = 0
    for category, group in duplicate_savings_adjusted.groupby("category"):
        if len(group) > 1:
            sorted_group = group.sort_values("active_users_30d", ascending=False)
            recoverable = sorted_group.iloc[1:]["monthly_cost_zar"].sum()
            duplicate_savings_final += recoverable

    total_monthly_savings = unused_monthly + duplicate_savings_final
    total_annual_savings = total_monthly_savings * 12

    return {
        "unused_tool_monthly_cost": round(unused_monthly, 2),
        "duplicate_tool_recoverable_monthly": round(duplicate_savings_final, 2),
        "wasted_seat_monthly_cost": round(wasted_seat_monthly, 2),
        "total_recoverable_monthly": round(total_monthly_savings, 2),
        "total_recoverable_annual": round(total_annual_savings, 2),
        "note": (
            f"R{unused_monthly:,.0f}/month is spent on tools nobody's logged into in "
            f"{UNUSED_THRESHOLD_DAYS}+ days. A further R{duplicate_savings_final:,.0f}/month could "
            f"realistically be recovered by consolidating duplicate tools onto whichever one each "
            f"team actually uses. Combined: R{total_annual_savings:,.0f}/year in recoverable spend — "
            f"a conservative estimate that doesn't even count underutilized seats separately, since "
            f"those often overlap with the unused-tool and duplicate categories already."
        )
    }
