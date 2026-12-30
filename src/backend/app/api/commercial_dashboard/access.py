"""Akses dashboard Commercial ditentukan oleh ROLE user (bukan permission)."""

from fastapi import Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.auth.dependencies import get_current_user
from app.connections.session import get_db
from app.models.role_model import Role
from app.models.user_model import User

SUPER_ADMIN = "SUPER_ADMIN"
COMMERCIAL_ROLE = "COMMERCIAL_PARTNERSHIP_OFFICER"

# Role yang boleh membuka dashboard Commercial, dan role yang boleh melihat angka uangnya.
ALLOWED_ROLES = {SUPER_ADMIN, COMMERCIAL_ROLE}
MONEY_ROLES = {SUPER_ADMIN, COMMERCIAL_ROLE}


async def get_role_code(db: AsyncSession, user: User) -> str | None:
    if user.role_id is None:
        return None
    return (await db.execute(select(Role.code).where(Role.id == user.role_id))).scalar_one_or_none()


async def require_commercial_dashboard_role(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> str:
    role_code = await get_role_code(db, current_user)
    if role_code not in ALLOWED_ROLES:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Anda tidak memiliki izin untuk melihat dashboard ini.",
        )
    return role_code
