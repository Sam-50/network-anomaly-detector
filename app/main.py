"""FastAPI entry point."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.db import init_db
from app.routes.api import router as api_router
from app.routes.dashboard import router as dashboard_router
from app.schemas import HealthResponse


def create_app() -> FastAPI:
    """Create the FastAPI application."""
    init_db()
    app = FastAPI(title=settings.app_name, version="1.0.0")
    app.mount("/static", StaticFiles(directory=str(settings.base_dir / "app" / "static")), name="static")
    app.include_router(api_router)
    app.include_router(dashboard_router)

    @app.get("/health", response_model=HealthResponse)
    def health_check() -> HealthResponse:
        return HealthResponse(app_name=settings.app_name)

    return app


app = create_app()
