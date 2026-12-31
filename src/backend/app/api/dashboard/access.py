from fastapi import Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.auth.dependencies import get_current_user
from app.connections.session import get_db
from app.models.role_model import Role
from app.models.user_model import User


def require_dashboard_role(code: str):
    async def check_role(
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
    ) -> User:
        role = await db.scalar(
            select(Role).where(Role.id == current_user.role_id, Role.is_active.is_(True))
        )
        if role is None or role.code != code:
            raise HTTPException(403, "Anda tidak memiliki akses ke dashboard ini.")
        return current_user

    return check_role
