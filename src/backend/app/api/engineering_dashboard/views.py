from fastapi import APIRouter, Depends, Query
from fastapi.encoders import jsonable_encoder
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dashboard.access import require_dashboard_role
from app.api.engineering_dashboard.usecase import EngineeringDashboardUseCase
from app.api.projects.permissions import FINANCIAL_VIEW, has_permission
from app.connections.session import get_db
from app.core.gcs import ObjectStorage, get_storage
from app.core.responses import success_response
from app.models.user_model import User

router = APIRouter(prefix="/engineering-dashboard", tags=["Engineering Dashboard"])


@router.get("")
async def get_engineering_dashboard(
    year: int | None = Query(default=None, ge=2000, le=2100),
    business_unit: str | None = Query(default=None, max_length=50),
    current_user: User = Depends(require_dashboard_role("ENGINEER_PROJECT_LEAD")),
    db: AsyncSession = Depends(get_db),
    storage: ObjectStorage = Depends(get_storage),
):
    """Industry excludes unclassified projects. ROI requires financial.view.

    Performance, utilization and comparisons are null until performance criteria,
    team capacity/allocation and a comparison period are defined. Zero is measured,
    and empty lists indicate no matching records.
    """
    show_money = await has_permission(db, current_user, FINANCIAL_VIEW)
    data = await EngineeringDashboardUseCase(db, show_money, storage).get(year, business_unit)
    return success_response(message="Engineering dashboard berhasil diambil.", data=jsonable_encoder(data))
