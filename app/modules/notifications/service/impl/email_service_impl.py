import logging
from email.message import EmailMessage

import aiosmtplib
from aiosmtplib.errors import SMTPException

from app.config.settings import Settings
from app.modules.notifications.exceptions import EmailDeliveryError

logger = logging.getLogger(__name__)


class SMTPEmailService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def send(self, recipient: str, subject: str, body: str) -> None:
        username = self.settings.mail_username.strip()
        password = self.settings.mail_app_password.get_secret_value().replace(" ", "")
        if not username or not password:
            raise EmailDeliveryError("Credenciales SMTP no configuradas")

        message = EmailMessage()
        message["From"] = f"My Cell | Inventario <{username}>"
        message["To"] = recipient
        message["Subject"] = subject
        message.set_content(body)

        try:
            await aiosmtplib.send(
                message,
                hostname=self.settings.smtp_host,
                port=self.settings.smtp_port,
                username=username,
                password=password,
                start_tls=True,
                timeout=15,
            )
        except (SMTPException, OSError, TimeoutError) as error:
            logger.exception("SMTP delivery failed")
            raise EmailDeliveryError() from error
