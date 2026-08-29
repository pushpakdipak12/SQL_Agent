from sqlalchemy import inspect
from sqlalchemy.exc import SQLAlchemyError

from app.config import settings
from app.database.connection import engine


def get_table_names():
    """
    Return all table names from the connected database.
    """

    try:
        inspector = inspect(engine)

        return inspector.get_table_names()

    except SQLAlchemyError as error:
        print(f"Could not read table names: {error}")

        return []


def detect_data_type(table_names):
    """
    Give a simple description of the type of data
    based on available table names.
    """

    names = " ".join(table_names).lower()

    # Banking / Finance
    if any(
        word in names
        for word in [
            "account",
            "transaction",
            "loan",
            "customer",
            "branch",
            "payment",
        ]
    ):
        return (
            "Banking / Financial Data",
            (
                "This database appears to contain banking or financial "
                "information such as customers, accounts, transactions, "
                "loans, payments or related records."
            ),
        )

    # E-commerce
    if any(
        word in names
        for word in [
            "product",
            "order",
            "cart",
            "inventory",
            "shipment",
        ]
    ):
        return (
            "E-commerce / Sales Data",
            (
                "This database appears to contain e-commerce or sales "
                "information such as products, customers, orders, "
                "inventory and sales transactions."
            ),
        )

    # Employee / HR
    if any(
        word in names
        for word in [
            "employee",
            "department",
            "salary",
            "attendance",
            "payroll",
        ]
    ):
        return (
            "Employee / HR Data",
            (
                "This database appears to contain employee or HR "
                "information such as employees, departments, salaries, "
                "attendance or payroll."
            ),
        )

    # Healthcare
    if any(
        word in names
        for word in [
            "patient",
            "doctor",
            "hospital",
            "appointment",
            "medical",
        ]
    ):
        return (
            "Healthcare Data",
            (
                "This database appears to contain healthcare information "
                "such as patients, doctors, appointments or medical records."
            ),
        )

    # Generic fallback
    return (
        "Relational Business Data",
        (
            "This database contains structured relational data. "
            "You can ask questions using the tables available below."
        ),
    )


def get_database_info():
    """
    Return simple information about the connected database.

    Used by the frontend to show:
    - database name
    - data type
    - table count
    - table names
    - table columns
    """

    try:
        inspector = inspect(engine)

        table_names = inspector.get_table_names()

        data_type, description = detect_data_type(
            table_names
        )

        tables = []

        for table_name in table_names:

            columns = inspector.get_columns(
                table_name
            )

            column_names = [
                column["name"]
                for column in columns
            ]

            tables.append(
                {
                    "table_name": table_name,
                    "columns": column_names,
                }
            )

        return {
            "database_name": settings.db_name,
            "data_type": data_type,
            "description": description,
            "table_count": len(table_names),
            "tables": tables,
        }

    except SQLAlchemyError as error:

        print(
            f"Could not read database information: {error}"
        )

        return {}


def get_database_schema():
    """
    Read tables, columns, primary keys
    and foreign keys.

    This detailed schema is sent to the LLM
    while generating SQL.
    """

    try:
        inspector = inspect(engine)

        table_names = inspector.get_table_names()

        schema_lines = []

        for table_name in table_names:

            schema_lines.append(
                f"Table: {table_name}"
            )

            # Columns
            columns = inspector.get_columns(
                table_name
            )

            schema_lines.append(
                "Columns:"
            )

            for column in columns:

                column_name = column["name"]

                column_type = str(
                    column["type"]
                )

                schema_lines.append(
                    f"- {column_name}: {column_type}"
                )

            # Primary key
            primary_key = (
                inspector.get_pk_constraint(
                    table_name
                )
            )

            primary_columns = primary_key.get(
                "constrained_columns",
                []
            )

            if primary_columns:

                schema_lines.append(
                    "Primary Key: "
                    + ", ".join(primary_columns)
                )

            # Foreign keys
            foreign_keys = (
                inspector.get_foreign_keys(
                    table_name
                )
            )

            if foreign_keys:

                schema_lines.append(
                    "Foreign Keys:"
                )

                for foreign_key in foreign_keys:

                    local_columns = (
                        foreign_key.get(
                            "constrained_columns",
                            []
                        )
                    )

                    referenced_table = (
                        foreign_key.get(
                            "referred_table"
                        )
                    )

                    referenced_columns = (
                        foreign_key.get(
                            "referred_columns",
                            []
                        )
                    )

                    schema_lines.append(
                        f"- {', '.join(local_columns)} "
                        f"-> {referenced_table}."
                        f"{', '.join(referenced_columns)}"
                    )

            schema_lines.append("")

        return "\n".join(schema_lines)

    except SQLAlchemyError as error:

        print(
            f"Could not read database schema: {error}"
        )

        return ""