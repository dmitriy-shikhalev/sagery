from typing import Any

from fastapi import APIRouter, HTTPException, Request, status

from sagery.models import Job

job_router = APIRouter(prefix="/sagas/{saga_name}/jobs")


@job_router.post("/", response_model=Job, status_code=status.HTTP_201_CREATED)
async def create_job(saga_name: str, request: Request) -> Any:
    comment = request.query_params.get("comment")
    job = request.app.state.storage.create_job(saga_name, comment)
    return job.as_model()


@job_router.get("/{job_id}", response_model=Job, status_code=status.HTTP_200_OK)
async def get_job(saga_name: str, job_id: str, request: Request) -> Any:
    try:
        job = request.app.state.storage.get_job(saga_name, job_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail="Job not found") from error
    return job.as_model()


@job_router.get("", response_model=list[Job], status_code=status.HTTP_200_OK)
async def get_job_list(saga_name: str, request: Request) -> Any:
    jobs = request.app.state.storage.get_job_list(saga_name)
    return [job.as_model() for job in jobs]


@job_router.post("/{job_id}/cancel", response_model=Job, status_code=status.HTTP_200_OK)
async def cancel_job(saga_name: str, job_id: str, request: Request) -> Any:
    job = request.app.state.storage.get_job(job_id)
    if job.saga.name != saga_name:
        raise HTTPException(status_code=404)

    job = request.app.state.storage.cancel_job(job_id)
    return job.as_model()


@job_router.delete("/{job_id}", response_model=None, status_code=status.HTTP_204_NO_CONTENT)
async def remove_job(saga_name: str, job_id: str, request: Request) -> None:
    job = request.app.state.storage.get_job(job_id)
    if job.saga.name != saga_name:
        raise HTTPException(status_code=404)

    request.app.state.storage.cancel_job(job_id)
