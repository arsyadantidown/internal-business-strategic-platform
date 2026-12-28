from typing import Literal

from fastapi import APIRouter, Depends, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.auth.permissions import require_permission
from app.api.partnership_export.usecase import (
    PartnershipExportUseCase,
    build_use_case,
)
from app.connections.session import get_db
from app.lib.partnership_export import XLSX_MEDIA_TYPE
from app.models.user_model import User

# Prefix sama dengan modul partnerships. Router ini WAJIB didaftarkan di
# main.py SEBELUM partnerships_router, supaya "/partnerships/export" tidak
# tertangkap oleh "GET /partnerships/{partnership_id}".
router = APIRouter(prefix="/partnerships", tags=["Partnerships"])


def get_partnership_export_use_case(
    db: AsyncSession = Depends(get_db),
) -> PartnershipExportUseCase:
    return build_use_case(db)


@router.get(
    "/export",
    summary="Export partnership ke Excel (.xlsx)",
    response_class=Response,
    responses={
        200: {
            "description": "File Excel berisi sheet Partnerships, Initiatives, dan Contract History.",
            "content": {XLSX_MEDIA_TYPE: {}},
        }
    },
)
async def export_partnerships(
    search: str | None = None,
    include_inactive: bool = False,
    completion_status: Literal["COMPLETE", "INCOMPLETE"] | None = None,
    current_user: User = Depends(require_permission("partnership.manage")),
    use_case: PartnershipExportUseCase = Depends(
        get_partnership_export_use_case
    ),
):
    content, filename = await use_case.export(
        actor_id=current_user.id,
        search=search,
        include_inactive=include_inactive,
        completion_status=completion_status,
    )

    return Response(
        content=content,
        media_type=XLSX_MEDIA_TYPE,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
