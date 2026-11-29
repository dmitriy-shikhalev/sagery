import asyncio
import uuid

from sagery.enums import JobStatus
from sagery.operators import AbstractOperator
from sagery.schema import Saga


class Job:
    task: asyncio.Task | None = None

    def __init__(self, saga: Saga, comment: str):
        self.id = uuid.uuid4().hex
        self.saga = saga
        self.comment = comment
        self.status = JobStatus.PREPARING

        queues: dict[str, asyncio.Queue] = {queue_name: asyncio.Queue() for queue_name in saga.queues}
        operator_saga_dict = dict(saga.operators.items())

        self.queues = queues
        self.operator_saga_dict = operator_saga_dict
        self.operators: dict[str, AbstractOperator] = {}

        self.managers: dict[str, Manager] = {}

    async def start(self) -> None:
        self.status = JobStatus.PROCESSING

        for operator_saga in self.operator_saga_dict.values():
            manager = Manager(self.saga, operator_saga)
            operator = operator_saga.operator_cls(self.queues)
            await operator.start()

        self._task = asyncio.create_task(self.run())

    def cancel(self) -> None:
        self._task.cancel()
        self.status = JobStatus.ABORTED
        for manager in self.managers:
            manager.cancel()
