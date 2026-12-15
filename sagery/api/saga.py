from typing import Any

from fastapi import APIRouter, Request

from sagery.settings import Saga

saga_router = APIRouter(prefix="/sagas")


@saga_router.get("/", response_model=list[Saga])
async def get_saga_list(request: Request) -> Any:
    return request.app.state.sagas
