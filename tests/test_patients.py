import uuid

from fastapi.testclient import TestClient


def test_create_patient(client: TestClient) -> None:
    code = f"P{uuid.uuid4().hex[:8].upper()}"
    response = client.post(
        "/api/v1/patients",
        json={
            "patient_code": code,
            "name": "测试患者",
            "gender": "F",
            "birth_date": "2000-03-01",
        },
    )
    assert response.status_code == 201
    body = response.json()
    assert body["patient_code"] == code
    assert body["id"] > 0
