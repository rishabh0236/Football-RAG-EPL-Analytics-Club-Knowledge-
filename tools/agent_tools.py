from langchain_core.tools import tool
from tools.sql_tool import run_sql_query
from tools.vector_tool import vector_search

@tool
def sql_database_query(query: str) -> str:
    """
    Use this tool when the user asks about statistics,
    goals, rankings, points, or numerical EPL data.
    """
    return run_sql_query(query)


@tool
def football_knowledge_search(query: str) -> str:
    """
    Use this tool when the user asks about football history,
    team explanations, seasons, managers, or background info.
    """
    return vector_search(query)


tools = [
    sql_database_query,
    football_knowledge_search
]