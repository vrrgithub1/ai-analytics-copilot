from typing import TypedDict, Optional, Literal
from pydantic import BaseModel, Field

class SQLGeneration(BaseModel):
    sql_query: str = Field(description="Valid DuckDB SQL query answering the user question.")
    reasoning: str = Field(description="Brief explanation of tables, joins, and metrics used.")

class ChartSpec(BaseModel):
    chart_type: Literal["bar", "line", "none"] = Field(description="Best chart type for the result.")
    x_col: Optional[str] = Field(default=None, description="Column name for x-axis.")
    y_col: Optional[str] = Field(default=None, description="Numeric column name for y-axis.")
    title: str = Field(description="Clear business title for the chart.")

class ExecutiveMemo(BaseModel):
    headline: str = Field(description="One-sentence takeaway directly answering the question.")
    key_findings: list[str] = Field(description="3-4 bullet insights grounded strictly in the SQL output.")
    caveats_and_assumptions: list[str] = Field(description="Data scope, assumptions, or blind spots to challenge.")
    recommended_actions: list[str] = Field(description="Concrete next steps for leadership.")

class CopilotState(TypedDict):
    user_question: str
    sql_query: Optional[str]
    sql_reasoning: Optional[str]
    sql_error: Optional[str]
    retry_count: int
    query_results: Optional[list[dict]]
    data_summary: Optional[dict]
    chart_spec: Optional[dict]
    executive_memo: Optional[dict]