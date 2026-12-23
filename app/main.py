from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config.settings import get_settings
from app.modules.after_sales.router import router as after_sales_router
from app.modules.audit.router import router as audit_router
from app.modules.auth.router import router as auth_router
from app.modules.cash.router import router as cash_router
from app.modules.catalog.router import router as catalog_router
from app.modules.health.router import router as health_router
from app.modules.inventory.router import router as inventory_router
from app.modules.notifications.router import router as notifications_router
from app.modules.reports.router import router as reports_router
from app.modules.sales.router import router as sales_router
from app.modules.stock_control.router import router as stock_control_router
from app.modules.stores.router import router as stores_router
from app.modules.users.router import router as users_router
from app.shared.database import dispose_engine


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    yield
    await dispose_engine()


def create_app() -> FastAPI:
    settings = get_settings()
    application = FastAPI(
        title="MY CELL Backend",
        description="API del sistema de inventario y operación MY CELL.",
        version="0.1.0",
        lifespan=lifespan,
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    for router in (
        health_router,
        auth_router,
        after_sales_router,
        audit_router,
        cash_router,
        catalog_router,
        inventory_router,
        notifications_router,
        reports_router,
        sales_router,
        stock_control_router,
        stores_router,
        users_router,
    ):
        application.include_router(router)

    return application


app = create_app()
