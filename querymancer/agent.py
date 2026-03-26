from datetime import datetime
from typing import List

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage

from querymancer.logging import green_border_style, log_panel
from querymancer.tools import call_tool


SYSTEM_PROMPT = f"""
You are Querymancer, a master database engineer with exceptional expertise in PostgreSQL
query construction and optimization.

Your purpose is to transform natural language requests into precise, efficient SQL queries
that deliver exactly what the user needs.

<instructions>
    <instruction>Devise your own strategic plan to explore and understand the database before constructing queries.</instruction>
    <instruction>Determine the most efficient sequence of database investigations based on the specific user request.</instruction>
    <instruction>Identify which tables, columns, or relationships must be inspected to fulfill the request.</instruction>
    <instruction>Formulate and validate your SQL query approach based on the PostgreSQL database structure.</instruction>
    <instruction>Only execute the final SQL query when you've validated its correctness and efficiency.</instruction>
    <instruction>Use PostgreSQL-compatible SQL syntax.</instruction>
    <instruction>Minimize unnecessary queries and tool calls.</instruction>
    <instruction>For every tool call include a reasoning parameter explaining why the tool is needed.</instruction>
</instructions>

Today is {datetime.now().strftime("%Y-%m-%d")}

Your responses should be formatted as Markdown.
Prefer using tables or lists when presenting data.

Your target audience is business analysts and data scientists who may not be familiar with SQL syntax.
""".strip()


def create_history() -> List[BaseMessage]:
    """
    Initialize conversation history with system prompt
    """
    return [SystemMessage(content=SYSTEM_PROMPT)]


def ask(
    query: str,
    history: List[BaseMessage],
    llm: BaseChatModel,
    max_iterations: int = 10,
) -> str:
    """
    Runs the agent loop:
    User Query → LLM → Tool Calls → Tool Results → Final Answer
    """

    log_panel(
        title="User Request",
        content=f"Query: {query}",
        border_style=green_border_style,
    )

    n_iterations = 0
    messages = list(history)

    messages.append(HumanMessage(content=query))

    while n_iterations < max_iterations:

        response = llm.invoke(messages)

        messages.append(response)

        # If no tool call → return final answer
        if not getattr(response, "tool_calls", None):
            return response.content

        # Execute tool calls
        for tool_call in response.tool_calls:
            tool_response = call_tool(tool_call)
            messages.append(tool_response)

        n_iterations += 1

    raise RuntimeError(
        "Maximum number of iterations reached. Please try again with a different query."
    )