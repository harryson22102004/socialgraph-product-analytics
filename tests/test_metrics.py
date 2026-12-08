import pandas as pd
import pytest
from socialgraph.metrics import daily_active_users, activation_rate, funnel_table, weekly_retention


def fixture_data():
    users = pd.DataFrame({"user_id": ["u1", "u2", "u3"],
                          "signup_date": pd.to_datetime(["2026-01-01", "2026-01-01", "2026-01-08"])})
    events = pd.DataFrame([
        ["u1", "2026-01-01", "session_start"], ["u1", "2026-01-02", "like"],
        ["u2", "2026-01-01", "session_start"], ["u2", "2026-01-05", "content_view"],
        ["u3", "2026-01-08", "session_start"],
    ], columns=["user_id", "event_time", "event_name"])
    return users, events


def test_dau_counts_distinct_users_per_day():
    _, events = fixture_data()
    assert daily_active_users(events).loc[0, "dau"] == 2


def test_activation_requires_meaningful_action_in_window():
    users, events = fixture_data()
    assert activation_rate(users, events, 7) == pytest.approx(1 / 3)


def test_funnel_counts_distinct_users():
    _, events = fixture_data()
    result = funnel_table(events, ["session_start", "content_view"])
    assert result.loc[0, "users"] == 3
    assert result.loc[1, "users"] == 0


def test_weekly_retention_has_valid_rates():
    users, events = fixture_data()
    result = weekly_retention(users, events)
    assert not result.empty
    assert result.retention.between(0, 1).all()


def test_missing_event_columns_fail():
    with pytest.raises(ValueError):
        daily_active_users(pd.DataFrame({"user_id": ["u1"]}))
