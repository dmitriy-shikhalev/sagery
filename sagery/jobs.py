import asyncio
import logging
import uuid
from typing import Any

from sagery.enums import Status
from sagery.manager import Manager
from sagery.models import Job as JobModel
from sagery.schema import Saga

logger = logging.getLogger(__name__)


class Job:
    _task: asyncio.Task | None = None

    def __init__(self, saga: Saga, comment: str):
        self.id = uuid.uuid4().hex
        self.saga = saga
        self.comment = comment
        self.status = Status.NOT_STARTED

        queues: dict[str, asyncio.Queue] = {queue_name: asyncio.Queue() for queue_name in saga.queues}
        self.queues = queues
        self.manager: Manager = Manager(self.saga.operators, self.queues)

    def as_model(self) -> JobModel:
        return JobModel(id=self.id, saga_name=self.saga.name, comment=self.comment, status=self.status)

    async def start(self) -> None:
        self._task = asyncio.create_task(self.run())

    async def run(self) -> None:
        self.status = Status.RUNNING

        try:
            await self.manager.run()
        except asyncio.CancelledError:
            logger.info(f"Job {self.id} was cancelled")
            self.status = Status.CANCELLED
            self.manager.cancel()
        except Exception as error:
            logger.error(f"Job {self.id} failed: {error}")
            self.status = Status.ERROR
            self.manager.cancel()
        else:
            logger.info(f"Job {self.id} succeeded")
            self.status = Status.DONE

    def cancel(self) -> None:
        self.status = Status.CANCELLED
        self.manager.cancel()
