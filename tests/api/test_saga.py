from typing import Generator

from fastapi.testclient import TestClient
from pytest import fixture

from sagery.app import app


@fixture
def test_client() -> Generator[TestClient, None, None]:
    with TestClient(app) as client:
        yield client


def test_sagas(test_client: TestClient) -> None:
    response = test_client.get("/sagas")
    response.raise_for_status()

    assert response.status_code == 200
    assert response.json() == [{"name": "sum2"}]
