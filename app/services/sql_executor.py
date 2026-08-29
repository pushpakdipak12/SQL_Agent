import time

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.config import settings
from app.database.connection import engine


def execute_sql(sql: str):
    """
    Execute validated SQL safely.

    Returns:
        success
        columns
        rows
        error
        execution_time_ms
    """

    start_time = time.perf_counter()

    try:
        with engine.connect() as connection:

            # Set query timeout for MySQL SELECT queries
            timeout_ms = settings.query_timeout_seconds * 1000

            connection.execute(
                text(f"SET SESSION MAX_EXECUTION_TIME = {timeout_ms}")
            )

            # Execute the SQL query
            result = connection.execute(text(sql))

            # Get column names
            columns = list(result.keys())

            # Convert rows into dictionaries
            rows = [
                dict(row)
                for row in result.mappings().fetchall()
            ]

            # Extra safety: never return more than configured rows
            rows = rows[:settings.max_query_rows]

        execution_time_ms = round(
            (time.perf_counter() - start_time) * 1000,
            2
        )

        return (
            True,
            columns,
            rows,
            "",
            execution_time_ms
        )

    except SQLAlchemyError as error:

        execution_time_ms = round(
            (time.perf_counter() - start_time) * 1000,
            2
        )

        return (
            False,
            [],
            [],
            str(error),
            execution_time_ms
        )