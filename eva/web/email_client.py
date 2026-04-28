"""Email automation — send emails via SMTP."""

from __future__ import annotations

import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

logger = logging.getLogger(__name__)


class EmailClient:
    """Simple email client for sending emails."""

    def __init__(
        self,
        address: str,
        password: str,
        smtp_server: str = "smtp.gmail.com",
        smtp_port: int = 587,
    ) -> None:
        self.address = address
        self.password = password
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port

    def send(
        self,
        to: str,
        subject: str,
        body: str,
        html: bool = False,
    ) -> str:
        """Send an email."""
        if not self.address or not self.password:
            return "Email is not configured. Set EVA_WEB_EMAIL_ADDRESS and EVA_WEB_EMAIL_PASSWORD."

        try:
            msg = MIMEMultipart("alternative")
            msg["From"] = self.address
            msg["To"] = to
            msg["Subject"] = subject

            content_type = "html" if html else "plain"
            msg.attach(MIMEText(body, content_type))

            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.ehlo()
                server.starttls()
                server.ehlo()
                server.login(self.address, self.password)
                server.send_message(msg)

            logger.info("Email sent to %s: %s", to, subject)
            return f"Email sent to {to}: {subject}"
        except smtplib.SMTPAuthenticationError:
            return "Email authentication failed. Check your credentials."
        except Exception as e:
            logger.exception("Failed to send email")
            return f"Failed to send email: {e}"

    def is_configured(self) -> bool:
        """Check if email is properly configured."""
        return bool(self.address and self.password)
