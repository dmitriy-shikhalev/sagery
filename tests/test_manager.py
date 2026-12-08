from unittest.mock import AsyncMock, Mock, patch

from sagery.manager import Manager


class TestManager:
    def test_init(self) -> None:
        schema_operators = {Mock(): Mock()}
        queues = Mock()

        manager = Manager(schema_operators, queues)  # type: ignore[arg-type]
        assert manager.schema_operators == schema_operators

    @patch("sagery.manager.gather", new_callable=AsyncMock)
    @patch("sagery.manager.create_task")
    async def test_run(self, create_task_mock: Mock, gather_mock: Mock) -> None:
        name = Mock()
        schema_operators = {name: Mock()}
        queues = Mock()

        manager = Manager(schema_operators, queues)  # type: ignore[arg-type]
        await manager.run()

        schema_operators[name].operator_cls.return_value.run.assert_called_once_with()
        create_task_mock.assert_called_once_with(
            schema_operators[name].operator_cls.return_value.run.return_value, name=name
        )
        assert manager.tasks == {name: create_task_mock.return_value}
        gather_mock.assert_called_once_with(*manager.tasks.values(), return_exceptions=True)

    def test_cancel(self):
        name1 = Mock()
        name2 = Mock()
        schema_operators = {name1: Mock(), name2: Mock()}
        queues = Mock()
        manager = Manager(schema_operators, queues)  # type: ignore[arg-type]
        tasks = {name1: Mock(), name2: Mock()}

        with patch.object(manager, "tasks", tasks):
            manager.cancel()

            tasks[name1].cancel.assert_called_once_with()
            tasks[name2].cancel.assert_called_once_with()
