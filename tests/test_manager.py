from unittest.mock import AsyncMock, Mock, patch

from sagery.enums import Status
from sagery.manager import Manager


class TestManager:
    def test_init(self) -> None:
        schema_operators = {Mock(): Mock()}
        queues = Mock()

        manager = Manager(schema_operators, queues)  # type: ignore[arg-type]
        assert manager.schema_operators == schema_operators

    def test_get_operator_status_cancelled(self, manager: Manager) -> None:
        with patch.object(manager, "tasks", {"cancelled-task": Mock(cancelled=Mock(return_value=True))}):
            assert manager.get_operator_status("cancelled-task") == Status.CANCELLED

    def test_get_operator_status_error(self, manager: Manager) -> None:
        with patch.object(
            manager,
            "tasks",
            {"error-task": Mock(cancelled=Mock(return_value=False), exception=Mock(return_value=True))},
        ):
            assert manager.get_operator_status("error-task") == Status.ERROR

    def test_get_operator_status_done(self, manager: Manager) -> None:
        with patch.object(
            manager,
            "tasks",
            {
                "done-task": Mock(
                    cancelled=Mock(return_value=False),
                    exception=Mock(return_value=None),
                    done=Mock(return_value=True),
                ),
            },
        ):
            assert manager.get_operator_status("done-task") == Status.DONE

    def test_get_operator_status_running(self, manager: Manager) -> None:
        with patch.object(
            manager,
            "tasks",
            {
                "running-task": Mock(
                    cancelled=Mock(return_value=False),
                    exception=Mock(return_value=None),
                    done=Mock(return_value=False),
                ),
            },
        ):
            assert manager.get_operator_status("running-task") == Status.RUNNING

    def test_get_all_statuses(self, manager: Manager) -> None:
        tasks = {Mock(): None, Mock(): None, Mock(): None}
        with (
            patch.object(
                manager,
                "get_operator_status",
                side_effect=[Status.CANCELLED, Status.DONE, Status.RUNNING],
            ) as get_operator_statuses_mock,
            patch.object(manager, "tasks", tasks),
        ):
            statuses: list[Status] = manager._get_all_statuses()

            assert statuses == [Status.CANCELLED, Status.DONE, Status.RUNNING]

            assert get_operator_statuses_mock.call_count == 3
            names = list(tasks.keys())
            get_operator_statuses_mock.assert_any_call(names[0])
            get_operator_statuses_mock.assert_any_call(names[1])
            get_operator_statuses_mock.assert_any_call(names[2])

    def test_has_tasks_nothing(self, manager: Manager) -> None:
        with patch.object(manager, "tasks", {}):
            assert manager._has_tasks() is False

    def test_has_tasks_exists(self, manager: Manager) -> None:
        with patch.object(manager, "tasks", {Mock(): Mock()}):
            assert manager._has_tasks() is True

    def test_status_not_started(self, manager: Manager) -> None:
        with patch.object(manager, "_has_tasks", return_value=False):
            assert manager.status == Status.NOT_STARTED

    def test_status_error(self, manager: Manager) -> None:
        with (
            patch.object(
                manager,
                "_get_all_statuses",
                Mock(return_value=[Status.ERROR, Status.CANCELLED, Status.DONE, Status.RUNNING]),
            ),
            patch.object(manager, "_has_tasks", return_value=True),
        ):
            assert manager.status == Status.ERROR

    def test_status_cancelled(self, manager: Manager) -> None:
        with (
            patch.object(
                manager,
                "_get_all_statuses",
                Mock(return_value=[Status.NOT_STARTED, Status.CANCELLED, Status.DONE, Status.RUNNING]),
            ),
            patch.object(manager, "_has_tasks", return_value=True),
        ):
            assert manager.status == Status.CANCELLED

    def test_status_done(self, manager: Manager) -> None:
        with (
            patch.object(
                manager,
                "_get_all_statuses",
                Mock(return_value=[Status.DONE, Status.DONE, Status.DONE, Status.DONE]),
            ),
            patch.object(manager, "_has_tasks", return_value=True),
        ):
            assert manager.status == Status.DONE

    def test_status_running(self, manager: Manager) -> None:
        with (
            patch.object(
                manager,
                "_get_all_statuses",
                Mock(return_value=[Status.NOT_STARTED, Status.DONE, Status.DONE, Status.RUNNING]),
            ),
            patch.object(manager, "_has_tasks", return_value=True),
        ):
            assert manager.status == Status.RUNNING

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
