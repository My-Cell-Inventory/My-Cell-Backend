from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class CashSummaryResponse(BaseModel):
    fecha: date
    store_id: int
    ingresos: Decimal
    egresos: Decimal
    saldo_esperado: Decimal
