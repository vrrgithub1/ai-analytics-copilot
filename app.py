import json
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st
from src.workflow import build_copilot_graph

st.set_page_config(page_title="AI Analytics Copilot", layout="wide")
st.title("Multi-Agent Self-Service Analytics Copilot")

MEMO_PATH = Path("outputs/memos/latest_memo.json")

# Sidebar: Ask any question live
with st.sidebar:
    st.header("Ask a Business Question")
    default_q = "Which regions and product categories are driving our completed revenue, and where should we focus next quarter?"
    question = st.text_area("Stakeholder Question", value=default_q, height=110)

    if st.button("Run Multi-Agent Copilot", type="primary"):
        with st.spinner("SQL Analyst -> Senior Analyst -> Business Partner..."):
            graph = build_copilot_graph()
            final_state = {"user_question": question, "retry_count": 0}
            for event in graph.stream(final_state, stream_mode="updates"):
                for _, updates in event.items():
                    final_state.update(updates)

            if final_state.get("sql_error"):
                st.error(f"SQL failed after retries: {final_state['sql_error']}")
                st.stop()

            MEMO_PATH.parent.mkdir(parents=True, exist_ok=True)
            MEMO_PATH.write_text(json.dumps(final_state, indent=2), encoding="utf-8")
        st.success("Analysis complete!")

if not MEMO_PATH.exists():
    st.warning("No analysis found yet. Click 'Run Multi-Agent Copilot' in the sidebar.")
    st.stop()

data = json.loads(MEMO_PATH.read_text(encoding="utf-8"))
memo = data["executive_memo"]
chart_spec = data["chart_spec"]
df = pd.DataFrame(data["query_results"])

# Headline & Question Context
st.info(f"**Question:** {data['user_question']}")
st.subheader(memo["headline"])

# KPI Row
c1, c2, c3 = st.columns(3)
c1.metric("Rows Returned", data["data_summary"]["row_count"])
total_rev = data["data_summary"]["numeric_totals"].get("total_revenue")
if total_rev is not None:
    c2.metric("Total Revenue", f"${total_rev:,.0f}")
c3.metric("SQL Retries", data.get("retry_count", 0))

st.divider()

# Auto-Selected Plotly Chart + Verified Data Table
left, right = st.columns([1.3, 1])
with left:
    st.subheader(chart_spec["title"])
    if not df.empty and chart_spec["chart_type"] != "none":
        x_col = chart_spec["x_col"]
        y_col = chart_spec["y_col"]
        color_col = "category" if "category" in df.columns and x_col != "category" else None

        if chart_spec["chart_type"] == "bar":
            fig = px.bar(df, x=x_col, y=y_col, color=color_col, barmode="group")
        else:
            fig = px.line(df, x=x_col, y=y_col, color=color_col, markers=True)

        fig.update_layout(height=360, margin=dict(l=20, r=20, t=20, b=20))
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No chart selected for this result set.")

with right:
    st.subheader("Verified Query Results")
    st.dataframe(df, use_container_width=True, hide_index=True)

st.divider()

# Executive Memo Sections
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown("### Key Findings")
    for item in memo["key_findings"]:
        st.markdown(f"- {item}")
with col2:
    st.markdown("### Caveats & Assumptions")
    for item in memo["caveats_and_assumptions"]:
        st.markdown(f"- {item}")
with col3:
    st.markdown("### Recommended Actions")
    for idx, item in enumerate(memo["recommended_actions"], start=1):
        st.markdown(f"{idx}. {item}")

# Collapsible Transparency Panel (SQL & Reasoning)
with st.expander("View Generated SQL & Agent Reasoning"):
    st.code(data["sql_query"], language="sql")
    st.markdown(data["sql_reasoning"])