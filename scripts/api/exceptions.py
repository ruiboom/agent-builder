"""Exception-to-HTTP-response mapping."""

import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from scripts.core.graph.template_service import TemplateNotFoundError
from scripts.core.graph.types import GraphNotValidatedError
from scripts.storage.exceptions import (
    DuplicateEntityError,
    EntityNotFoundError,
    ForeignKeyViolationError,
)

logger = logging.getLogger(__name__)


def register_exception_handlers(app: FastAPI) -> None:
    """Register domain exception handlers on the FastAPI app."""

    @app.exception_handler(EntityNotFoundError)
    def _handle_not_found(request: Request, exc: EntityNotFoundError) -> JSONResponse:
        logger.warning("%s %s — %s", request.method, request.url.path, exc)
        return JSONResponse(
            status_code=404,
            content={"error_type": "not_found", "detail": str(exc)},
        )

    @app.exception_handler(TemplateNotFoundError)
    def _handle_template_not_found(
        request: Request, exc: TemplateNotFoundError
    ) -> JSONResponse:
        logger.warning("%s %s — %s", request.method, request.url.path, exc)
        return JSONResponse(
            status_code=404,
            content={"error_type": "not_found", "detail": str(exc)},
        )

    @app.exception_handler(DuplicateEntityError)
    def _handle_duplicate(request: Request, exc: DuplicateEntityError) -> JSONResponse:
        logger.warning("%s %s — %s", request.method, request.url.path, exc)
        return JSONResponse(
            status_code=409,
            content={"error_type": "duplicate", "detail": str(exc)},
        )

    @app.exception_handler(ForeignKeyViolationError)
    def _handle_fk_violation(
        request: Request, exc: ForeignKeyViolationError
    ) -> JSONResponse:
        logger.warning("%s %s — %s", request.method, request.url.path, exc)
        return JSONResponse(
            status_code=409,
            content={"error_type": "foreign_key", "detail": str(exc)},
        )

    @app.exception_handler(GraphNotValidatedError)
    def _handle_graph_not_validated(
        request: Request, exc: GraphNotValidatedError
    ) -> JSONResponse:
        logger.warning("%s %s — %s", request.method, request.url.path, exc)
        return JSONResponse(
            status_code=422,
            content={
                "error_type": "graph_not_validated",
                "detail": str(exc),
            },
        )

    @app.exception_handler(ValueError)
    def _handle_value_error(request: Request, exc: ValueError) -> JSONResponse:
        logger.warning("%s %s — %s", request.method, request.url.path, exc)
        return JSONResponse(
            status_code=422,
            content={"error_type": "validation_error", "detail": str(exc)},
        )

    @app.exception_handler(RuntimeError)
    def _handle_runtime_error(request: Request, exc: RuntimeError) -> JSONResponse:
        logger.error("%s %s — %s", request.method, request.url.path, exc)
        return JSONResponse(
            status_code=502,
            content={"error_type": "execution_error", "detail": str(exc)},
        )

    @app.exception_handler(Exception)
    def _handle_generic(request: Request, exc: Exception) -> JSONResponse:
        logger.exception(
            "%s %s — unhandled exception", request.method, request.url.path
        )
        return JSONResponse(
            status_code=500,
            content={
                "error_type": "internal_error",
                "detail": "Internal server error",
            },
        )
