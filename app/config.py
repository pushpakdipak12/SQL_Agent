from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL


# Load .env values into environment variables.
# This is also needed by LangSmith tracing.
load_dotenv()


class Settings(BaseSettings):

    # Application
    app_name: str = "SQL Agent"
    app_env: str = "development"

    # MySQL
    db_host: str = "localhost"
    db_port: int = 3306
    db_name: str
    db_user: str
    db_password: str

    # Groq
    groq_api_key: str
    groq_model: str = "openai/gpt-oss-20b"

    # LangSmith
    langsmith_tracing: bool = True
    langsmith_api_key: str | None = None
    langsmith_project: str = "sql-agent-project"

    # SQL Agent
    max_query_rows: int = 100
    max_sql_retries: int = 2
    query_timeout_seconds: int = 10

    # Backend
    backend_url: str = "http://127.0.0.1:8000"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    def get_database_url(self):
        """
        Create a safe SQLAlchemy MySQL URL.
        """

        return URL.create(
            drivername="mysql+pymysql",
            username=self.db_user,
            password=self.db_password,
            host=self.db_host,
            port=self.db_port,
            database=self.db_name
        )


settings = Settings()