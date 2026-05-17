from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class EncounterCreate(BaseModel):
    encounter_code: str = Field(..., min_length=1, max_length=32)
    patient_id: int = Field(..., gt=0)
    encounter_time: datetime


class EncounterRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    encounter_code: str
    patient_id: int
    encounter_time: datetime
