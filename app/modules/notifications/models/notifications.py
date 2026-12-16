from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, SmallInteger, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.models import Base


class NotificationType(Base):
    __tablename__ = "notification_types"
    __table_args__ = {"schema": "audit"}

    notification_type_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    code: Mapped[str] = mapped_column(String(30), nullable=False, unique=True)
    name: Mapped[str] = mapped_column(String(60), nullable=False)
    icon: Mapped[str] = mapped_column(String(30), nullable=False)
    tone: Mapped[str] = mapped_column(String(15), nullable=False)


class Notification(Base):
    __tablename__ = "notifications"
    __table_args__ = {"schema": "audit"}

    notification_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    notification_type_id: Mapped[int] = mapped_column(
        ForeignKey("audit.notification_types.notification_type_id"), nullable=False
    )
    store_id: Mapped[int | None] = mapped_column(ForeignKey("stores.stores.store_id"))
    message: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class NotificationRecipient(Base):
    __tablename__ = "notification_recipients"
    __table_args__ = {"schema": "audit"}

    notification_id: Mapped[int] = mapped_column(
        ForeignKey("audit.notifications.notification_id"), primary_key=True
    )
    user_id: Mapped[int] = mapped_column(ForeignKey("identity.users.user_id"), primary_key=True)
    read_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
