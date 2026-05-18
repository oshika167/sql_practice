from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class LabOrder(Base):
    __tablename__ = "lab_orders"
    __table_args__ = (
        Index("ix_lab_orders_order_code", "order_code", unique=True),
        {"comment": "检验申请单"},
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="主键",
    )
    order_code: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        comment="申请单业务编号（唯一）",
    )
    encounter_id: Mapped[int] = mapped_column(
        ForeignKey("encounters.id", ondelete="RESTRICT"),
        nullable=False,
        comment="就诊 ID（外键 encounters.id）",
    )
    order_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        comment="开单时间",
    )

    encounter: Mapped["Encounter"] = relationship(back_populates="lab_orders")
