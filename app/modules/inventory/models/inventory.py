from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import BigInteger, Date, DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.models import Base


class StockReceipt(Base):
    __tablename__ = "stock_receipts"
    __table_args__ = {"schema": "inventory"}

    receipt_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    receipt_type: Mapped[str] = mapped_column(String(10), nullable=False)
    supplier_id: Mapped[int | None] = mapped_column(BigInteger)
    store_id: Mapped[int] = mapped_column(ForeignKey("stores.stores.store_id"), nullable=False)
    document_number: Mapped[str | None] = mapped_column(String(40))
    document_date: Mapped[date | None] = mapped_column(Date)
    registered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    registered_by_user_id: Mapped[int] = mapped_column(
        ForeignKey("identity.users.user_id"), nullable=False
    )
    voided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    voided_by_user_id: Mapped[int | None] = mapped_column(BigInteger)
    void_reason: Mapped[str | None] = mapped_column(String)


class StockMovement(Base):
    __tablename__ = "stock_movements"
    __table_args__ = {"schema": "inventory"}

    movement_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("catalog.products.product_id"), nullable=False
    )
    store_id: Mapped[int] = mapped_column(ForeignKey("stores.stores.store_id"), nullable=False)
    movement_type: Mapped[str] = mapped_column(String(20), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    receipt_id: Mapped[int | None] = mapped_column(
        ForeignKey("inventory.stock_receipts.receipt_id")
    )
    sale_number: Mapped[int | None] = mapped_column(ForeignKey("sales.sales.sale_number"))
    after_sales_id: Mapped[int | None] = mapped_column(
        ForeignKey("after_sales.claims.after_sales_id")
    )
    damage_id: Mapped[int | None] = mapped_column(ForeignKey("stock_control.damages.damage_id"))
    physical_inventory_id: Mapped[int | None] = mapped_column(BigInteger)


class OperatingInventory(Base):
    __tablename__ = "operating_inventory"
    __table_args__ = {"schema": "inventory"}

    store_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    product_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    product_name: Mapped[str] = mapped_column(String(150), nullable=False)
    quantity_on_hand: Mapped[int] = mapped_column(Numeric, nullable=False)
    average_cost: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    inventory_value: Mapped[Decimal | None] = mapped_column(Numeric)
