from datetime import date

from app.modules.stock_control.repository.damage_repository import DamageRepository
from app.modules.stock_control.schemas.responses import DamageResponse
from app.shared.security.context import UserContext
from app.shared.security.dependencies import resolve_store_scope


class DamageServiceImpl:
    def __init__(self, repository: DamageRepository) -> None:
        self.repository = repository

    async def list_damages(
        self,
        context: UserContext,
        requested_store_id: int | None,
        day: date | None,
    ) -> list[DamageResponse]:
        store_id = resolve_store_scope(context, requested_store_id)
        damages = await self.repository.list_by_store(store_id, day)
        return [
            DamageResponse(
                damage_id=item.damage_id,
                store_id=item.store_id,
                product_id=item.product_id,
                seller_id=item.seller_id,
                quantity=item.quantity,
                unit_cost=item.unit_cost,
                damage_date=item.damage_date,
                recorded_at=item.recorded_at,
            )
            for item in damages
        ]
