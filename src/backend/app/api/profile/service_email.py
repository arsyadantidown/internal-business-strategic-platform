import smtplib
from email.message import EmailMessage

from app.core.otp import OTP_EXPIRE_MINUTES
from app.settings import settings


def send_email_change_otp(to_email: str, otp: str) -> None:
    message = EmailMessage()
    message["Subject"] = (
        "Verifikasi Email Baru - Internal Business Strategic Platform"
    )
    message["From"] = settings.SMTP_FROM_EMAIL
    message["To"] = to_email
    message.set_content(
        f"""Halo,

Kode OTP untuk mengganti email akun kamu adalah: {otp}

Kode ini berlaku selama {OTP_EXPIRE_MINUTES} menit.
Jangan bagikan kode ini kepada siapa pun.

Jika kamu tidak merasa meminta penggantian email, abaikan email ini.
"""
    )

    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
        server.starttls()
        server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
        server.send_message(message)
