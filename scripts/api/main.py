"""FastAPI application — app creation, router registration, exception handlers."""

from fastapi import FastAPI

from scripts.api.exceptions import register_exception_handlers
from scripts.api.middleware import RequestLoggingMiddleware
from scripts.api.routers.agents import router as agents_router
from scripts.api.routers.chat import router as chat_router
from scripts.api.routers.edges import router as edges_router
from scripts.api.routers.evaluators import router as evaluators_router
from scripts.api.routers.execution import router as execution_router
from scripts.api.routers.graphs import router as graphs_router
from scripts.api.routers.knowledge import router as knowledge_router
from scripts.api.routers.nodes import router as nodes_router
from scripts.api.routers.prompts import router as prompts_router
from scripts.api.routers.python_functions import router as python_functions_router
from scripts.api.routers.templates import router as templates_router
from scripts.api.routers.test_cases import router as test_cases_router
from scripts.api.routers.test_results import router as test_results_router
from scripts.api.routers.test_runs import router as test_runs_router
from scripts.api.routers.test_sets import router as test_sets_router
from scripts.core.logging import configure_logging


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    configure_logging()

    app = FastAPI(title="Agent Builder")

    app.add_middleware(RequestLoggingMiddleware)
    register_exception_handlers(app)

    app.include_router(agents_router)
    app.include_router(graphs_router)
    app.include_router(nodes_router)
    app.include_router(edges_router)
    app.include_router(knowledge_router)
    app.include_router(prompts_router)
    app.include_router(python_functions_router)
    app.include_router(execution_router)
    app.include_router(test_sets_router)
    app.include_router(test_cases_router)
    app.include_router(test_results_router)
    app.include_router(test_runs_router)
    app.include_router(evaluators_router)
    app.include_router(chat_router)
    app.include_router(templates_router)

    @app.get("/api/health")
    def health() -> dict:
        return {"status": "ok"}

    return app
