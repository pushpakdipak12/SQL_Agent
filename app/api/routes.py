from fastapi import APIRouter, HTTPException

from app.agent.graph import sql_agent_graph

from app.database.connection import (
    test_database_connection,
)

from app.database.schema_service import (
    get_database_schema,
    get_database_info,
)

from app.models.schemas import (
    QueryRequest,
    QueryResponse,
    HealthResponse,
)


router = APIRouter()


@router.get(
    "/health",
    response_model=HealthResponse
)
def health_check():
    """
    Check FastAPI and MySQL health.
    """

    database_connected = (
        test_database_connection()
    )

    if database_connected:

        return {
            "status": "healthy",
            "database_connected": True,
        }

    return {
        "status": "unhealthy",
        "database_connected": False,
    }


@router.get("/database-info")
def database_info():
    """
    Return basic information about
    the connected database.
    """

    info = get_database_info()

    if not info:

        raise HTTPException(
            status_code=503,
            detail=(
                "Could not read database information."
            )
        )

    return info


@router.get("/schema")
def get_schema():
    """
    Return detailed MySQL schema.
    """

    schema = get_database_schema()

    if not schema:

        raise HTTPException(
            status_code=503,
            detail=(
                "Could not read the database schema."
            )
        )

    return {
        "schema": schema
    }


@router.post(
    "/query",
    response_model=QueryResponse
)
def run_query(request: QueryRequest):
    """
    Run SQL Agent.
    """

    try:

        initial_state = {
            "question": request.question,
            "retry_count": 0,
            "status": "started",
            "error": "",
        }

        result = sql_agent_graph.invoke(
            initial_state
        )

        final_sql = (
            result.get("validated_sql")
            or result.get("generated_sql")
        )

        answer = result.get(
            "answer"
        )

        if not answer:

            answer = result.get(
                "error",
                (
                    "The SQL Agent could not "
                    "complete the request."
                )
            )

        business_explanation = result.get(
            "business_explanation",
            ""
        )

        return QueryResponse(
            question=request.question,

            generated_sql=final_sql,

            columns=result.get(
                "columns",
                []
            ),

            rows=result.get(
                "rows",
                []
            ),

            answer=answer,

            business_explanation=(
                business_explanation
            ),

            status=result.get(
                "status",
                "failed"
            ),

            execution_time_ms=result.get(
                "execution_time_ms"
            ),

            trace_id=None,
        )

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"SQL Agent failed: {error}"
        )