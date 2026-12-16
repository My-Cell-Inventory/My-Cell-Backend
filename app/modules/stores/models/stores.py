from datetime import date, datetime

from sqlalchemy import BigInteger, Boolean, Date, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.models import Base


class Store(Base):
    __tablename__ = "stores"
    __table_args__ = {"schema": "stores"}

    store_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(String(80), nullable=False, unique=True)
    address: Mapped[str | None] = mapped_column(String(150))
    semiannual_count_start_date: Mapped[date | None] = mapped_column(Date)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False)
    deleted_at: Mapped[datetime | None]


class Seller(Base):
    __tablename__ = "sellers"
    __table_args__ = {"schema": "stores"}

    seller_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    store_id: Mapped[int] = mapped_column(
        ForeignKey("stores.stores.store_id"), nullable=False, index=True
    )
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False)
    deleted_at: Mapped[datetime | None]
