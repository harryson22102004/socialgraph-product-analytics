"""Core product metrics with explicit event and denominator definitions."""
from __future__ import annotations
import pandas as pd

ACTIVE_EVENT = "session_start"
MEANINGFUL_EVENTS = {"like", "comment", "share"}


def _validate_events(events: pd.DataFrame) -> pd.DataFrame:
    required = {"user_id", "event_time", "event_name"}
    missing = required - set(events.columns)
    if missing:
        raise ValueError(f"events missing required columns: {sorted(missing)}")
    frame = events.copy()
    frame["event_time"] = pd.to_datetime(frame.event_time, errors="raise")
    return frame


def daily_active_users(events: pd.DataFrame) -> pd.DataFrame:
    frame = _validate_events(events)
    active = frame.loc[frame.event_name.eq(ACTIVE_EVENT)].copy()
    active["date"] = active.event_time.dt.date
    return active.groupby("date").user_id.nunique().rename("dau").reset_index()


def rolling_active_users(events: pd.DataFrame, window_days: int = 7) -> pd.DataFrame:
    if window_days < 1:
        raise ValueError("window_days must be >= 1")
    frame = _validate_events(events)
    active = frame.loc[frame.event_name.eq(ACTIVE_EVENT), ["user_id", "event_time"]].copy()
    if active.empty:
        return pd.DataFrame(columns=["date", f"{window_days}d_active_users"])
    active["date"] = active.event_time.dt.normalize()
    days = pd.date_range(active.date.min(), active.date.max(), freq="D")
    rows = []
    for day in days:
        lower = day - pd.Timedelta(days=window_days - 1)
        count = active.loc[active.date.between(lower, day), "user_id"].nunique()
        rows.append({"date": day.date(), f"{window_days}d_active_users": count})
    return pd.DataFrame(rows)


def activation_rate(users: pd.DataFrame, events: pd.DataFrame, window_days: int = 7) -> float:
    if window_days < 0:
        raise ValueError("window_days must be non-negative")
    if not {"user_id", "signup_date"}.issubset(users.columns):
        raise ValueError("users must contain user_id and signup_date")
    frame = _validate_events(events)
    signup = users[["user_id", "signup_date"]].copy()
    signup["signup_date"] = pd.to_datetime(signup.signup_date)
    meaningful = frame[frame.event_name.isin(MEANINGFUL_EVENTS)].merge(signup, on="user_id", how="inner")
    age = (meaningful.event_time.dt.normalize() - meaningful.signup_date.dt.normalize()).dt.days
    activated = meaningful.loc[age.between(0, window_days), "user_id"].nunique()
    denominator = users.user_id.nunique()
    return float(activated / denominator) if denominator else 0.0


def funnel_table(events: pd.DataFrame, steps: list[str] | None = None) -> pd.DataFrame:
    frame = _validate_events(events)
    steps = steps or ["session_start", "content_view", "like", "comment", "share"]
    if not steps:
        raise ValueError("steps cannot be empty")
    reached = [frame.loc[frame.event_name.eq(step), "user_id"].nunique() for step in steps]
    base = reached[0]
    return pd.DataFrame({"step": steps, "users": reached,
                         "conversion_from_start": [count / base if base else 0.0 for count in reached]})


def weekly_retention(users: pd.DataFrame, events: pd.DataFrame) -> pd.DataFrame:
    """Signup-week cohort retention; week 0 is the signup week."""
    if not {"user_id", "signup_date"}.issubset(users.columns):
        raise ValueError("users must contain user_id and signup_date")
    frame = _validate_events(events)
    active = frame.loc[frame.event_name.eq(ACTIVE_EVENT), ["user_id", "event_time"]].drop_duplicates()
    cohort = users[["user_id", "signup_date"]].copy()
    cohort["signup_date"] = pd.to_datetime(cohort.signup_date)
    cohort["cohort_week"] = cohort.signup_date.dt.to_period("W").dt.start_time
    active = active.merge(cohort[["user_id", "cohort_week"]], on="user_id", how="inner")
    active["activity_week"] = active.event_time.dt.to_period("W").dt.start_time
    active["week_number"] = ((active.activity_week - active.cohort_week).dt.days // 7).astype(int)
    active = active[active.week_number >= 0]
    sizes = cohort.groupby("cohort_week").user_id.nunique()
    retained = active.groupby(["cohort_week", "week_number"]).user_id.nunique()
    rows = []
    for cohort_week, size in sizes.items():
        available = active.loc[active.cohort_week.eq(cohort_week), "week_number"]
        max_week = int(available.max()) if not available.empty else 0
        for week in range(max_week + 1):
            count = int(retained.get((cohort_week, week), 0))
            rows.append({"cohort_week": cohort_week, "week_number": week, "users": count,
                         "cohort_size": int(size), "retention": count / size if size else 0.0})
    return pd.DataFrame(rows)


def segment_summary(users: pd.DataFrame, events: pd.DataFrame) -> pd.DataFrame:
    frame = _validate_events(events)
    active_ids = set(frame.loc[frame.event_name.eq(ACTIVE_EVENT), "user_id"])
    meaningful_ids = set(frame.loc[frame.event_name.isin(MEANINGFUL_EVENTS), "user_id"])
    base = users.copy()
    base["ever_active"] = base.user_id.isin(active_ids)
    base["ever_meaningful"] = base.user_id.isin(meaningful_ids)
    return (base.groupby(["platform", "is_creator"], dropna=False)
            .agg(users=("user_id", "nunique"), ever_active_rate=("ever_active", "mean"),
                 meaningful_user_rate=("ever_meaningful", "mean")).reset_index())
