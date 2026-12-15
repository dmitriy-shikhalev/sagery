import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from sagery.api.api import router
from sagery.settings import Settings
from sagery.storage import Storage

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    logger.debug("Starting lifespan")
    app.state.settings = Settings()  # type: ignore
    app.state.sagas = app.state.settings.sagas
    saga_dict = {saga.name: saga for saga in app.state.settings.sagas}
    app.state.storage = Storage(saga_dict)
    logger.debug("Lifespan initialized")

    yield


app = FastAPI(title="sagery", lifespan=lifespan)


app.include_router(router)
