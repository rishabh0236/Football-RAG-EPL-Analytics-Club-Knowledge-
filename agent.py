import json
import re

from langchain.agents import create_agent
from langchain_ollama import ChatOllama

from tools.agent_tools import tools

SYSTEM_PROMPT = """
You are a football analytics assistant.

Database schema:

Table: matches

Columns:
match_date
season
home_team
away_team
home_goals
away_goals
home_shots
away_shots
home_shots_target
away_shots_target
home_fouls
away_fouls
home_corners
away_corners
home_yellow
away_yellow
home_red
away_red

Rules:
- For total team goals, combine home and away goals using UNION ALL.
- If you need a tool, return ONLY a JSON array of tool calls with no extra text.
- Format: [{"name":"tool_name","arguments":{"key":"value"}}]

Tools available:
1. sql_database_query
2. football_knowledge_search
"""

llm = ChatOllama(model="mistral", temperature=0)

agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=SYSTEM_PROMPT,
)

tool_map = {tool.name: tool for tool in tools}


def _normalize_tool_calls(payload):
    if isinstance(payload, dict):
        payload = [payload]
    if not isinstance(payload, list):
        return []

    tool_calls = []
    for item in payload:
        if not isinstance(item, dict):
            continue
        name = item.get("name")
        arguments = item.get("arguments", {})
        if not name:
            continue
        tool_calls.append({"name": name, "arguments": arguments})
    return tool_calls


def _parse_json_tool_calls(text: str):
    candidates = [text]
    code_blocks = re.findall(r"```(?:json|javascript|js)?\s*([\s\S]*?)```", text, flags=re.IGNORECASE)
    candidates.extend(code_blocks)

    parsed = []
    seen = set()

    for candidate in candidates:
        cleaned = candidate.strip()
        if not cleaned:
            continue

        for raw in (cleaned,):
            try:
                payload = json.loads(raw)
            except json.JSONDecodeError:
                continue

            for call in _normalize_tool_calls(payload):
                key = json.dumps(call, sort_keys=True)
                if key not in seen:
                    seen.add(key)
                    parsed.append(call)

    return parsed


def _extract_sql_query(text: str):
    sql_block = re.search(r"```sql\s*([\s\S]*?)```", text, flags=re.IGNORECASE)
    if sql_block:
        return sql_block.group(1).strip()

    select_stmt = re.search(r"(SELECT[\s\S]*?;)", text, flags=re.IGNORECASE)
    if select_stmt:
        return select_stmt.group(1).strip()

    # Fallback when model omits semicolon.
    select_no_semicolon = re.search(r"(SELECT[\s\S]*)", text, flags=re.IGNORECASE)
    if select_no_semicolon:
        return select_no_semicolon.group(1).strip()

    return None


def _fallback_tool_calls(output: str, user_query: str):
    lowered = output.lower()

    if "sql_database_query" in lowered:
        sql_query = _extract_sql_query(output)
        if sql_query:
            return [{"name": "sql_database_query", "arguments": {"query": sql_query}}]

    if "football_knowledge_search" in lowered:
        return [{"name": "football_knowledge_search", "arguments": {"query": user_query}}]

    # Fallback: if SQL exists but tool name was not explicitly written.
    sql_query = _extract_sql_query(output)
    if sql_query:
        return [{"name": "sql_database_query", "arguments": {"query": sql_query}}]

    return []


def _native_tool_calls(message):
    raw_calls = getattr(message, "tool_calls", None) or []
    parsed = []
    for raw in raw_calls:
        if not isinstance(raw, dict):
            continue
        name = raw.get("name")
        args = raw.get("args", raw.get("arguments", {}))
        if not name:
            fn = raw.get("function", {})
            if isinstance(fn, dict):
                name = fn.get("name")
                args = fn.get("arguments", args)
        if name:
            parsed.append({"name": name, "arguments": args})
    return parsed


def _synthesize_final_answer(user_query: str, tool_results):
    prompt = (
        "You are a football analytics assistant. "
        "Use the tool results below to answer the user directly.\n\n"
        f"User question:\n{user_query}\n\n"
        f"Tool results:\n{json.dumps(tool_results, ensure_ascii=False, indent=2)}\n\n"
        "Return only the final answer for the user. Do not return JSON."
    )
    response = llm.invoke(prompt)
    return getattr(response, "content", str(response))


def _message_to_text(content) -> str:
    if isinstance(content, str):
        return content

    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, dict):
                text = item.get("text")
                if text:
                    parts.append(str(text))
            elif isinstance(item, str):
                parts.append(item)
        if parts:
            return "\n".join(parts)

    return str(content or "")


def main():
    while True:
        q = input("\nAsk football question: ").strip()

        if q.lower() == "exit":
            break

        if not q:
            continue

        result = agent.invoke({"messages": [{"role": "user", "content": q}]})
        assistant_message = result["messages"][-1]
        output = _message_to_text(getattr(assistant_message, "content", ""))

        print("\nAgent reasoning:\n", output)

        tool_calls = _native_tool_calls(assistant_message)
        if not tool_calls:
            tool_calls = _parse_json_tool_calls(output)
        if not tool_calls:
            tool_calls = _fallback_tool_calls(output, q)

        if not tool_calls:
            print("\nFinal answer:\n", output)
            continue

        tool_results = []
        for call in tool_calls:
            tool_name = call["name"]
            args = call.get("arguments", {})

            if isinstance(args, str):
                try:
                    args = json.loads(args)
                except json.JSONDecodeError:
                    args = {"query": args}
            elif not isinstance(args, dict):
                args = {"query": str(args)}

            tool = tool_map.get(tool_name)
            if not tool:
                error = f"Unknown tool: {tool_name}"
                print(f"\nTool error:\n {error}")
                tool_results.append({"name": tool_name, "arguments": args, "error": error})
                continue

            try:
                print("\nExecuting tool:", tool_name)
                tool_output = tool.invoke(args)
                print("\nTool Result:\n", tool_output)
                tool_results.append({"name": tool_name, "arguments": args, "result": str(tool_output)})
            except Exception as exc:
                error = f"{type(exc).__name__}: {exc}"
                print(f"\nTool error:\n {error}")
                tool_results.append({"name": tool_name, "arguments": args, "error": error})

        final_answer = _synthesize_final_answer(q, tool_results)
        print("\nFinal answer:\n", final_answer)


if __name__ == "__main__":
    main()
