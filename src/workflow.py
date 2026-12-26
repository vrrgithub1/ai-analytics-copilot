from langgraph.graph import StateGraph, START, END
from src.state import CopilotState
from src.agents import (
    sql_analyst_node,
    execute_sql_node,
    senior_analyst_node,
    business_partner_node,
)

def route_after_sql(state: CopilotState) -> str:
    if state.get("sql_error") and state.get("retry_count", 0) < 3:
        return "sql_analyst"
    elif state.get("sql_error"):
        return END
    return "senior_analyst"

def build_copilot_graph():
    graph = StateGraph(CopilotState)

    graph.add_node("sql_analyst", sql_analyst_node)
    graph.add_node("execute_sql", execute_sql_node)
    graph.add_node("senior_analyst", senior_analyst_node)
    graph.add_node("business_partner", business_partner_node)

    graph.add_edge(START, "sql_analyst")
    graph.add_edge("sql_analyst", "execute_sql")
    graph.add_conditional_edges(
        "execute_sql",
        route_after_sql,
        {
            "sql_analyst": "sql_analyst",
            "senior_analyst": "senior_analyst",
            END: END,
        },
    )
    graph.add_edge("senior_analyst", "business_partner")
    graph.add_edge("business_partner", END)

    return graph.compile()