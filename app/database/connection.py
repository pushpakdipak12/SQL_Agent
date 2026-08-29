from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

from app.config import settings


# Create SQLAlchemy engine
engine = create_engine(
    settings.get_database_url(),
    pool_pre_ping=True
)


def get_connection():
    """
    Return a database connection.
    """
    return engine.connect()


def test_database_connection():
    """
    Check whether MySQL connection is working.
    """

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return True

    except SQLAlchemyError as error:
        print(f"Database connection failed: {error}")
        return False