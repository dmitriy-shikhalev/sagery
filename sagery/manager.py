import logging
from asyncio import Queue, Task, create_task, gather

from sagery.operators import AbstractOperator
from sagery.schema import Operator as SchemaOperator

logger = logging.getLogger(__name__)


class Manager:
    operators: dict[str, AbstractOperator]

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
        self.tasks: list[Task] = []

    async def run(self) -> None:
        for name, operator in self.operators.items():
            logger.info(f"Starting operator {name}")
            self.tasks.append(create_task(operator.run(), name=name))
        await gather(*self.tasks, return_exceptions=True)

    def cancel(self) -> None:
        for task in self.tasks:
            logger.info("Cancelling operator %s", task.get_name())
            task.cancel()
