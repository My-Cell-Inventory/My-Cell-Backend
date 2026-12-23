from types import SimpleNamespace

import pytest
from aiosmtplib.errors import SMTPException

from app.config.settings import Settings
from app.modules.notifications.exceptions import EmailDeliveryError
from app.modules.notifications.service.impl.email_service_impl import SMTPEmailService


def test_smtp_settings_load_from_environment(monkeypatch) -> None:
    monkeypatch.setenv("MYCELL_ENV", "test")
    monkeypatch.setenv("JWT_SECRET", "test-only-secret-that-is-long-enough-123456")
    monkeypatch.setenv("MAIL_USERNAME", "system@example.test")
    monkeypatch.setenv("MAIL_APP_PASSWORD", "abcd efgh ijkl mnop")

    settings = Settings(_env_file=None)

    assert settings.mail_username == "system@example.test"
    assert settings.mail_app_password.get_secret_value() == "abcd efgh ijkl mnop"


@pytest.mark.asyncio
async def test_smtp_service_uses_configured_sender_and_credentials(monkeypatch) -> None:
    sent = {}

    async def fake_send(message, **kwargs):
        sent["message"] = message
        sent["kwargs"] = kwargs

    monkeypatch.setattr(
        "app.modules.notifications.service.impl.email_service_impl.aiosmtplib.send",
        fake_send,
    )
    settings = SimpleNamespace(
        smtp_host="smtp.gmail.com",
        smtp_port=587,
        mail_username="system@example.test",
        mail_app_password=SimpleNamespace(get_secret_value=lambda: "abcd efgh ijkl mnop"),
    )

    await SMTPEmailService(settings).send(
        "destino@example.test",
        "Prueba",
        "Contenido",
    )

    assert sent["message"]["From"] == (
        "My Cell | Inventario <system@example.test>"
    )
    assert sent["message"]["To"] == "destino@example.test"
    assert sent["kwargs"]["username"] == "system@example.test"
    assert sent["kwargs"]["password"] == "abcdefghijklmnop"
    assert sent["kwargs"]["start_tls"] is True


@pytest.mark.asyncio
async def test_smtp_service_rejects_missing_credentials() -> None:
    settings = SimpleNamespace(
        smtp_host="smtp.gmail.com",
        smtp_port=587,
        mail_username="",
        mail_app_password=SimpleNamespace(get_secret_value=lambda: ""),
    )

    with pytest.raises(EmailDeliveryError):
        await SMTPEmailService(settings).send(
            "destino@example.test",
            "Prueba",
            "Contenido",
        )


@pytest.mark.asyncio
async def test_smtp_service_maps_gmail_failures(monkeypatch) -> None:
    async def fake_send(message, **kwargs):
        raise SMTPException("SMTP rejected the message")

    monkeypatch.setattr(
        "app.modules.notifications.service.impl.email_service_impl.aiosmtplib.send",
        fake_send,
    )
    settings = SimpleNamespace(
        smtp_host="smtp.gmail.com",
        smtp_port=587,
        mail_username="system@example.test",
        mail_app_password=SimpleNamespace(get_secret_value=lambda: "abcdefghijklmnop"),
    )

    with pytest.raises(EmailDeliveryError):
        await SMTPEmailService(settings).send(
            "destino@example.test",
            "Prueba",
            "Contenido",
        )
