from unittest.mock import ANY

from fastapi.testclient import TestClient


class TestJob:
    def test_create(self, test_client: TestClient) -> None:
        response = test_client.post("/sagas/sum2/jobs/")
        response.raise_for_status()

        assert response.status_code == 201
        assert response.json() == {
            "id": ANY,
            "saga_name": "sum2",
            "status": "not_started",
            "comment": None,
        }

    def test_get(self, test_job, test_client: TestClient) -> None:
        job_id = "test_job_id"
        response = test_client.get(f"/sagas/sum2/jobs/{job_id}/")
        response.raise_for_status()

        assert response.status_code == 200
        assert response.json() == {
            "id": ANY,
            "saga_name": "sum2",
            "status": "not_started",
            "comment": None,
        }
