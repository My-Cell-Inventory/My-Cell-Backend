from typing import Protocol


class HealthService(Protocol):
    async def readiness(self) -> None: ...
