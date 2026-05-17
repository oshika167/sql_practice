from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.encounter import Encounter
from app.models.patient import Patient
from app.schemas.encounter import EncounterCreate, EncounterRead

router = APIRouter(prefix="/encounters", tags=["encounters"])


@router.post("", response_model=EncounterRead, status_code=status.HTTP_201_CREATED)
def create_encounter(payload: EncounterCreate, db: Session = Depends(get_db)) -> Encounter:
    patient = db.get(Patient, payload.patient_id)
    if patient is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"patient not found: {payload.patient_id}",
        )

    encounter = Encounter(
        encounter_code=payload.encounter_code,
        patient_id=payload.patient_id,
        encounter_time=payload.encounter_time,
    )
    db.add(encounter)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"encounter_code already exists: {payload.encounter_code}",
        ) from exc
    db.refresh(encounter)
    return encounter
