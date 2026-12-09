import asyncio
import json
import logging
from datetime import datetime, timezone

from redis.asyncio import Redis
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.auth import repository as auth_repository
from app.api.profile.service_email import send_email_change_otp
from app.core.otp import (
    OTP_EXPIRE_MINUTES,
    generate_otp,
    hash_otp,
    verify_otp,
)
from app.core.security import hash_password, verify_password
from app.models.user_model import User

logger = logging.getLogger(__name__)

OTP_TTL_SECONDS = OTP_EXPIRE_MINUTES * 60
RESEND_COOLDOWN_SECONDS = 60
MAX_OTP_ATTEMPTS = 5


class ProfileError(Exception):
    def __init__(self, status_code: int, code: str, message: str):
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message


def _pending_key(user_id) -> str:
    return f"email_change:{user_id}"


def _attempts_key(user_id) -> str:
    return f"email_change_attempts:{user_id}"


def _cooldown_key(user_id) -> str:
    return f"email_change_cooldown:{user_id}"


async def update_full_name(
    db: AsyncSession,
    user: User,
    full_name: str,
) -> User:
    user.full_name = full_name
    user.updated_by = user.id

    try:
        await db.commit()
    except Exception:
        await db.rollback()
        raise

    await db.refresh(user)
    return user


async def request_email_change(
    db: AsyncSession,
    redis: Redis,
    user: User,
    new_email: str,
) -> str:
    new_email = new_email.strip().lower()

    if new_email == user.email.strip().lower():
        raise ProfileError(
            400,
            "EMAIL_UNCHANGED",
            "Email baru sama dengan email saat ini",
        )

    if await auth_repository.get_user_by_email(db, new_email) is not None:
        raise ProfileError(
            409,
            "EMAIL_ALREADY_USED",
            "Email sudah digunakan",
        )

    allowed = await redis.set(
        _cooldown_key(user.id),
        "1",
        nx=True,
        ex=RESEND_COOLDOWN_SECONDS,
    )
    if not allowed:
        raise ProfileError(
            429,
            "TOO_MANY_REQUESTS",
            "Tunggu sebentar sebelum meminta OTP lagi",
        )

    otp = generate_otp()

    try:
        await redis.delete(_attempts_key(user.id))
        await redis.set(
            _pending_key(user.id),
            json.dumps(
                {"new_email": new_email, "otp_hash": hash_otp(otp)}
            ),
            ex=OTP_TTL_SECONDS,
        )
        await asyncio.to_thread(send_email_change_otp, new_email, otp)
    except Exception:
        logger.exception("Gagal mengirim OTP ganti email")
        await redis.delete(
            _pending_key(user.id),
            _cooldown_key(user.id),
        )
        raise ProfileError(
            500,
            "OTP_SEND_FAILED",
            "Gagal mengirim OTP. Coba lagi beberapa saat.",
        )

    return new_email


async def verify_email_change(
    db: AsyncSession,
    redis: Redis,
    user: User,
    otp: str,
) -> User:
    invalid = ProfileError(
        400,
        "OTP_INVALID",
        "OTP tidak valid atau sudah kedaluwarsa",
    )

    raw = await redis.get(_pending_key(user.id))
    if raw is None:
        raise invalid

    attempts = await redis.incr(_attempts_key(user.id))
    if attempts == 1:
        await redis.expire(_attempts_key(user.id), OTP_TTL_SECONDS)

    if attempts > MAX_OTP_ATTEMPTS:
        await redis.delete(_pending_key(user.id), _attempts_key(user.id))
        raise invalid

    data = json.loads(raw)

    if not verify_otp(otp, data["otp_hash"]):
        raise invalid

    new_email = data["new_email"]

    existing = await auth_repository.get_user_by_email(db, new_email)
    if existing is not None and existing.id != user.id:
        await redis.delete(_pending_key(user.id), _attempts_key(user.id))
        raise ProfileError(
            409,
            "EMAIL_ALREADY_USED",
            "Email sudah digunakan",
        )

    user.email = new_email
    user.email_verified_at = datetime.now(timezone.utc)
    user.updated_by = user.id

    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        await redis.delete(_pending_key(user.id), _attempts_key(user.id))
        raise ProfileError(
            409,
            "EMAIL_ALREADY_USED",
            "Email sudah digunakan",
        )
    except Exception:
        await db.rollback()
        raise

    await redis.delete(_pending_key(user.id), _attempts_key(user.id))
    await db.refresh(user)
    return user


async def change_password(
    db: AsyncSession,
    user: User,
    old_password: str,
    new_password: str,
) -> None:
    if user.password_hash is None:
        raise ProfileError(
            400,
            "PASSWORD_NOT_SET",
            "Akun ini masuk lewat Google dan belum memiliki password",
        )

    if not verify_password(old_password, user.password_hash):
        raise ProfileError(
            400,
            "INVALID_OLD_PASSWORD",
            "Password lama salah",
        )

    if verify_password(new_password, user.password_hash):
        raise ProfileError(
            400,
            "PASSWORD_UNCHANGED",
            "Password baru tidak boleh sama dengan password lama",
        )

    try:
        await auth_repository.update_user_password(
            db,
            user,
            hash_password(new_password),
        )
        user.updated_by = user.id
        await auth_repository.revoke_all_user_refresh_tokens(db, user.id)
        await db.commit()
    except Exception:
        await db.rollback()
        raise
