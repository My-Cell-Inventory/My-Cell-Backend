from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import BigInteger, Date, DateTime, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.models import Base


class CashMovement(Base):
    __tablename__ = "cash_movements"
    __table_args__ = {"schema": "sales"}

    cash_movement_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    store_id: Mapped[int] = mapped_column(ForeignKey("stores.stores.store_id"), nullable=False)
    movement_type: Mapped[str] = mapped_column(String(7), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    payment_method_id: Mapped[int] = mapped_column(
        ForeignKey("sales.payment_methods.payment_method_id"), nullable=False
    )
    sale_number: Mapped[int | None] = mapped_column(ForeignKey("sales.sales.sale_number"))
    after_sales_id: Mapped[int | None] = mapped_column(BigInteger)
    description: Mapped[str | None] = mapped_column(String(150))
    recorded_by_user_id: Mapped[int] = mapped_column(
        ForeignKey("identity.users.user_id"), nullable=False
    )
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class CashClosure(Base):
    __tablename__ = "cash_closures"
    __table_args__ = {"schema": "sales"}

    cash_closure_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    store_id: Mapped[int] = mapped_column(ForeignKey("stores.stores.store_id"), nullable=False)
    closure_date: Mapped[date] = mapped_column(Date, nullable=False)
    expected_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    counted_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    difference: Mapped[Decimal] = mapped_column(Numeric(13, 2), nullable=False)
    closed_by_user_id: Mapped[int] = mapped_column(
        ForeignKey("identity.users.user_id"), nullable=False
    )
    closed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
