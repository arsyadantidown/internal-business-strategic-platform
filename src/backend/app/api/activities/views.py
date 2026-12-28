from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.activities.repository import ActivityRepository
from app.api.activities.usecase import ActivityUseCase
from app.api.auth.permissions import require_permission
from app.connections.session import get_db
from app.core.responses import success_response
from app.models.user_model import User

router = APIRouter(
    prefix="/activities",
    tags=["Activities"],
)

def get_activity_use_case(
    db: AsyncSession = Depends(get_db),
) -> ActivityUseCase:
    return ActivityUseCase(ActivityRepository(db))

@router.get("")
async def get_activities(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    action: Literal[
        "CREATED",
        "UPDATED",
        "DELETED",
        "EXPORTED",
        "IMPORTED",
    ] | None = None,
    entity_type: Literal[
        "PROJECT",
        "PARTNERSHIP",
    ] | None = None,
    current_user: User = Depends(
        require_permission("activity.view")
    ),
    use_case: ActivityUseCase = Depends(
        get_activity_use_case
    ),
):
    valid_combinations = {
        "CREATED": {"PROJECT", "PARTNERSHIP"},
        "UPDATED": {"PROJECT", "PARTNERSHIP"},
        "DELETED": {"PROJECT", "PARTNERSHIP"},
        "EXPORTED": {"PARTNERSHIP"},
        "IMPORTED": {"PROJECT"},
    }

    if (
        action
        and entity_type
        and entity_type not in valid_combinations[action]
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=(
                f"Action {action} tidak berlaku untuk "
                f"entity type {entity_type}"
            ),
        )

    data = await use_case.list_activities(
        page=page,
        page_size=page_size,
        action=action,
        entity_type=entity_type,
    )

    return success_response(
        message="Data activities berhasil diambil.",
        data=data,
    )
