"""Sends email through the SMTP server that .env names, such as Mailpit."""

import os
import smtplib
from email.message import EmailMessage


def send_email(subject: str, text: str, html: str | None = None) -> None:
    """Sends one email with a plain-text body, and an HTML version when there is one."""
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = os.environ["EMAIL_FROM"]
    message["To"] = os.environ["EMAIL_TO"]
    message.set_content(text)
    if html is not None:
        message.add_alternative(html, subtype="html")
    host = os.environ["SMTP_HOST"]
    port = int(os.environ["SMTP_PORT"])
    with smtplib.SMTP(host, port, timeout=10) as server:
        server.send_message(message)
