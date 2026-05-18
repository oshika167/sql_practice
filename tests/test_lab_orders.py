import uuid
from datetime import datetime, timezone

from fastapi.testclient import TestClient


def _create_patient_and_encounter(client: TestClient) -> int:
    patient_code = f"P{uuid.uuid4().hex[:8].upper()}"
    patient_resp = client.post(
        "/api/v1/patients",
        json={
            "patient_code": patient_code,
            "name": "申请单测试",
            "gender": "F",
            "birth_date": "1990-01-15",
        },
    )
    assert patient_resp.status_code == 201
    patient_id = patient_resp.json()["id"]

    encounter_code = f"E{uuid.uuid4().hex[:8].upper()}"
    encounter_resp = client.post(
        "/api/v1/encounters",
        json={
            "encounter_code": encounter_code,
            "patient_id": patient_id,
            "encounter_time": datetime.now(timezone.utc).isoformat(),
        },
    )
    assert encounter_resp.status_code == 201
    return encounter_resp.json()["id"]


def test_create_lab_order(client: TestClient) -> None:
    encounter_id = _create_patient_and_encounter(client)
    order_code = f"LO{uuid.uuid4().hex[:8].upper()}"

    response = client.post(
        "/api/v1/lab-orders",
        json={
            "order_code": order_code,
            "encounter_id": encounter_id,
            "order_time": datetime.now(timezone.utc).isoformat(),
        },
    )
    assert response.status_code == 201
    body = response.json()
    assert body["order_code"] == order_code
    assert body["encounter_id"] == encounter_id


def test_create_lab_order_encounter_not_found(client: TestClient) -> None:
    response = client.post(
        "/api/v1/lab-orders",
        json={
            "order_code": "LO99999999",
            "encounter_id": 999999999,
            "order_time": datetime.now(timezone.utc).isoformat(),
        },
    )
    assert response.status_code == 404
