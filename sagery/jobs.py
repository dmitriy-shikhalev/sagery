import asyncio
import uuid

from sagery.enums import JobStatus
from sagery.manager import Manager
from sagery.schema import Saga


class Job:
    def __init__(self, saga: Saga, comment: str):
        self.id = uuid.uuid4().hex
        self.saga = saga
        self.comment = comment
        self.status = JobStatus.PREPARING

        queues: dict[str, asyncio.Queue] = {queue_name: asyncio.Queue() for queue_name in saga.queues}
        self.queues = queues
        self.manager: Manager = Manager(self.saga.operators, self.queues, self)  # todo: remove third arg in Manager before end

    async def start(self) -> None:
        self.status = JobStatus.PROCESSING
        await self.manager.start()

    def cancel(self) -> None:
        self.status = JobStatus.ABORTED
        self.manager.cancel()

    def abort(self) -> None:
        self.status = JobStatus.ABORTED
        self.manager.abort()

    def error(self) -> None:
        self.status = JobStatus.FAILED
        self.manager.error()

    def done(self) -> None:
        self.status = JobStatus.DONE
