from datetime import date

from app.modules.after_sales.repository.claim_repository import ClaimRepository
from app.modules.after_sales.schemas.responses import ClaimResponse
from app.shared.security.context import UserContext
from app.shared.security.dependencies import resolve_store_scope


class ClaimsServiceImpl:
    def __init__(self, repository: ClaimRepository) -> None:
        self.repository = repository

    async def history(
        self, context: UserContext, requested_store_id: int | None, day: date
    ) -> list[ClaimResponse]:
        store_id = resolve_store_scope(context, requested_store_id)
        if store_id is None:
            return []
        claims = await self.repository.list_by_store_and_date(store_id, day)
        return [
            ClaimResponse(
                after_sales_id=item.after_sales_id,
                claim_type=item.claim_type,
                sale_number=item.sale_number,
                returned_product_id=item.returned_product_id,
                quantity=item.quantity,
                recorded_at=item.recorded_at,
            )
            for item in claims
        ]
