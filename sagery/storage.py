from asyncio import Task, create_task

from sagery.enums import JobStatus
from sagery.jobs import Job
from sagery.schema import Saga


class Storage:
    def __init__(self, sagas_dict: dict[str, Saga]):
        self.sagas_dict = sagas_dict
        self._storage_job: dict[str, Job] = {}
        self._storage_task: dict[str, Task] = {}

    def create_job(self, saga_name: str, comment: str) -> Job:
        saga = self.sagas_dict[saga_name]
        job = Job(saga, comment)
        self._storage_job[job.id] = job
        return job

    def get_job(self, job_id: str) -> Job:
        return self._storage_job[job_id]

    async def start_job(self, job_id: str) -> Job:
        job = self._storage_job[job_id]
        self._storage_task[job.id] = create_task(job.run())
        return job

    def cancel_job(self, job_id: str) -> Job:
        job = self._storage_job[job_id]
        job.cancel()
        return job

    def delete_job(self, job_id: str) -> None:
        raise NotImplementedError
