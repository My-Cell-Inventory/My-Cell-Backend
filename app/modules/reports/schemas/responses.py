from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class DailyReportResponse(BaseModel):
    fecha: date
    store_id: int
    ventas: int
    unidades_vendidas: int
    total_ventas: Decimal
    ingresos_caja: Decimal
    egresos_caja: Decimal
