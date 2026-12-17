from datetime import datetime
from decimal import Decimal

from sqlalchemy import BigInteger, Boolean, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.models import Base


class Category(Base):
    __tablename__ = "categories"
    __table_args__ = {"schema": "catalog"}

    category_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(String(60), nullable=False, unique=True)
    margin: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False)
    deleted_at: Mapped[datetime | None]


class Product(Base):
    __tablename__ = "products"
    __table_args__ = {"schema": "catalog"}

    product_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    category_id: Mapped[int | None] = mapped_column(ForeignKey("catalog.categories.category_id"))
    margin: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    sale_price: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    minimum_stock: Mapped[int] = mapped_column(Integer, nullable=False)
    warranty_days: Mapped[int] = mapped_column(Integer, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False)
    deleted_at: Mapped[datetime | None]


class ProductStoreCost(Base):
    __tablename__ = "product_store_costs"
    __table_args__ = {"schema": "catalog"}

    product_id: Mapped[int] = mapped_column(
        ForeignKey("catalog.products.product_id"), primary_key=True
    )
    store_id: Mapped[int] = mapped_column(ForeignKey("stores.stores.store_id"), primary_key=True)
    average_cost: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
