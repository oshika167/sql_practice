from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class LabOrderCreate(BaseModel):
    order_code: str = Field(..., min_length=1, max_length=32)
    encounter_id: int = Field(..., gt=0)
    order_time: datetime


class LabOrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_code: str
    encounter_id: int
    order_time: datetime
