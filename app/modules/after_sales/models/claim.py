from datetime import datetime
from decimal import Decimal

from sqlalchemy import BigInteger, DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.models import Base


class Claim(Base):
    __tablename__ = "claims"
    __table_args__ = {"schema": "after_sales"}

    after_sales_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    claim_type: Mapped[str] = mapped_column(String(10), nullable=False)
    sale_number: Mapped[int] = mapped_column(ForeignKey("sales.sales.sale_number"), nullable=False)
    returned_product_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    returned_condition: Mapped[str | None] = mapped_column(String(10))
    delivered_product_id: Mapped[int | None] = mapped_column(BigInteger)
    delivered_unit_price: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    defect_description: Mapped[str | None] = mapped_column(Text)
    recorded_by_user_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
