"""Reproducible synthetic event-data generator for SocialGraph."""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd


def generate_data(n_users: int = 3000, days: int = 120, seed: int = 42,
                  start_date: str = "2026-01-01") -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (users, events), stable for a fixed random seed."""
    if n_users < 1 or days < 1:
        raise ValueError("n_users and days must be positive")
    rng = np.random.default_rng(seed)
    dates = pd.date_range(start_date, periods=days, freq="D")
    created_offsets = rng.integers(0, min(days, 30), size=n_users)
    users = pd.DataFrame({
        "user_id": [f"u{i:06d}" for i in range(n_users)],
        "signup_date": dates[created_offsets],
        "platform": rng.choice(["ios", "android", "web"], n_users, p=[0.42, 0.48, 0.10]),
        "is_creator": rng.binomial(1, 0.12, n_users),
        "region": rng.choice(["north_america", "europe", "asia_pacific", "other"], n_users,
                             p=[0.35, 0.25, 0.30, 0.10]),
    })
    events: list[dict] = []
    for day in dates:
        eligible = users[users.signup_date <= day]
        creator_boost = eligible.is_creator.to_numpy() * 0.11
        active_probability = np.clip(0.23 + creator_boost, 0.05, 0.85)
        active_mask = rng.random(len(eligible)) < active_probability
        for row in eligible.loc[active_mask].itertuples(index=False):
            uid = row.user_id
            timestamp = day + pd.Timedelta(minutes=int(rng.integers(0, 1440)))
            events.append({"event_id": f"e{len(events):09d}", "user_id": uid,
                           "event_time": timestamp, "event_name": "session_start"})
            for _ in range(int(rng.integers(1, 6))):
                events.append({"event_id": f"e{len(events):09d}", "user_id": uid,
                               "event_time": timestamp + pd.Timedelta(minutes=int(rng.integers(1, 90))),
                               "event_name": "content_view"})
            for name, probability in [("like", 0.34), ("comment", 0.12), ("share", 0.07)]:
                if rng.random() < probability:
                    events.append({"event_id": f"e{len(events):09d}", "user_id": uid,
                                   "event_time": timestamp + pd.Timedelta(minutes=int(rng.integers(2, 120))),
                                   "event_name": name})
            if rng.random() < 0.18:
                events.append({"event_id": f"e{len(events):09d}", "user_id": uid,
                               "event_time": timestamp + pd.Timedelta(minutes=int(rng.integers(2, 120))),
                               "event_name": "notification_open"})
            if rng.random() < 0.018:
                events.append({"event_id": f"e{len(events):09d}", "user_id": uid,
                               "event_time": timestamp + pd.Timedelta(minutes=int(rng.integers(2, 120))),
                               "event_name": "negative_feedback"})
    event_frame = pd.DataFrame(events)
    if not event_frame.empty:
        event_frame["event_time"] = pd.to_datetime(event_frame.event_time)
        event_frame = event_frame.sort_values("event_time").reset_index(drop=True)
    return users, event_frame


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--users", type=int, default=3000)
    parser.add_argument("--days", type=int, default=120)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, default=Path("data"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    users, events = generate_data(args.users, args.days, args.seed)
    users.to_csv(args.output / "users.csv", index=False)
    events.to_csv(args.output / "events.csv", index=False)
    print(f"Wrote {len(users):,} users and {len(events):,} events to {args.output}")


if __name__ == "__main__":
    main()
