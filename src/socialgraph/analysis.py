"""Explainable narrative helpers for a product review."""
import pandas as pd


def describe_funnel(funnel: pd.DataFrame) -> str:
    if funnel.empty:
        return "No funnel data is available."
    if int(funnel.iloc[0].users) == 0:
        return "No users reached the first funnel step."
    if len(funnel) < 2:
        return "The funnel has one step; add downstream events to diagnose drop-off."
    previous = funnel.users.shift(1).iloc[1:].replace(0, float("nan"))
    drop = (1 - funnel.users.iloc[1:].astype(float).reset_index(drop=True) /
            previous.astype(float).reset_index(drop=True)).fillna(0)
    position = int(drop.idxmax())
    step = funnel.iloc[position + 1].step
    return f"Largest observed step-to-step drop is before '{step}' ({drop.iloc[position]:.1%}). Validate instrumentation and investigate this journey stage."


def retention_observation(retention: pd.DataFrame) -> str:
    if retention.empty:
        return "Not enough activity to calculate retention."
    week_one = retention.loc[retention.week_number.eq(1), "retention"]
    if week_one.empty:
        return "A comparable week-1 retention observation is not yet available."
    return f"Observed week-1 cohort retention is {week_one.mean():.1%} on average across cohorts with data. This is descriptive and should be segmented and validated."
