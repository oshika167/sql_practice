import uuid
from datetime import datetime, timezone

from fastapi.testclient import TestClient


def test_create_encounter(client: TestClient) -> None:
    patient_code = f"P{uuid.uuid4().hex[:8].upper()}"
    patient_resp = client.post(
        "/api/v1/patients",
        json={
            "patient_code": patient_code,
            "name": "就诊测试",
            "gender": "M",
            "birth_date": "1995-07-01",
        },
    )
    assert patient_resp.status_code == 201
    patient_id = patient_resp.json()["id"]

    encounter_code = f"E{uuid.uuid4().hex[:8].upper()}"
    response = client.post(
        "/api/v1/encounters",
        json={
            "encounter_code": encounter_code,
            "patient_id": patient_id,
            "encounter_time": datetime.now(timezone.utc).isoformat(),
        },
    )
    assert response.status_code == 201
    body = response.json()
    assert body["encounter_code"] == encounter_code
    assert body["patient_id"] == patient_id


def test_create_encounter_patient_not_found(client: TestClient) -> None:
    response = client.post(
        "/api/v1/encounters",
        json={
            "encounter_code": "E99999999",
            "patient_id": 999999999,
            "encounter_time": datetime.now(timezone.utc).isoformat(),
        },
    )
    assert response.status_code == 404
