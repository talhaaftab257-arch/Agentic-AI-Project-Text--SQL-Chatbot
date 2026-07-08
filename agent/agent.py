import os
import re
from typing import TypedDict, Annotated, Optional
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, END

from agent.tools import get_schema_info, run_query
from agent.prompts import SQL_GENERATION_PROMPT, SQL_EXPLAIN_PROMPT, RESPONSE_FORMATTING_PROMPT

load_dotenv()

# Define Agent State
class AgentState(TypedDict):
    question: str
    schema_info: str
    sql_query: Optional[str]
    db_response: Optional[str]
    final_answer: Optional[str]
    attempts: int
    error: Optional[str]

# Initialize LLM
llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.0,
    openai_api_key=os.getenv("OPENAI_API_KEY")
)

def extract_sql(text: str) -> Optional[str]:
    """Helper to extract sql from markdown block"""
    match = re.search(r"```sql\s+(.*?)\s+```", text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return text.strip()

# Nodes
def fetch_schema_node(state: AgentState):
    schema = get_schema_info()
    return {"schema_info": schema, "attempts": 0}

def generate_sql_node(state: AgentState):
    prompt = SQL_GENERATION_PROMPT.format(schema_info=state["schema_info"])
    response = llm.invoke([
        SystemMessage(content=prompt),
        HumanMessage(content=state["question"])
    ])
    sql = extract_sql(response.content)
    return {"sql_query": sql, "attempts": state["attempts"] + 1}

def execute_sql_node(state: AgentState):
    sql = state["sql_query"]
    db_out = run_query(sql)
    if db_out.startswith("Database Error") or db_out.startswith("Error"):
        return {"db_response": db_out, "error": db_out}
    return {"db_response": db_out, "error": None}

def explain_and_fix_node(state: AgentState):
    prompt = SQL_EXPLAIN_PROMPT.format(
        question=state["question"],
        failing_sql=state["sql_query"],
        db_response=state["db_response"]
    )
    response = llm.invoke([
        SystemMessage(content=prompt)
    ])
    sql = extract_sql(response.content)
    return {"sql_query": sql, "attempts": state["attempts"]}

def format_answer_node(state: AgentState):
    prompt = RESPONSE_FORMATTING_PROMPT.format(
        question=state["question"],
        sql=state["sql_query"],
        db_output=state["db_response"]
    )
    response = llm.invoke([
        SystemMessage(content=prompt)
    ])
    return {"final_answer": response.content}

# Router logic
def check_execution_success(state: AgentState):
    if state["error"] is not None:
        if state["attempts"] < 3:
            return "explain_and_fix"
        else:
            return "format_answer" # Give up and output explanation/error formatted nicely
    return "format_answer"

# Define LangGraph workflow
workflow = StateGraph(AgentState)

workflow.add_node("fetch_schema", fetch_schema_node)
workflow.add_node("generate_sql", generate_sql_node)
workflow.add_node("execute_sql", execute_sql_node)
workflow.add_node("explain_and_fix", explain_and_fix_node)
workflow.add_node("format_answer", format_answer_node)

workflow.set_entry_point("fetch_schema")
workflow.add_edge("fetch_schema", "generate_sql")
workflow.add_edge("generate_sql", "execute_sql")

workflow.add_conditional_edges(
    "execute_sql",
    check_execution_success,
    {
        "explain_and_fix": "explain_and_fix",
        "format_answer": "format_answer"
    }
)
workflow.add_edge("explain_and_fix", "execute_sql")
workflow.add_edge("format_answer", END)

# Compile Agent
sql_agent = workflow.compile()
