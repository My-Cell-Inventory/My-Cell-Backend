from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, SmallInteger, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.models import Base


class ActionType(Base):
    __tablename__ = "action_types"
    __table_args__ = {"schema": "audit"}

    action_type_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    code: Mapped[str] = mapped_column(String(40), nullable=False, unique=True)
    description: Mapped[str] = mapped_column(String(120), nullable=False)


class AuditLog(Base):
    __tablename__ = "audit_log"
    __table_args__ = {"schema": "audit"}

    audit_log_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("identity.users.user_id"), nullable=False)
    store_id: Mapped[int | None] = mapped_column(ForeignKey("stores.stores.store_id"))
    action_type_id: Mapped[int] = mapped_column(
        ForeignKey("audit.action_types.action_type_id"), nullable=False
    )
    detail: Mapped[str] = mapped_column(Text, nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
