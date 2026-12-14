from fastapi import APIRouter
from sagery.settings import Saga

saga_router = APIRouter(prefix="/sagas")


@saga_router.get("/", response_model=list[Saga])
async def get_saga_list():
    raise NotImplementedError()
