from fastapi import APIRouter

from .saga import saga_router


router = APIRouter()
router.include_router(saga_router)
