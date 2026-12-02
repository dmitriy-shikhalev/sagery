import asyncio
import logging
from abc import ABC, abstractmethod
from typing import Any

from sagery.enums import OperatorStatus

logger = logging.getLogger(__name__)


class AbstractOperator(ABC):
    task: asyncio.Task
    time: int | None = None

    def __init__(
        self,
        queues: dict[str, asyncio.Queue[Any]],
    ) -> None:
        self.__queues = queues

    @property
    def queues(self) -> dict[str, asyncio.Queue[Any]]:
        return self.__queues

    @abstractmethod
    async def run(self) -> None:  # pragma: no coverage
        raise NotImplementedError


class sum_2(AbstractOperator):
    async def run(self) -> None:
        logger.info("Start sum_2 operator")
        value1 = await self.queues["a"].get()
        value2 = await self.queues["b"].get()

        await self.queues["c"].put(value1 + value2)
