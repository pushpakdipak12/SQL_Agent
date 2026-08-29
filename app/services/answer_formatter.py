def answer_generator_node(state):
    """
    Convert SQL query results into a clear business answer.
    """

    rows = state.get("rows", [])
    question = state.get("question", "")
    sql = state.get("validated_sql", "")

    # Case 1: Query worked but returned no data
    if not rows:
        return {
            "answer": "No matching records were found for your question.",
            "status": "success",
            "error": "",
        }

    # Prepare database result for the LLM
    formatted_rows = format_rows_for_prompt(rows)

    prompt = ANSWER_PROMPT.format(
        question=question,
        sql=sql,
        rows=formatted_rows,
    )

    try:
        response = llm.invoke(prompt)

        answer = response.content.strip()

        # Handle empty LLM response
        if not answer:
            answer = (
                f"The query executed successfully and returned "
                f"{len(rows)} record(s)."
            )

        return {
            "answer": answer,
            "status": "success",
            "error": "",
        }

    except Exception as error:
        # SQL execution already succeeded.
        # Only natural-language answer generation failed.
        return {
            "answer": (
                f"The database query executed successfully and returned "
                f"{len(rows)} record(s). You can view the results in the table below."
            ),
            "status": "success",
            "error": f"Answer generation failed: {str(error)}",
        }