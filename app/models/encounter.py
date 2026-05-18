from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Encounter(Base):
    __tablename__ = "encounters"
    __table_args__ = (
        Index("ix_encounters_encounter_code", "encounter_code", unique=True),
        {"comment": "就诊记录"},
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="主键",
    )
    encounter_code: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        comment="就诊业务编号（唯一）",
    )
    patient_id: Mapped[int] = mapped_column(
        ForeignKey("patients.id", ondelete="RESTRICT"),
        nullable=False,
        comment="患者 ID（外键 patients.id）",
    )
    encounter_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        comment="就诊时间",
    )

    patient: Mapped["Patient"] = relationship(back_populates="encounters")
    lab_orders: Mapped[list["LabOrder"]] = relationship(back_populates="encounter")
