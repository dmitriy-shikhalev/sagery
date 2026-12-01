import asyncio
import logging
import uuid

from sagery.enums import JobStatus
from sagery.manager import Manager
from sagery.schema import Saga

logger = logging.getLogger(__name__)


class Job:
    def __init__(self, saga: Saga, comment: str):
        self.id = uuid.uuid4().hex
        self.saga = saga
        self.comment = comment
        self.status = JobStatus.PREPARING

        queues: dict[str, asyncio.Queue] = {queue_name: asyncio.Queue() for queue_name in saga.queues}
        self.queues = queues
        self.manager: Manager = Manager(self.saga.operators, self.queues)

    async def run(self) -> None:
        self.status = JobStatus.RUNNING

        try:
            await self.manager.run()
        except asyncio.CancelledError:
            logger.info(f"Job {self.id} was cancelled")
            self.status = JobStatus.ABORTED
        except Exception as error:
            logger.error(f"Job {self.id} failed: {error}")
            self.status = JobStatus.FAILED
        else:
            logger.info(f"Job {self.id} succeeded")
            self.status = JobStatus.DONE

    def cancel(self) -> None:
        self.manager.cancel()

    def error(self) -> None:
        self.manager.cancel()
