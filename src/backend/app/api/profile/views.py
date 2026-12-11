from fastapi import APIRouter, Depends, HTTPException, Response, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.auth.dependencies import get_current_user
from app.api.auth.schema import CurrentUserResponse
from app.api.auth.views import clear_refresh_cookie
from app.api.profile import usecase
from app.api.profile.schema import (
    ChangePasswordRequest,
    RequestEmailChangeRequest,
    UpdateProfileRequest,
    VerifyEmailChangeRequest,
)
from app.connections.redis import get_redis
from app.connections.session import get_db
from app.core.responses import success_response
from app.models.user_model import User

router = APIRouter(prefix="/auth", tags=["Profile"])


def to_http_error(exc: usecase.ProfileError) -> HTTPException:
    return HTTPException(
        status_code=exc.status_code,
        detail={"code": exc.code, "message": exc.message},
    )


def serialize_user(user: User) -> dict:
    return CurrentUserResponse(
        id=str(user.id),
        email=user.email,
        full_name=user.full_name,
        role_id=str(user.role_id) if user.role_id else None,
        is_active=user.is_active,
    ).model_dump()


@router.patch("/me", status_code=status.HTTP_200_OK)
async def update_me(
    payload: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    user = await usecase.update_full_name(
        db, current_user, payload.full_name
    )
    return success_response(
        message="Profil berhasil diperbarui",
        data=serialize_user(user),
    )


@router.post("/me/email/request-change", status_code=status.HTTP_200_OK)
async def request_email_change(
    payload: RequestEmailChangeRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
):
    try:
        new_email = await usecase.request_email_change(
            db, redis, current_user, str(payload.new_email)
        )
    except usecase.ProfileError as exc:
        raise to_http_error(exc) from exc

    return success_response(
        message="OTP berhasil dikirim ke email baru",
        data={"new_email": new_email},
    )


@router.post("/me/email/verify-change", status_code=status.HTTP_200_OK)
async def verify_email_change(
    payload: VerifyEmailChangeRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
):
    try:
        user = await usecase.verify_email_change(
            db, redis, current_user, payload.otp
        )
    except usecase.ProfileError as exc:
        raise to_http_error(exc) from exc

    return success_response(
        message="Email berhasil diperbarui",
        data=serialize_user(user),
    )


@router.post("/me/change-password", status_code=status.HTTP_200_OK)
async def change_password(
    payload: ChangePasswordRequest,
    response: Response,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        await usecase.change_password(
            db,
            current_user,
            payload.old_password,
            payload.new_password,
        )
    except usecase.ProfileError as exc:
        raise to_http_error(exc) from exc

    clear_refresh_cookie(response)

    return success_response(
        message="Password berhasil diubah. Silakan login kembali.",
        data=None,
    )
