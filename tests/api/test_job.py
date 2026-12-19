from unittest.mock import ANY

from fastapi.testclient import TestClient


class TestJob:
    def test_create(self, test_client: TestClient) -> None:
        response = test_client.post("/sagas/sum2/jobs/")
        response.raise_for_status()

        assert response.status_code == 200
        assert response.json() == [
            {
                "id": ANY,
                "saga_name": "sum2",
                "status": "AWAITING",
            },
        ]
