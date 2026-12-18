from fastapi.testclient import TestClient


def test_sagas(test_client: TestClient) -> None:
    response = test_client.get("/sagas")
    response.raise_for_status()

    assert response.status_code == 200
    assert response.json() == [
        {
            "name": "sum2",
            "queues": ["a", "b", "c"],
            "operators": [{"package": "sagery", "module": "operators", "klass": "sum_2", "name": "s2"}],
        },
    ]
