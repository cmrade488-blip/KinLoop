"""Email delivery: a console/log backend for dev and a stub SMTP backend behind config.

Decision (milestone 1): no third-party email vendor. The console backend is the dev
delivery channel and logs the message at DEBUG level *only outside production*; in
production it refuses to send rather than silently dropping verification codes.
"""

import asyncio
import logging
import smtplib
from dataclasses import dataclass
from email.message import EmailMessage as MimeMessage
from typing import Protocol

from app.core.config import Settings

log = logging.getLogger("kinloop.email")


class EmailDeliveryError(RuntimeError):
    """The configured email backend cannot deliver this message."""


@dataclass(frozen=True)
class OutgoingEmail:
    to: str
    subject: str
    body: str


class EmailSender(Protocol):
    async def send(self, message: OutgoingEmail) -> None: ...


class ConsoleEmailSender:
    """Dev backend: prints the message to the debug log instead of sending it."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def send(self, message: OutgoingEmail) -> None:
        if self._settings.is_prod:
            raise EmailDeliveryError(
                "EMAIL_BACKEND=console cannot deliver in production; set EMAIL_BACKEND=smtp"
            )
        # This is the dev OTP delivery channel: the code reaches the developer through
        # the log at DEBUG level only. Production never reaches this branch.
        log.debug(
            "dev email (not sent)",
            extra={"to": message.to, "subject": message.subject, "body": message.body},
        )


class SmtpEmailSender:
    """SMTP backend behind EMAIL_BACKEND=smtp. Runs the blocking socket work off-loop."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def send(self, message: OutgoingEmail) -> None:
        await asyncio.to_thread(self._send_sync, message)

    def _send_sync(self, message: OutgoingEmail) -> None:
        settings = self._settings
        if not settings.smtp_host:
            raise EmailDeliveryError("EMAIL_BACKEND=smtp requires SMTP_HOST to be set")
        mime = MimeMessage()
        mime["From"] = settings.smtp_from
        mime["To"] = message.to
        mime["Subject"] = message.subject
        mime.set_content(message.body)
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=10) as smtp:
            if settings.smtp_starttls:
                smtp.starttls()
            if settings.smtp_username:
                smtp.login(settings.smtp_username, settings.smtp_password)
            smtp.send_message(mime)


def build_email_sender(settings: Settings) -> EmailSender:
    """Factory for the configured backend (console in dev, smtp when configured)."""
    if settings.email_backend == "smtp":
        return SmtpEmailSender(settings)
    if settings.email_backend == "console":
        return ConsoleEmailSender(settings)
    raise EmailDeliveryError(f"unknown EMAIL_BACKEND: {settings.email_backend!r}")
