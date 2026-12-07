"""FastAPI application entrypoint.

This layer only ever reads results produced by the research/backtest
layers below it (see docs/architecture.md). It must never contain broker
order-routing or live-trading logic.

Run locally with:

    uvicorn app.api.main:app --reload
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import __version__
from app.api.dependencies import get_app_config
from app.api.routes import config as config_routes
from app.api.routes import health as health_routes
from app.utils.logging_config import configure_logging, get_logger

# Configure logging from the validated config before any other logger in
# this process is created, so the configured level actually takes effect.
configure_logging(get_app_config().logging.level)
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    app_config = get_app_config()
    logger.info(
        "backend startup",
        extra={"environment": app_config.environment, "version": __version__},
    )
    yield
    logger.info("backend shutdown")


app = FastAPI(
    title="NIFTY Options Research API",
    version=__version__,
    description="Read-only API over the NIFTY options research system. No live trading.",
    lifespan=lifespan,
)

app.include_router(health_routes.router)
app.include_router(config_routes.router)
