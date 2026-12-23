import uuid
from collections.abc import Generator

from fastapi.testclient import TestClient
from pytest import fixture

from sagery.app import app
from sagery.models import Job as JobModel


@fixture
def test_client() -> Generator[TestClient]:
    with TestClient(app) as client:
        yield client


@fixture
def test_job(saga_name: str, test_client: TestClient) -> Generator[JobModel]:
    comment = str(uuid.uuid4())
    test_job = test_client.app.state.storage.create_job(saga_name, comment)

    try:
        yield test_job
    finally:
        test_client.app.state.storage.delete_job(test_job.id)
