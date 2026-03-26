import psycopg2

from contextlib import contextmanager
from typing import Any, List

from langchain.tools import tool
from langchain_core.messages import ToolMessage
from langchain_core.messages.tool import ToolCall
from langchain_core.tools import BaseTool

from querymancer.config import Config
from querymancer.logging import log, log_panel


# ---------------------------------------------------
# TOOL REGISTRY
# ---------------------------------------------------

def get_available_tools() -> List[BaseTool]:
    return [list_tables, sample_table, describe_table, execute_sql]


def call_tool(tool_call: ToolCall) -> Any:
    tools_by_name = {tool.name: tool for tool in get_available_tools()}
    tool = tools_by_name[tool_call["name"]]

    response = tool.invoke(tool_call["args"])

    return ToolMessage(content=response, tool_call_id=tool_call["id"])


# ---------------------------------------------------
# DATABASE CONNECTION
# ---------------------------------------------------

@contextmanager
def with_sql_cursor(readonly=True):

    conn = psycopg2.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        database=Config.DB_NAME,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
    )

    cur = conn.cursor()

    try:
        yield cur
        if not readonly:
            conn.commit()

    except Exception:
        if not readonly:
            conn.rollback()
        raise

    finally:
        cur.close()
        conn.close()

# ---------------------------------------------------
# LIST TABLES
# ---------------------------------------------------

@tool(parse_docstring=True)
def list_tables(reasoning: str) -> str:
    """
    Lists all user-created tables in the PostgreSQL database.

    Args:
        reasoning: Detailed explanation of why you need to see all tables.

    Returns:
        String representation of a list containing table names.
    """

    log_panel(
        title="List Tables Tool",
        content=f"Reasoning: {reasoning}",
    )

    try:
        with with_sql_cursor() as cursor:
            cursor.execute("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
            """)

            tables = [row[0] for row in cursor.fetchall()]

        return str(tables)

    except Exception as e:
        log(f"[red]Error listing tables: {str(e)}[/red]")
        return f"Error listing tables: {str(e)}"


# ---------------------------------------------------
# SAMPLE TABLE
# ---------------------------------------------------

@tool(parse_docstring=True)
def sample_table(reasoning: str, table_name: str, row_sample_size: int) -> str:
    """
    Retrieves a small sample of rows to understand the data structure and content.

    Args:
        reasoning: Explanation of why sample data is needed.
        table_name: Exact table name.
        row_sample_size: Number of rows to retrieve.

    Returns:
        Rows as tuples (one row per line).
    """

    log_panel(
        title="Sample Table Tool",
        content=f"Table: {table_name}\nRows: {row_sample_size}\nReasoning: {reasoning}",
    )

    try:
        with with_sql_cursor() as cursor:
            cursor.execute(f"SELECT * FROM {table_name} LIMIT {row_sample_size}")
            rows = cursor.fetchall()

        return "\n".join(str(row) for row in rows)

    except Exception as e:
        log(f"[red]Error sampling table: {str(e)}[/red]")
        return f"Error sampling table: {str(e)}"


# ---------------------------------------------------
# DESCRIBE TABLE
# ---------------------------------------------------

@tool(parse_docstring=True)
def describe_table(reasoning: str, table_name: str) -> str:
    """
    Returns schema information about a table.

    Args:
        reasoning: Explanation of why table structure is needed.
        table_name: Table name.

    Returns:
        Column names and data types.
    """

    log_panel(
        title="Describe Table Tool",
        content=f"Table: {table_name}\nReasoning: {reasoning}",
    )

    try:
        with with_sql_cursor() as cursor:
            cursor.execute("""
                SELECT column_name, data_type
                FROM information_schema.columns
                WHERE table_name = %s
            """, (table_name,))

            rows = cursor.fetchall()

        return "\n".join(str(row) for row in rows)

    except Exception as e:
        log(f"[red]Error describing table: {str(e)}[/red]")
        return f"Error describing table: {str(e)}"


# ---------------------------------------------------
# EXECUTE SQL
# ---------------------------------------------------

@tool(parse_docstring=True)
def execute_sql(reasoning: str, sql_query: str) -> str:
    """
    Executes a SQL query and returns the result.

    Args:
        reasoning: Explanation of why the query is being executed.
        sql_query: Complete SQL query.

    Returns:
        Query result rows.
    """

    log_panel(
        title="Execute SQL Tool",
        content=f"Query: {sql_query}\nReasoning: {reasoning}",
    )

    try:
        with with_sql_cursor(readonly=False) as cursor:
            cursor.execute(sql_query)

            try:
                rows = cursor.fetchall()
                return "\n".join(str(row) for row in rows)
            except:
                return "Query executed successfully."

    except Exception as e:
        log(f"[red]Error running query: {str(e)}[/red]")
        return f"Error running query: {str(e)}"