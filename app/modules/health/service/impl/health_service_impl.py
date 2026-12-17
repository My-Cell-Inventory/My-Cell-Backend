from app.modules.health.repository.health_repository import HealthRepository


class HealthServiceImpl:
    def __init__(self, repository: HealthRepository) -> None:
        self.repository = repository

    async def readiness(self) -> None:
        await self.repository.check_database()
