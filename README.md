# SocialGraph Intelligence
## Product analytics for a fictional social product

SocialGraph is an end-to-end product analytics case study for a fictional social platform. It generates reproducible synthetic event data, computes activation and engagement metrics, builds weekly retention cohorts, analyses a conversion funnel, and exposes results in a Streamlit dashboard.

> **Data integrity:** Every row is synthetically generated. This project is not affiliated with Meta and contains no Meta or Instagram user data. Dashboard results are illustrative, not claims about a real product.

## Product questions
1. Are newly acquired users reaching their first meaningful action?
2. How does retention vary by signup cohort?
3. Where does the core engagement funnel lose users?
4. Do creators and non-creators behave differently?
5. Are engagement changes broad-based or concentrated in a small segment?

## Architecture
- Synthetic event generator with configurable population, dates and random seed.
- Metrics layer: DAU/WAU/MAU, activation, funnel conversion, cohort retention.
- Analysis layer: segment summaries and transparent product observations.
- Streamlit app with interactive scenario controls and downloadable tables.
- SQL layer: normalized event schema and analytical queries.

## Quick start
Python 3.10+ is recommended.

    git clone https://github.com/harryson22102004/socialgraph-product-analytics
    cd socialgraph-product-analytics
    python -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    pip install -e .
    streamlit run app.py

Generate a dataset locally:

    python -m socialgraph.generate_data --users 3000 --days 120 --seed 42 --output data

Run tests:

    pytest

## Metric definitions
- DAU: distinct users with at least one session_start event on a calendar day.
- WAU / MAU: distinct users with a session_start in the trailing 7 / 30 calendar days.
- Activation: signed-up users who perform like, comment or share within 7 days of signup.
- Funnel conversion: distinct users reaching a step divided by distinct users reaching the first step.
- Weekly retention: cohort members with a session_start in a relative week divided by cohort size.

See docs/metric_dictionary.md and sql/metrics.sql.

## Analytical cautions
The generator creates artificial patterns. Do not interpret output as empirical evidence. DAU/WAU/MAU depend on event definitions and timezone boundaries. Retention denominators must be explicit. Segment comparisons are descriptive, not causal. A launch decision should include guardrails such as negative feedback, crashes, latency and user experience quality—not only engagement.

## Suggested extensions
Add dbt models and quality tests, event-time watermarking, bootstrap confidence intervals, controlled experiments, and a licensed public dataset.

## Repository structure
    app.py
    src/socialgraph/generate_data.py
    src/socialgraph/metrics.py
    src/socialgraph/analysis.py
    sql/schema.sql
    sql/metrics.sql
    tests/test_metrics.py
    docs/metric_dictionary.md

The generator accepts a fixed random seed. No network access or external credentials are required.