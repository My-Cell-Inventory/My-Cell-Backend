from typing import Protocol


class EmailService(Protocol):
    async def send(self, recipient: str, subject: str, body: str) -> None: ...
