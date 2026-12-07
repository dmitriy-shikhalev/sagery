from unittest.mock import Mock, call, patch

import pytest

from sagery.enums import Status
from sagery.jobs import Job


@pytest.fixture
def job() -> Job:
    queues = [Mock(), Mock()]
    saga = Mock(queues=queues, operators={"a": Mock(), "b": Mock(), "c": Mock()})
    comment = Mock()
    job = Job(saga, comment)
    return job


class TestJob:
    @patch("sagery.jobs.Manager")
    @patch("sagery.jobs.asyncio.Queue")
    @patch("sagery.jobs.uuid.uuid4")
    def test_init(self, uuid4_mock: Mock, queue_mock: Mock, manager_mock: Mock) -> None:
        queues = [Mock(), Mock()]
        saga = Mock(queues=queues)
        comment = Mock()
        job = Job(saga, comment)

        uuid4_mock.assert_called_once_with()
        assert job.id == uuid4_mock.return_value.hex
        assert job.saga == saga
        assert job.comment == comment
        assert job.status == Status.NOT_STARTED

        assert queue_mock.call_args_list == [call(), call()]
        assert job.queues == {queues[0]: queue_mock.return_value, queues[1]: queue_mock.return_value}

        manager_mock.assert_called_once_with(saga.operators, job.queues)
        assert job.manager == manager_mock.return_value

    @patch("sagery.jobs.asyncio.create_task")
    async def test_start(self, create_task_mock: Mock, job: Job):
        with patch.object(job, "run", new_callable=Mock) as run_mock:
            await job.start()

            run_mock.assert_called_once_with()
            create_task_mock.assert_called_once_with(run_mock.return_value)
            assert job._task == create_task_mock.return_value
