from unittest.mock import ANY

from fastapi import status
from fastapi.testclient import TestClient


class TestJob:
    def test_create(self, test_client: TestClient) -> None:
        response = test_client.post("/sagas/sum2/jobs/")
        response.raise_for_status()

        assert response.status_code == status.HTTP_201_CREATED
        assert response.json() == {
            "id": ANY,
            "saga_name": "sum2",
            "status": "not_started",
            "comment": None,
        }

    def test_get(self, test_job, test_client: TestClient) -> None:
        response = test_client.get(f"/sagas/sum2/jobs/{test_job.id}/")
        response.raise_for_status()

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == {
            "id": ANY,
            "saga_name": "sum2",
            "status": "not_started",
            "comment": test_job.comment,
        }

    def test_get_wrong_saga(self, test_job, test_client: TestClient) -> None:
        response = test_client.get(f"/sagas/wrong-saga/jobs/{test_job.id}/")

        assert response.status_code == status.HTTP_404_NOT_FOUND
