from collections.abc import Generator

from fastapi.testclient import TestClient
from pytest import fixture

from sagery.app import app


@fixture
def test_client() -> Generator[TestClient]:
    with TestClient(app) as client:
        yield client
