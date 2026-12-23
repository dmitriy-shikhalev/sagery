from unittest.mock import Mock

import pytest

from sagery.jobs import Job
from sagery.manager import Manager
from sagery.settings import Settings


@pytest.fixture(scope="session")
async def settings():
    return Settings()


@pytest.fixture(scope="session")
def saga_name() -> str:
    return "sum2"


@pytest.fixture
def job() -> Job:
    queues = [Mock(), Mock()]
    saga = Mock(queues=queues, operators={"a": Mock(), "b": Mock(), "c": Mock()})
    comment = Mock()
    job = Job(saga, comment)
    return job


@pytest.fixture
def manager() -> Manager:
    return Manager(queues={}, operators=[Mock()])
