from datetime import date, datetime

from sqlalchemy import Date, DateTime, Index, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Patient(Base):
    __tablename__ = "patients"
    __table_args__ = (
        Index("ix_patients_patient_code", "patient_code", unique=True),
        {"comment": "患者"},
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="主键",
    )
    patient_code: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        comment="患者业务编号（唯一）",
    )
    name: Mapped[str] = mapped_column(
        String(128),
        nullable=False,
        comment="姓名",
    )
    gender: Mapped[str] = mapped_column(
        String(16),
        nullable=False,
        comment="性别",
    )
    birth_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        comment="出生日期",
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        comment="创建时间",
    )

    encounters: Mapped[list["Encounter"]] = relationship(back_populates="patient")
