import sys
from pathlib import Path

import requests
import streamlit as st


# --------------------------------------------------
# Project path
# --------------------------------------------------

PROJECT_ROOT = (
    Path(__file__).resolve().parent.parent
)

if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))


from app.config import settings


BACKEND_URL = settings.backend_url


# --------------------------------------------------
# Page configuration
# --------------------------------------------------

st.set_page_config(
    page_title="SQL Agent",
    page_icon="🤖",
    layout="wide"
)


st.title("SQL Agent")

st.write(
    "Ask any question about your connected MySQL data. "
    "The agent will generate SQL, retrieve the data "
    "and provide a business explanation."
)


# --------------------------------------------------
# Backend health
# --------------------------------------------------

def check_backend():
    """
    Check FastAPI and MySQL connection.
    """

    try:

        response = requests.get(
            f"{BACKEND_URL}/health",
            timeout=5
        )

        if response.status_code == 200:
            return response.json()

        return None

    except requests.RequestException:

        return None


@st.cache_data(ttl=60)
def get_database_info():
    """
    Get short database information
    from FastAPI.
    """

    try:

        response = requests.get(
            f"{BACKEND_URL}/database-info",
            timeout=10
        )

        if response.status_code == 200:
            return response.json()

        return None

    except requests.RequestException:

        return None


health = check_backend()


if health and health.get(
    "database_connected"
):

    st.success(
        "SQL Agent is connected to MySQL."
    )

else:

    st.error(
        "FastAPI or MySQL is not connected."
    )


# --------------------------------------------------
# Database overview
# --------------------------------------------------

if health and health.get(
    "database_connected"
):

    database_info = get_database_info()

    if database_info:

        st.subheader(
            "Connected Data"
        )

        col1, col2, col3 = st.columns(3)


        with col1:

            st.metric(
                "Database",
                database_info.get(
                    "database_name",
                    "Unknown"
                )
            )


        with col2:

            st.metric(
                "Data Type",
                database_info.get(
                    "data_type",
                    "Unknown"
                )
            )


        with col3:

            st.metric(
                "Tables",
                database_info.get(
                    "table_count",
                    0
                )
            )


        # Short description

        st.info(
            database_info.get(
                "description",
                ""
            )
        )


        # Table names

        tables = database_info.get(
            "tables",
            []
        )

        table_names = [
            table["table_name"]
            for table in tables
        ]

        if table_names:

            st.write(
                "**Available Tables:**"
            )

            st.write(
                " • ".join(table_names)
            )


        # Detailed table structure

        with st.expander(
            "View Database Structure"
        ):

            for table in tables:

                st.write(
                    f"**{table['table_name']}**"
                )

                columns = table.get(
                    "columns",
                    []
                )

                st.caption(
                    ", ".join(columns)
                )


st.divider()


# --------------------------------------------------
# User question
# --------------------------------------------------

st.subheader(
    "Ask Your Data"
)


question = st.text_area(
    "Question",
    placeholder=(
        "Ask any question that can be answered "
        "using the connected database..."
    ),
    height=120
)


submit_button = st.button(
    "Analyze",
    type="primary"
)


# --------------------------------------------------
# Run SQL Agent
# --------------------------------------------------

if submit_button:

    if not question.strip():

        st.warning(
            "Please enter a question."
        )

    elif not health:

        st.error(
            "Backend is not available."
        )

    else:

        try:

            with st.spinner(
                "Analyzing your question..."
            ):

                response = requests.post(
                    f"{BACKEND_URL}/query",
                    json={
                        "question": question
                    },
                    timeout=60
                )


            if response.status_code == 200:

                data = response.json()


                status = data.get(
                    "status",
                    "unknown"
                )


                answer = data.get(
                    "answer",
                    ""
                )


                business_explanation = (
                    data.get(
                        "business_explanation",
                        ""
                    )
                )


                generated_sql = data.get(
                    "generated_sql"
                )


                rows = data.get(
                    "rows",
                    []
                )


                execution_time = data.get(
                    "execution_time_ms"
                )


                # ----------------------------------
                # Status
                # ----------------------------------

                if status == "success":

                    st.success(
                        "Analysis completed successfully."
                    )

                elif status == "blocked":

                    st.warning(
                        "Request blocked by safety guard."
                    )

                else:

                    st.warning(
                        f"Agent status: {status}"
                    )


                # ----------------------------------
                # Answer
                # ----------------------------------

                if answer:

                    st.subheader(
                        "Answer"
                    )

                    st.write(
                        answer
                    )


                # ----------------------------------
                # Business Explanation
                # ----------------------------------

                if business_explanation:

                    st.subheader(
                        "Business Explanation"
                    )

                    st.info(
                        business_explanation
                    )


                # ----------------------------------
                # Database Results
                # ----------------------------------

                if rows:

                    st.subheader(
                        "Database Results"
                    )

                    st.dataframe(
                        rows,
                        use_container_width=True
                    )

                    st.caption(
                        f"{len(rows)} row(s) returned"
                    )


                # ----------------------------------
                # Generated SQL
                # ----------------------------------

                if generated_sql:

                    with st.expander(
                        "View Generated SQL"
                    ):

                        st.code(
                            generated_sql,
                            language="sql"
                        )


                # ----------------------------------
                # Execution time
                # ----------------------------------

                if execution_time is not None:

                    st.caption(
                        f"SQL execution time: "
                        f"{execution_time} ms"
                    )


            else:

                try:

                    error_data = (
                        response.json()
                    )

                    error_message = (
                        error_data.get(
                            "detail",
                            "Unknown backend error"
                        )
                    )

                except ValueError:

                    error_message = (
                        response.text
                    )


                st.error(
                    f"Backend error "
                    f"({response.status_code}): "
                    f"{error_message}"
                )


        except requests.RequestException as error:

            st.error(
                "Could not connect to FastAPI."
            )

            st.write(
                f"Error: {error}"
            )