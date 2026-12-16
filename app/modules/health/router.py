import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import SQLAlchemyError

from app.modules.health.dependencies import get_health_service
from app.modules.health.schemas.responses import HealthResponse
from app.modules.health.service.health_service import HealthService

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Salud"])


@router.get("/health", summary="Estado básico del servicio")
async def health() -> HealthResponse:
    return HealthResponse(status="ok")


@router.get("/ready", summary="Disponibilidad de la base de datos")
async def readiness(
    service: Annotated[HealthService, Depends(get_health_service)],
) -> HealthResponse:
    try:
        await service.readiness()
    except SQLAlchemyError as exc:
        logger.error("Database readiness check failed (%s)", type(exc).__name__)
        raise HTTPException(
            status_code=503,
            detail={"error": "database_unavailable", "message": "Base de datos no disponible."},
        ) from exc
    return HealthResponse(status="ready")
