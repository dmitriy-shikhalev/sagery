from unittest.mock import AsyncMock, Mock, patch

from sagery.operators import sum_2


class _Exception(Exception):
    pass


class TestSum2Operator:
    @patch("sagery.operators.asyncio.Queue")
    def test_init_ok(self, queue_mock: Mock) -> None:
        queues = Mock()
        operator = sum_2(queues)

        queue_mock.assert_not_called()
        assert operator.queues == queues

    async def test_run_ok(self) -> None:
        queues = {"a": Mock(get=AsyncMock(return_value=1)), "b": Mock(get=AsyncMock(return_value=2)), "c": AsyncMock()}
        operator = sum_2(queues)  # type: ignore[arg-type]

        await operator.run()

        queues["a"].get.assert_called_once_with()
        queues["b"].get.assert_called_once_with()
        queues["c"].put.assert_called_once_with(3)
