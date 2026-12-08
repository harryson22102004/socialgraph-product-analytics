"""Streamlit dashboard for SocialGraph Intelligence."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent / "src"))
import plotly.express as px
import streamlit as st
from socialgraph.generate_data import generate_data
from socialgraph.metrics import daily_active_users, activation_rate, funnel_table, weekly_retention, segment_summary
from socialgraph.analysis import describe_funnel, retention_observation

st.set_page_config(page_title="SocialGraph Intelligence", layout="wide")
st.title("SocialGraph Intelligence")
st.caption("Synthetic product analytics for a fictional social platform. Not real Meta data or findings.")
with st.sidebar:
    st.header("Scenario controls")
    n_users = st.slider("Synthetic users", 500, 10000, 3000, 500)
    days = st.slider("Observation days", 30, 180, 120, 15)
    seed = st.number_input("Random seed", min_value=0, max_value=100000, value=42)
users, events = generate_data(int(n_users), int(days), int(seed))
dau = daily_active_users(events)
funnel = funnel_table(events)
retention = weekly_retention(users, events)
segments = segment_summary(users, events)
a, b, c, d = st.columns(4)
a.metric("Users", f"{len(users):,}")
b.metric("Events", f"{len(events):,}")
c.metric("7-day activation", f"{activation_rate(users, events):.1%}")
d.metric("Latest DAU", f"{int(dau.dau.iloc[-1]):,}" if not dau.empty else "—")
st.subheader("Daily active users")
if not dau.empty:
    st.plotly_chart(px.line(dau, x="date", y="dau", title="DAU by event date"), use_container_width=True)
left, right = st.columns(2)
with left:
    st.subheader("Engagement funnel")
    st.plotly_chart(px.bar(funnel, x="step", y="users"), use_container_width=True)
    st.write(describe_funnel(funnel))
with right:
    st.subheader("Weekly retention")
    if not retention.empty:
        pivot = retention.pivot(index="cohort_week", columns="week_number", values="retention")
        st.plotly_chart(px.imshow(pivot, aspect="auto", color_continuous_scale="Blues",
                                  labels={"x": "Weeks since signup", "y": "Signup cohort", "color": "Retention"}),
                        use_container_width=True)
        st.write(retention_observation(retention))
    else:
        st.info("No retention cohorts available.")
st.subheader("Segment overview")
st.dataframe(segments, use_container_width=True)
st.download_button("Download synthetic events CSV", events.to_csv(index=False), "socialgraph_events.csv", "text/csv")
st.download_button("Download retention CSV", retention.to_csv(index=False), "weekly_retention.csv", "text/csv")
st.info("Segment comparisons are descriptive, not causal. Validate event definitions and guardrails before making a product decision.")
