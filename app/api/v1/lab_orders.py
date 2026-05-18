from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.encounter import Encounter
from app.models.lab_order import LabOrder
from app.schemas.lab_order import LabOrderCreate, LabOrderRead

router = APIRouter(prefix="/lab-orders", tags=["lab-orders"])


@router.post("", response_model=LabOrderRead, status_code=status.HTTP_201_CREATED)
def create_lab_order(payload: LabOrderCreate, db: Session = Depends(get_db)) -> LabOrder:
    encounter = db.get(Encounter, payload.encounter_id)
    if encounter is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"encounter not found: {payload.encounter_id}",
        )

    lab_order = LabOrder(
        order_code=payload.order_code,
        encounter_id=payload.encounter_id,
        order_time=payload.order_time,
    )
    db.add(lab_order)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"order_code already exists: {payload.order_code}",
        ) from exc
    db.refresh(lab_order)
    return lab_order
