"""
This module initializes and configures the FastAPI application with necessary routers and middleware.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import search
from app.routes.history import router as history_router


def create_app() -> FastAPI:
    """
    Creates and configures a new FastAPI application instance.
    
    Returns:
        FastAPI: A configured FastAPI application instance
    """
    app = FastAPI(
        title='Drug Search API',
        description='An API for searching and retrieving drug information.'
    )
    init_routers(app)
    configure_middlewares(app)
    return app


def init_routers(app: FastAPI) -> None:
    """
    Initializes and registers all API route handlers.
    
    Args:
        app (FastAPI): The FastAPI application instance
    """
    app.include_router(search.router)  # Register search-related routes
    app.include_router(history_router)  # Register history-related routes


def configure_middlewares(app: FastAPI) -> None:
    """
    Configures middleware components for the application.
    
    Args:
        app (FastAPI): The FastAPI application instance
    """
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"]
    )

# Initialize the FastAPI application
app = create_app()
