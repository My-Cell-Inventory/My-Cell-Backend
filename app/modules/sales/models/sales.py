from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    SmallInteger,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.models import Base


class PaymentMethod(Base):
    __tablename__ = "payment_methods"
    __table_args__ = {"schema": "sales"}

    payment_method_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    name: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)


class Sale(Base):
    __tablename__ = "sales"
    __table_args__ = {"schema": "sales"}

    sale_number: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    store_id: Mapped[int] = mapped_column(ForeignKey("stores.stores.store_id"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("identity.users.user_id"), nullable=False)
    seller_id: Mapped[int | None] = mapped_column(ForeignKey("stores.sellers.seller_id"))
    payment_method_id: Mapped[int] = mapped_column(
        ForeignKey("sales.payment_methods.payment_method_id"), nullable=False
    )
    sold_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    voided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class SaleLine(Base):
    __tablename__ = "sale_lines"
    __table_args__ = {"schema": "sales"}

    sale_number: Mapped[int] = mapped_column(
        ForeignKey("sales.sales.sale_number"), primary_key=True
    )
    product_id: Mapped[int] = mapped_column(
        ForeignKey("catalog.products.product_id"), primary_key=True
    )
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    unit_cost: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    warranty_expires_on: Mapped[date] = mapped_column(Date, nullable=False)
