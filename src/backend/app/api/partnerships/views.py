from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, File, Query, UploadFile
from app.api.partnerships.agreement_file_usecase import (
    PartnershipDocumentFileUseCase,
)
from app.core.gcs import ObjectStorage, get_storage
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.auth.permissions import require_permission
from app.api.partnerships.repository import PartnershipRepository
from app.api.partnerships.usecase import PartnershipUseCase
from app.connections.session import get_db
from app.core.responses import success_response
from app.models.user_model import User
from app.api.partnerships.schema import (
    PartnershipCreateRequest,
    PartnershipDetailResponse,
    PartnershipUpdateRequest,
    PartnershipKPIResponse,
)

router = APIRouter(prefix="/partnerships", tags=["Partnerships"])

def get_partnership_use_case(
    db: AsyncSession = Depends(get_db),
) -> PartnershipUseCase:
    return PartnershipUseCase(PartnershipRepository(db))

def get_document_file_use_case(
    db: AsyncSession = Depends(get_db),
    storage: ObjectStorage = Depends(get_storage),
) -> PartnershipDocumentFileUseCase:
    return PartnershipDocumentFileUseCase(
        PartnershipRepository(db),
        storage,
    )

@router.get("/categories")
async def get_partnership_categories(
    current_user: User = Depends(
        require_permission("partnership.view")
    ),
    use_case: PartnershipUseCase = Depends(
        get_partnership_use_case
    ),
):
    categories = await use_case.list_categories()

    return success_response(
        message="Data partnership categories berhasil diambil.",
        data=[
            {
                "id": str(category.id),
                "code": category.partner_category_code,
                "name": category.partner_category_name,
                "description": category.partner_category_description,
                "partner_types": [
                    {
                        "id": str(partner_type.id),
                        "code": partner_type.partner_type_code,
                        "name": partner_type.partner_type_name,
                        "description": partner_type.partner_type_description,
                    }
                    for partner_type in partner_types
                ],
            }
            for category, partner_types in categories
        ],
    )

@router.get("/kpi", response_model=None)
async def get_partnership_kpi(
    current_user: User = Depends(
        require_permission("partnership.view")
    ),
    use_case: PartnershipUseCase = Depends(
        get_partnership_use_case
    ),
):
    data = await use_case.get_kpi()

    return success_response(
        message="Data partnership KPI berhasil diambil.",
        data=PartnershipKPIResponse(**data).model_dump(),
    )

@router.post("")
async def create_partnership(
    payload: PartnershipCreateRequest,
    current_user: User = Depends(
        require_permission("partnership.manage")
    ),
    use_case: PartnershipUseCase = Depends(
        get_partnership_use_case
    ),
):
    data = await use_case.create(
        payload,
        current_user.id,
    )

    return success_response(
        message="Partnership berhasil dibuat.",
        data={
            "id": str(data.id),
            "partner_id": str(data.partner_id),
            "company_brand": data.company_brand,
            "company_legal_name": data.company_legal_name,
            "documents": [
                {
                    "id": str(document.id),
                    "document_type": document.document_type,
                }
                for document in data.documents
            ],
        },
    )

@router.get("")
async def get_partnerships(
    search: str | None = None,
    include_inactive: bool = False,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    completion_status: Literal["COMPLETE", "INCOMPLETE"] | None = None,
    current_user: User = Depends(
        require_permission("partnership.view")
    ),
    use_case: PartnershipUseCase = Depends(
        get_partnership_use_case
    ),
):
    result = await use_case.list_partnerships(
        search=search,
        include_inactive=include_inactive,
        page=page,
        page_size=page_size,
        completion_status=completion_status,
    )

    return success_response(
        message="Data partnership berhasil diambil.",
        data={
            "items": [
                {
                    "id": str(item["partnership"].id),
                    "partner_id": str(item["partnership"].partner_id),
                    "company_brand": item["partnership"].company_brand,
                    "company_legal_name": item["partnership"].company_legal_name,
                    "partner_type": (
                        item["partnership"].partner_type.partner_type_name
                        if item["partnership"].partner_type
                        else None
                    ),
                    "city": item["partnership"].city,
                    "country": item["partnership"].country,
                    "register_status": item["partnership"].register_status,
                    "created_by": (
                        item["partnership"].created_by_user.full_name
                        if item["partnership"].created_by_user
                        else None
                    ),
                    "updated_by": (
                        item["partnership"].updated_by_user.full_name
                        if item["partnership"].updated_by_user
                        else None
                    ),
                    "is_active": (
                        item["partnership"].partner.is_active
                        if item["partnership"].partner
                        else False
                    ),
                    "created_at": (
                        item["partnership"].created_at.isoformat()
                        if item["partnership"].created_at
                        else None
                    ),
                    "updated_at": (
                        item["partnership"].updated_at.isoformat()
                        if item["partnership"].updated_at
                        else None
                    ),
                    "completion_status": item["completion_status"],
                }
                for item in result["items"]
            ],
            "pagination": result["pagination"],
        },
    )

@router.post("/{partnership_id}/documents/{document_id}/file")
async def upload_document_file(
    partnership_id: UUID,
    document_id: UUID,
    file: UploadFile = File(...),
    current_user: User = Depends(
        require_permission("partnership.manage")
    ),
    use_case: PartnershipDocumentFileUseCase = Depends(
        get_document_file_use_case
    ),
):
    data = await use_case.upload(
        partnership_id,
        document_id,
        fileobj=file.file,
        filename=file.filename,
        declared_type=file.content_type,
    )

    return success_response(
        message="File Document berhasil diunggah.",
        data=data,
    )

@router.get("/{partnership_id}/documents/{document_id}/download")
async def download_document_file(
    partnership_id: UUID,
    document_id: UUID,
    current_user: User = Depends(
        require_permission("partnership.view")
    ),
    use_case: PartnershipDocumentFileUseCase = Depends(
        get_document_file_use_case
    ),
):
    data = await use_case.download_link(
        partnership_id,
        document_id,
    )

    return success_response(
        message="Link download Document berhasil dibuat.",
        data=data,
    )

@router.delete("/{partnership_id}/documents/{document_id}")
async def delete_partnership_document(
    partnership_id: UUID,
    document_id: UUID,
    current_user: User = Depends(
        require_permission("partnership.manage")
    ),
    use_case: PartnershipDocumentFileUseCase = Depends(
        get_document_file_use_case
    ),
):
    data = await use_case.delete_document(
        partnership_id,
        document_id,
    )

    return success_response(
        message=data["message"],
        data=None,
    )

@router.get("/{partnership_id}")
async def get_partnership_detail(
    partnership_id: UUID,
    current_user: User = Depends(
        require_permission("partnership.view")
    ),
    use_case: PartnershipUseCase = Depends(
        get_partnership_use_case
    ),
):
    data = await use_case.get_detail(partnership_id)

    return success_response(
        message="Detail partnership berhasil diambil.",
        data=data.model_dump(mode="json"),
    )

@router.delete("/{partnership_id}")
async def delete_partnership(
    partnership_id: UUID,
    current_user: User = Depends(
        require_permission("partnership.manage")
    ),
    use_case: PartnershipUseCase = Depends(
        get_partnership_use_case
    ),
):
    data = await use_case.delete(
        partnership_id,
        current_user.id,
    )

    return success_response(
        message="Partnership berhasil dihapus.",
        data={
            "id": str(data.id),
            "partner_id": str(data.partner_id),
            "company_brand": data.company_brand,
        },
    )

@router.patch("/{partnership_id}")
async def update_partnership(
    partnership_id: UUID,
    payload: PartnershipUpdateRequest,
    current_user: User = Depends(
        require_permission("partnership.manage")
    ),
    use_case: PartnershipUseCase = Depends(
        get_partnership_use_case
    ),
):
    data = await use_case.update(
        partnership_id,
        payload,
        current_user.id,
    )

    return success_response(
        message="Partnership berhasil diperbarui.",
        data={
            "id": str(data.id),
            "partner_id": str(data.partner_id),
            "company_brand": data.company_brand,
            "company_legal_name": data.company_legal_name,
        },
    )