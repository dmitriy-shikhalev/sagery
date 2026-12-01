import logging
from asyncio import Queue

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

    async def start(self) -> None:
        for name, operator in self.operators.items():
            logger.info(f"Starting operator {name}")
            await operator.start()

    def cancel(self) -> None:
        for name, operator in self.operators.items():
            logger.info(f"Cancelling operator {name}")
            operator.cancel()
