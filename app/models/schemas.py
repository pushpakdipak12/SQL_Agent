from typing import Any

from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    """
    Request received from the user.
    """

    question: str = Field(
        min_length=2,
        max_length=500
    )


class QueryResponse(BaseModel):
    """
    Final response returned by the SQL Agent.
    """

    question: str

    generated_sql: str | None = None

    columns: list[str] = Field(default_factory=list)

    rows: list[dict[str, Any]] = Field(default_factory=list)

    answer: str

    status: str

    execution_time_ms: float | None = None

    trace_id: str | None = None


class HealthResponse(BaseModel):
    """
    Response returned by the health endpoint.
    """

    status: str

    database_connected: bool