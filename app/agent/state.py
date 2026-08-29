from typing import Any, TypedDict


class AgentState(TypedDict, total=False):
    # User input
    question: str

    # Database schema
    schema: str

    # SQL
    generated_sql: str
    validated_sql: str

    # Query result
    columns: list[str]
    rows: list[dict[str, Any]]

    # Final response
    answer: str

    # Workflow information
    status: str
    error: str
    retry_count: int

    # Performance
    execution_time_ms: float | None