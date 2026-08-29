from langchain_groq import ChatGroq

from app.config import settings

from app.agent.prompts import (
    SQL_GENERATION_PROMPT,
    SQL_REPAIR_PROMPT,
    ANSWER_PROMPT,
)

from app.database.schema_service import get_database_schema

from app.safety.input_guard import check_input
from app.safety.sql_validator import validate_sql

from app.services.sql_executor import execute_sql


# Create Groq LLM
llm = ChatGroq(
    model=settings.groq_model,
    api_key=settings.groq_api_key,
    temperature=0,
    max_retries=2,
)


def clean_sql(sql_text: str):
    """
    Remove markdown or extra text from LLM generated SQL.
    """

    sql = sql_text.strip()

    # Remove markdown code blocks
    sql = sql.replace("```sql", "")
    sql = sql.replace("```SQL", "")
    sql = sql.replace("```", "")

    sql = sql.strip()

    # Remove common prefixes
    if sql.lower().startswith("sql query:"):
        sql = sql[10:].strip()

    elif sql.lower().startswith("sql:"):
        sql = sql[4:].strip()

    return sql


def input_guard_node(state):
    """
    Check whether the user's question is safe.
    """

    question = state["question"]

    is_safe, reason = check_input(question)

    if not is_safe:
        return {
            "status": "blocked",
            "error": reason,
            "answer": reason,
        }

    return {
        "status": "input_safe",
        "error": "",
        "retry_count": state.get("retry_count", 0),
    }


def schema_node(state):
    """
    Read the current MySQL schema.
    """

    schema = get_database_schema()

    if not schema:
        return {
            "status": "schema_error",
            "error": "Could not read the database schema.",
        }

    return {
        "schema": schema,
        "status": "schema_loaded",
        "error": "",
    }


def sql_generator_node(state):
    """
    Generate SQL from the user's question.
    """

    prompt = SQL_GENERATION_PROMPT.format(
        schema=state["schema"],
        question=state["question"],
    )

    try:
        response = llm.invoke(prompt)

        sql = clean_sql(response.content)

        return {
            "generated_sql": sql,
            "status": "sql_generated",
            "error": "",
        }

    except Exception as error:
        return {
            "status": "generation_error",
            "error": f"SQL generation failed: {error}",
        }


def sql_validator_node(state):
    """
    Validate generated SQL before execution.
    """

    sql = state.get("generated_sql", "")

    is_valid, error, safe_sql = validate_sql(sql)

    if not is_valid:
        return {
            "validated_sql": "",
            "status": "sql_invalid",
            "error": error,
        }

    return {
        "validated_sql": safe_sql,
        "status": "sql_valid",
        "error": "",
    }


def sql_executor_node(state):
    """
    Execute validated SQL in MySQL.
    """

    sql = state["validated_sql"]

    success, columns, rows, error, execution_time = execute_sql(sql)

    if not success:
        return {
            "status": "execution_error",
            "error": error,
            "columns": [],
            "rows": [],
            "execution_time_ms": execution_time,
        }

    return {
        "status": "execution_success",
        "error": "",
        "columns": columns,
        "rows": rows,
        "execution_time_ms": execution_time,
    }


def sql_repair_node(state):
    """
    Ask the LLM to repair invalid or failed SQL.
    """

    retry_count = state.get("retry_count", 0)

    prompt = SQL_REPAIR_PROMPT.format(
        question=state["question"],
        schema=state["schema"],
        sql=state.get("generated_sql", ""),
        error=state.get("error", ""),
    )

    try:
        response = llm.invoke(prompt)

        repaired_sql = clean_sql(response.content)

        return {
            "generated_sql": repaired_sql,
            "validated_sql": "",
            "retry_count": retry_count + 1,
            "status": "sql_repaired",
            "error": "",
        }

    except Exception as error:
        return {
            "status": "repair_error",
            "error": f"SQL repair failed: {error}",
        }


def answer_generator_node(state):
    """
    Convert database results into a readable answer.
    """

    rows = state.get("rows", [])

    # No records returned
    if not rows:
        return {
            "answer": "The query ran successfully, but no matching records were found.",
            "status": "success",
        }

    prompt = ANSWER_PROMPT.format(
        question=state["question"],
        sql=state["validated_sql"],
        rows=rows,
    )

    try:
        response = llm.invoke(prompt)

        return {
            "answer": response.content.strip(),
            "status": "success",
            "error": "",
        }

    except Exception:
        # Simple fallback if LLM answer generation fails
        return {
            "answer": (
                f"The query executed successfully and returned "
                f"{len(rows)} row(s)."
            ),
            "status": "success",
        }