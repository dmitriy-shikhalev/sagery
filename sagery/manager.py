import logging
from asyncio import Queue, Task, create_task, gather

from sagery.enums import Status
from sagery.operators import AbstractOperator
from sagery.schema import Operator as SchemaOperator

logger = logging.getLogger(__name__)


class Manager:
    operators: dict[str, AbstractOperator]
    tasks: dict[str, Task]

    def __init__(
        self,
        schema_operators: dict[str, SchemaOperator],
        queues: dict[str, Queue],
    ):
        self.schema_operators = schema_operators
        self.queues = queues
        self.operators = {
            name: schema_operator.operator_cls(self.queues) for name, schema_operator in self.schema_operators.items()
        }
        self.tasks = {}

    def get_operator_status(self, name: str) -> Status:
        task = self.tasks[name]
        if task.cancelled():
            return Status.CANCELLED
        if task.exception() is not None:
            return Status.ERROR
        if task.done():
            return Status.DONE
        return Status.RUNNING

    def _get_all_statuses(self) -> list[Status]:
        statuses: list[Status] = []
        for name in self.tasks.keys():
            statuses.append(self.get_operator_status(name))
        return statuses

    def _has_tasks(self) -> bool:
        if not self.tasks:
            return False
        return True

    @property
    def status(self) -> Status:
        if not self._has_tasks():
            return Status.NOT_STARTED

        statuses = self._get_all_statuses()

        if any(status == Status.ERROR for status in statuses):
            return Status.ERROR
        if any(status == Status.CANCELLED for status in statuses):
            return Status.CANCELLED
        if all(status == Status.DONE for status in statuses):
            return Status.DONE
        return Status.RUNNING

    async def run(self) -> None:
        for name, operator in self.operators.items():
            logger.info(f"Starting operator {name}")
            self.tasks[name] = create_task(operator.run(), name=name)
        await gather(*self.tasks.values(), return_exceptions=True)

    def cancel(self) -> None:
        for name, task in self.tasks.items():
            logger.info("Cancelling operator %s", name)
            task.cancel()
