from fastapi import FastAPI

from app.api.routes import router
from app.config import settings
from app.observability.logging_config import setup_logging


# Configure logging
setup_logging()


app = FastAPI(
    title=settings.app_name,
    description="Natural Language to MySQL SQL Agent",
    version="1.0.0",
)


# Register API routes
app.include_router(router)


@app.get("/")
def root():
    """
    Simple root endpoint.
    """

    return {
        "message": "SQL Agent API is running."
    }