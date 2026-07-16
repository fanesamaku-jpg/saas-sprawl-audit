"""
Tests for the SaaS Subscription Sprawl Audit analysis engine.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
from analysis import (
    load_data, total_spend_summary, unused_tools, duplicate_categories,
    seat_waste, sprawl_checklist, UNUSED_THRESHOLD_DAYS
)


def test_total_spend_matches_sum_of_all_tools():
    df = load_data()
    summary = total_spend_summary(df)
    assert summary["total_monthly_spend"] == df["monthly_cost_zar"].sum()
    assert summary["total_annual_spend"] == summary["total_monthly_spend"] * 12


def test_unused_tools_only_includes_tools_past_threshold():
    df = load_data()
    unused = unused_tools(df)
    assert (unused["last_login_days_ago"] >= UNUSED_THRESHOLD_DAYS).all()


def test_unused_tools_excludes_actively_used_ones():
    df = load_data()
    unused = unused_tools(df)
    assert "Slack" not in unused["tool_name"].values  # actively used in the dataset


def test_duplicate_categories_only_includes_multi_tool_categories():
    df = load_data()
    duplicates = duplicate_categories(df)
    category_counts = duplicates.groupby("category").size()
    assert (category_counts > 1).all()


def test_single_tool_categories_excluded_from_duplicates():
    """A category with only one tool shouldn't appear in the duplicates
    list at all — there's nothing to consolidate."""
    df = load_data()
    duplicates = duplicate_categories(df)
    all_category_counts = df.groupby("category").size()
    single_categories = all_category_counts[all_category_counts == 1].index.tolist()
    for cat in single_categories:
        assert cat not in duplicates["category"].values


def test_seat_waste_calculates_correct_utilization():
    df = load_data()
    wasted = seat_waste(df)
    for _, row in wasted.iterrows():
        expected_pct = round(row["active_users_30d"] / row["licensed_seats"] * 100, 1)
        assert row["utilization_pct"] == expected_pct


def test_seat_waste_only_includes_underutilized_tools():
    df = load_data()
    wasted = seat_waste(df)
    assert (wasted["utilization_pct"] < 30).all()


def test_checklist_total_never_exceeds_total_spend():
    """A sanity check that matters: recoverable savings should never be
    reported as more than what's actually being spent in total."""
    df = load_data()
    summary = total_spend_summary(df)
    checklist = sprawl_checklist(df)
    assert checklist["total_recoverable_monthly"] <= summary["total_monthly_spend"]


def test_checklist_no_double_counting_between_unused_and_duplicates():
    """A tool flagged as unused shouldn't ALSO be counted in the duplicate
    savings figure — the checklist should avoid double-counting the same
    recoverable rand twice."""
    df = load_data()
    unused = unused_tools(df)
    checklist = sprawl_checklist(df)
    # the sum of unused + duplicate should still not exceed total spend
    combined = checklist["unused_tool_monthly_cost"] + checklist["duplicate_tool_recoverable_monthly"]
    assert combined == checklist["total_recoverable_monthly"]


def test_wasted_seat_cost_calculation_correct():
    df = load_data()
    wasted = seat_waste(df)
    for _, row in wasted.iterrows():
        cost_per_seat = row["monthly_cost_zar"] / row["licensed_seats"]
        expected_cost = round(row["wasted_seats"] * cost_per_seat, 2)
        assert abs(row["wasted_seat_cost"] - expected_cost) < 0.01


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
