from sagery.jobs import Job
from sagery.schema import Saga


class Storage:
    def __init__(self, sagas_dict: dict[str, Saga]):
        self.sagas_dict = sagas_dict
        self._jobs: dict[str, Job] = {}

    def create_job(self, saga_name: str, comment: str) -> Job:
        saga = self.sagas_dict[saga_name]
        job = Job(saga, comment)
        self._jobs[job.id] = job
        return job

    def get_job(self, job_id: str) -> Job:
        return self._jobs[job_id]

    async def start_job(self, job_id: str) -> Job:
        job = self._jobs[job_id]
        await job.start()
        return job

    def cancel_job(self, job_id: str) -> Job:
        job = self._jobs[job_id]
        job.cancel()
        return job

    def delete_job(self, job_id: str) -> None:
        del self._jobs[job_id]
