from typing import Any

from fastapi import APIRouter, Request

from sagery.models import Job

job_router = APIRouter(prefix="/sagas/{saga_name}/jobs")


@job_router.post("/", response_model=Job, status_code=201)
async def create_job(saga_name: str, request: Request) -> Any:
    comment = request.query_params.get("comment")
    job = request.app.state.storage.create_job(saga_name, comment)
    return job.as_model()
