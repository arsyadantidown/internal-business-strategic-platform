from fastapi import APIRouter, Depends, Query
from fastapi.encoders import jsonable_encoder
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.commercial_dashboard.usecase import CommercialDashboardUseCase
from app.api.dashboard.access import require_dashboard_role
from app.api.projects.permissions import FINANCIAL_VIEW, has_permission
from app.connections.session import get_db
from app.core.responses import success_response
from app.models.user_model import User

router = APIRouter(prefix="/commercial-dashboard", tags=["Commercial Dashboard"])


@router.get("")
async def get_commercial_dashboard(
    year: int | None = Query(default=None, ge=2000, le=2100, description="Filter tahun project"),
    business_unit: str | None = Query(default=None, max_length=50, description="Kode business unit, mis. ITMS"),
    current_user: User = Depends(require_dashboard_role("COMMERCIAL_PARTNERSHIP_OFFICER")),
    db: AsyncSession = Depends(get_db),
):
    show_money = await has_permission(db, current_user, FINANCIAL_VIEW)
    data = await CommercialDashboardUseCase(db, show_money).get(year, business_unit)
    return success_response(message="Commercial dashboard berhasil diambil.", data=jsonable_encoder(data))
