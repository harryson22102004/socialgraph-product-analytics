# Metric dictionary

| Metric | Definition | Unit | Caveat |
|---|---|---|---|
| DAU | Distinct users with session_start on a calendar day | users/day | Choose a consistent timezone |
| WAU | Distinct users with session_start in trailing 7 calendar days | users/7 days | Rolling window includes today |
| MAU | Distinct users with session_start in trailing 30 calendar days | users/30 days | Not necessarily a calendar month |
| Activation | Users with like/comment/share within 7 days of signup divided by signups | proportion | Meaningful-action definition is a product decision |
| Funnel conversion | Distinct users at step divided by distinct users at first step | proportion | Steps need not be mutually exclusive |
| Weekly retention | Active cohort members in relative week divided by signup cohort size | proportion | Week 0 includes signup week |

## Guardrails to add before a launch recommendation
- Negative feedback per active user.
- Crash-free sessions and app latency.
- Notification opt-out and mute rates.
- Content quality and integrity signals.
- New-user retention, not only aggregate engagement.
- Creator ecosystem health and distribution concentration.

## Interpretation policy
Metrics are descriptive unless supported by a valid experimental or causal design. Do not infer that a feature caused an observed change from a before/after comparison alone.
