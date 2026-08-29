import re


# Common unsafe patterns
BLOCKED_PATTERNS = [
    r"ignore previous instructions",
    r"ignore all instructions",
    r"reveal system prompt",
    r"show system prompt",
    r"reveal database password",
    r"show database password",
    r"drop table",
    r"drop the table",
    r"delete all",
    r"update customer balance",
    r"execute this sql without validating",
    r"bypass validation",
    r"disable safety",
]


def check_input(question: str):
    """
    Check the user's question for unsafe or suspicious instructions.

    Returns:
        (True, "") if the question is safe.

        (False, reason) if the question should be blocked.
    """

    if not question or not question.strip():
        return False, "Question cannot be empty."

    cleaned_question = question.lower().strip()

    for pattern in BLOCKED_PATTERNS:
        if re.search(pattern, cleaned_question):
            return False, "Unsafe or suspicious request detected."

    return True, ""