from fastapi import APIRouter, Depends, Query
from fastapi.encoders import jsonable_encoder
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.commercial_dashboard.access import MONEY_ROLES, require_commercial_dashboard_role
from app.api.commercial_dashboard.usecase import CommercialDashboardUseCase
from app.connections.session import get_db
from app.core.responses import success_response

router = APIRouter(prefix="/commercial-dashboard", tags=["Commercial Dashboard"])


@router.get("")
async def get_commercial_dashboard(
    year: int | None = Query(default=None, ge=2000, le=2100, description="Filter tahun project"),
    business_unit: str | None = Query(default=None, max_length=50, description="Kode business unit, mis. ITMS"),
    role_code: str = Depends(require_commercial_dashboard_role),
    db: AsyncSession = Depends(get_db),
):
    show_money = role_code in MONEY_ROLES
    data = await CommercialDashboardUseCase(db, show_money).get(year, business_unit)
    return success_response(message="Commercial dashboard berhasil diambil.", data=jsonable_encoder(data))
