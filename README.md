# AI Analytics Copilot

A multi-agent, self-service analytics application that converts stakeholder questions into verified DuckDB SQL, visualizations, and executive-ready business memos.

The project uses LangGraph to coordinate specialized agents: a SQL Analyst generates and repairs queries, an executor runs the SQL against an in-memory DuckDB warehouse, a Senior Data Analyst summarizes results and selects a chart, and a Business Partner produces a Pydantic-validated executive memo.

## Stakeholder Pain Points

- Reduces the time stakeholders spend waiting for ad hoc SQL analysis and report drafts.
- Separates SQL generation, deterministic query execution, chart selection, and executive communication into reviewable agent steps.
- Preserves traceability by displaying the generated SQL and verified query results alongside the narrative.
- Retries failed SQL generation up to a bounded limit instead of returning an unstructured error.

## Features

- Natural-language business questions
- LangGraph multi-agent workflow
- Structured OpenAI output through Pydantic models
- In-memory DuckDB warehouse with customers, products, and orders
- Automatic SQL generation and retry for failed queries
- Verified result summaries and Plotly chart selection
- Executive memo with headline, findings, caveats, and actions
- Streamlit dashboard with a generated-SQL transparency panel
- CLI execution for repeatable report generation

## Agent Workflow

1. **SQL Analyst** converts the stakeholder question and warehouse schema into DuckDB SQL.
2. **Execute SQL** runs the query against the in-memory warehouse.
3. If SQL fails, the workflow routes back to the SQL Analyst for a retry, up to three retries.
4. **Senior Data Analyst** summarizes query results and selects a bar, line, or no-chart presentation.
5. **Business Partner** creates the executive memo from the verified SQL output.
6. LangGraph returns the complete state for JSON, CLI, and Streamlit outputs.

## Multi-Agent Architecture

![Multi-Agent Architecture](./Multi-Agent-Architecture.png)

All data aggregation is performed by DuckDB. The agents structure and interpret verified results but do not replace the SQL execution step.

## Project Structure

```text
ai-analytics-copilot/
├── app.py
├── environment.yml
├── .env
├── .gitignore
├── src/
│   ├── agents.py
│   ├── db_setup.py
│   ├── main.py
│   ├── state.py
│   ├── workflow.py
│   └── __init__.py
└── outputs/
    └── memos/
        ├── latest_memo.json
        └── Multi-Agent-Self-Service-Analytics-Copilot.pdf
```

## Requirements

- Conda or Miniconda
- Python 3.11
- An OpenAI API key

## Setup

Clone the repository and enter the project directory:

```bash
git clone https://github.com/vrrgithub1/ai-analytics-copilot.git
cd ai-analytics-copilot
```

Create and activate the Conda environment:

```bash
conda env create -f environment.yml
conda activate env-analytics-copilot
```

Create a `.env` file in the project root:

```dotenv
OPENAI_API_KEY=your_openai_api_key_here
```

The `.env` file is ignored by Git.

## Run the CLI Workflow

```bash
python -m src.main
```

The CLI runs the default business question:

> Which regions and product categories are driving our completed revenue, and where should we focus next quarter?

The final state is written to `outputs/memos/latest_memo.json`.

## Launch the Streamlit Dashboard

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit, normally `http://localhost:8501`.

Enter a business question or use the default question, then select **Run Multi-Agent Copilot**.

The dashboard displays:

- Stakeholder question
- Executive headline
- Rows returned
- Total revenue
- SQL retry count
- Plotly visualization
- Verified query results
- Key findings
- Caveats and assumptions
- Recommended actions
- Generated SQL and agent reasoning

## Sample Output

The latest report is [available as JSON](./outputs/memos/latest_memo.json).

[Download the generated dashboard memo](./outputs/memos/Multi-Agent-Self-Service-Analytics-Copilot.pdf)

### Dashboard Preview

![Multi-Agent Analytics Copilot Dashboard](./outputs/memos/dashboard-preview/page-1.png)

**Sample Headline**

Focus on the East and West regions, particularly in the Software and Services categories, to drive revenue next quarter.

**Sample KPI Summary**

| Metric | Value |
|---|---:|
| Rows Returned | 7 |
| Completed Revenue | $167,500 |
| SQL Retries | 0 |

**Verified Query Results**

| Region | Category | Total Revenue |
|---|---|---:|
| East | Software | $48,000 |
| West | Software | $36,000 |
| West | Services | $24,000 |
| West | Add-on | $18,000 |
| East | Services | $16,000 |
| East | Add-on | $13,500 |
| Midwest | Software | $12,000 |

**Sample Recommended Actions**

- Prioritize marketing and sales efforts in the East and West regions, focusing on Software and Services.
- Explore strategies to increase Add-on product sales.
- Investigate potential barriers in the Midwest region.
- Consider cross-selling opportunities between Software and Services.

## Technologies

- Python 3.11
- DuckDB
- Pandas
- NumPy
- LangGraph
- LangChain OpenAI
- LangChain Core
- OpenAI GPT-4o
- Pydantic
- python-dotenv
- Streamlit
- Plotly

## Next Steps / Limitations

- The warehouse is currently synthetic and runs entirely in memory; production use would connect to Snowflake, BigQuery, PostgreSQL, or another governed data source.
- Prompted SQL should be restricted to read-only statements and isolated from operational databases.
- Add role-based access control, audit logging, query cost controls, and warehouse credential management.
- Replace the fixed retry limit with configurable policy and detailed failure telemetry.
- Expand `pytest` unit and integration coverage for SQL generation, retries, data summaries, chart selection, structured memo output, and Streamlit state handling.
