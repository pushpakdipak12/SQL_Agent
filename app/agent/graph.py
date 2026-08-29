from langgraph.graph import StateGraph, START, END

from app.config import settings
from app.agent.state import AgentState

from app.agent.nodes import (
    input_guard_node,
    schema_node,
    sql_generator_node,
    sql_validator_node,
    sql_executor_node,
    sql_repair_node,
    answer_generator_node,
)


def route_after_input_guard(state):
    """
    Continue only if input is safe.
    """

    if state.get("status") == "blocked":
        return "stop"

    return "continue"


def route_after_schema(state):
    """
    Stop if database schema could not be loaded.
    """

    if state.get("status") == "schema_error":
        return "stop"

    return "continue"


def route_after_generation(state):
    """
    Stop if LLM could not generate SQL.
    """

    if state.get("status") == "generation_error":
        return "stop"

    return "continue"


def route_after_validation(state):
    """
    Execute valid SQL.

    Repair invalid SQL if retries are still available.
    """

    if state.get("status") == "sql_valid":
        return "execute"

    retry_count = state.get("retry_count", 0)

    if retry_count < settings.max_sql_retries:
        return "repair"

    return "stop"


def route_after_execution(state):
    """
    Generate answer after successful execution.

    Repair SQL if execution failed.
    """

    if state.get("status") == "execution_success":
        return "answer"

    retry_count = state.get("retry_count", 0)

    if retry_count < settings.max_sql_retries:
        return "repair"

    return "stop"


def build_graph():
    """
    Build and compile the SQL Agent LangGraph workflow.
    """

    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node(
        "input_guard",
        input_guard_node,
    )

    workflow.add_node(
        "schema_reader",
        schema_node,
    )

    workflow.add_node(
        "sql_generator",
        sql_generator_node,
    )

    workflow.add_node(
        "sql_validator",
        sql_validator_node,
    )

    workflow.add_node(
        "sql_executor",
        sql_executor_node,
    )

    workflow.add_node(
        "sql_repair",
        sql_repair_node,
    )

    workflow.add_node(
        "answer_generator",
        answer_generator_node,
    )

    # Starting point
    workflow.add_edge(
        START,
        "input_guard",
    )

    # Input guard routing
    workflow.add_conditional_edges(
        "input_guard",
        route_after_input_guard,
        {
            "continue": "schema_reader",
            "stop": END,
        },
    )

    # Schema routing
    workflow.add_conditional_edges(
        "schema_reader",
        route_after_schema,
        {
            "continue": "sql_generator",
            "stop": END,
        },
    )

    # SQL generation routing
    workflow.add_conditional_edges(
        "sql_generator",
        route_after_generation,
        {
            "continue": "sql_validator",
            "stop": END,
        },
    )

    # SQL validation routing
    workflow.add_conditional_edges(
        "sql_validator",
        route_after_validation,
        {
            "execute": "sql_executor",
            "repair": "sql_repair",
            "stop": END,
        },
    )

    # SQL execution routing
    workflow.add_conditional_edges(
        "sql_executor",
        route_after_execution,
        {
            "answer": "answer_generator",
            "repair": "sql_repair",
            "stop": END,
        },
    )

    # Repaired SQL must be validated again
    workflow.add_edge(
        "sql_repair",
        "sql_validator",
    )

    # Final answer
    workflow.add_edge(
        "answer_generator",
        END,
    )

    return workflow.compile()


# Ready-to-use compiled graph
sql_agent_graph = build_graph()