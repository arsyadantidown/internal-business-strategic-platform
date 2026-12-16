from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.auth.permissions import require_permission
from app.api.partners.repository import PartnerRepository
from app.api.partners.usecase import PartnerUseCase
from app.api.projects.permissions import FINANCIAL_VIEW, has_permission
from app.connections.session import get_db
from app.core.responses import success_response
from app.models.user_model import User

router = APIRouter(prefix="/partners", tags=["Partners"])


def get_partner_use_case(
    db: AsyncSession = Depends(get_db),
) -> PartnerUseCase:
    return PartnerUseCase(PartnerRepository(db))


@router.get("")
async def get_partners(
    search: str | None = Query(default=None, max_length=200),
    include_inactive: bool = Query(default=False),
    current_user: User = Depends(
        require_permission("portfolio.view")
    ),
    db: AsyncSession = Depends(get_db),
    use_case: PartnerUseCase = Depends(get_partner_use_case),
):
    if include_inactive:
        await require_permission("portfolio.manage")(
            current_user=current_user,
            db=db,
        )

    data = await use_case.list_partners(
        search,
        include_inactive,
    )

    return success_response(
        message="Data partner berhasil diambil.",
        data=data,
    )

@router.get("/{partner_id}")
async def get_partner_detail(
    partner_id: UUID,
    current_user: User = Depends(
        require_permission("portfolio.view")
    ),
    db: AsyncSession = Depends(get_db),
    use_case: PartnerUseCase = Depends(get_partner_use_case),
):
    include_financial = await has_permission(
        db,
        current_user,
        FINANCIAL_VIEW,
    )

    data = await use_case.get_detail(
        partner_id,
        include_financial,
    )

    return success_response(
        message="Detail partner berhasil diambil.",
        data=data,
    )