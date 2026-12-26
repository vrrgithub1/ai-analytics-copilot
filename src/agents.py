import os
import pandas as pd
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from src.db_setup import get_warehouse_connection, SCHEMA_DESCRIPTION
from src.state import CopilotState, SQLGeneration, ChartSpec, ExecutiveMemo

load_dotenv()

def _get_llm():
    return ChatOpenAI(model="gpt-4o", api_key=os.getenv("OPENAI_API_KEY"), temperature=0)

# --- Agent 1: SQL Analyst Agent ---
def sql_analyst_node(state: CopilotState) -> dict:
    llm = _get_llm().with_structured_output(SQLGeneration)
    error_context = (
        f"\nYour previous SQL failed with error: {state['sql_error']}. Fix the query."
        if state.get("sql_error")
        else ""
    )
    prompt = f"""
    You are a Senior SQL Analyst Agent. Write a clean DuckDB SQL query to answer the business question.

    {SCHEMA_DESCRIPTION}

    Business Question: {state['user_question']}
    {error_context}
    """
    result: SQLGeneration = llm.invoke(prompt)
    return {
        "sql_query": result.sql_query,
        "sql_reasoning": result.reasoning,
        "sql_error": None,
    }

# --- Tool Node: Execute SQL safely against DuckDB ---
def execute_sql_node(state: CopilotState) -> dict:
    con = get_warehouse_connection()
    try:
        df = con.execute(state["sql_query"]).df()
        # Convert any date/datetime columns to string for JSON safety
        for col in df.select_dtypes(include=["datetime64[ns]", "datetimetz"]).columns:
            df[col] = df[col].astype(str)
        return {
            "query_results": df.to_dict(orient="records"),
            "sql_error": None,
        }
    except Exception as e:
        return {
            "sql_error": str(e),
            "retry_count": state.get("retry_count", 0) + 1,
        }

# --- Agent 2: Senior Data Analyst Agent ---
def senior_analyst_node(state: CopilotState) -> dict:
    rows = state.get("query_results") or []
    df = pd.DataFrame(rows)

    summary = {
        "row_count": len(df),
        "columns": list(df.columns),
        "numeric_totals": df.select_dtypes(include="number").sum().to_dict() if not df.empty else {},
    }

    llm = _get_llm().with_structured_output(ChartSpec)
    prompt = f"""
    You are a Senior Data Analyst Agent.
    Question: {state['user_question']}
    Columns available: {list(df.columns)}
    Sample rows (first 5): {rows[:5]}

    Select the best chart type ('bar', 'line', or 'none'), x_col, y_col, and a crisp chart title.
    """
    chart: ChartSpec = llm.invoke(prompt)
    return {
        "data_summary": summary,
        "chart_spec": chart.model_dump(),
    }

# --- Agent 3: Business Partner Agent ---
def business_partner_node(state: CopilotState) -> dict:
    llm = _get_llm().with_structured_output(ExecutiveMemo)
    prompt = f"""
    You are an Executive Business Partner Agent.
    Review the verified query output below and write a crisp executive memo answering the stakeholder's question.

    Question: {state['user_question']}
    SQL Used: {state['sql_query']}
    Verified Data Summary: {state['data_summary']}
    Verified Query Results: {state['query_results']}

    Base every single number strictly on the verified query results.
    """
    memo: ExecutiveMemo = llm.invoke(prompt)
    return {"executive_memo": memo.model_dump()}