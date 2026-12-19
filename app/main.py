import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from app.api.v1.router import router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.db.engine import open_database

settings = get_settings()
logger = logging.getLogger("app.main")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    configure_logging(settings)
    logger.info("Starting API")
    try:
        async with open_database(settings) as factory:
            app.state.session_factory = factory
            yield
    finally:
        logger.info("Stopped API")


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    debug=settings.app_debug,
    lifespan=lifespan,
)
app.include_router(router, prefix=settings.api_prefix)


if __name__ == "__main__":
    uvicorn.run(
        app,
        host=settings.app_host,
        port=settings.app_port,
        access_log=False,
        log_level=settings.log_level.lower(),
    )
