from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.auth.permissions import require_permission
from app.api.partnerships.repository import PartnershipRepository
from app.api.partnerships.usecase import PartnershipUseCase
from app.connections.session import get_db
from app.core.responses import success_response
from app.models.user_model import User
from app.api.partnerships.schema import (
    PartnershipCreateRequest,
    PartnershipUpdateRequest,
)

router = APIRouter(prefix="/partnerships", tags=["Partnerships"])

def get_partnership_use_case(
    db: AsyncSession = Depends(get_db),
) -> PartnershipUseCase:
    return PartnershipUseCase(PartnershipRepository(db))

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
        },
    )

@router.get("")
async def get_partnerships(
    search: str | None = None,
    include_inactive: bool = False,
    current_user: User = Depends(
        require_permission("partnership.view")
    ),
    use_case: PartnershipUseCase = Depends(
        get_partnership_use_case
    ),
):
    data = await use_case.list_partnerships(
        search=search,
        include_inactive=include_inactive,
    )

    return success_response(
        message="Data partnership berhasil diambil.",
        data=[
            {
                "id": str(item.id),
                "partner_id": str(item.partner_id),
                "company_brand": item.company_brand,
                "company_legal_name": item.company_legal_name,
                "partner_type": (
                    item.partner_type.partner_type_name
                    if item.partner_type
                    else None
                ),
                "city": item.city,
                "country": item.country,
                "register_status": item.register_status,
                "is_active": (
                    item.partner.is_active
                    if item.partner
                    else False
                ),
            }
            for item in data
        ],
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
    item = await use_case.get_detail(partnership_id)

    return success_response(
        message="Detail partnership berhasil diambil.",
        data={
            "id": str(item.id),
            "partner_id": str(item.partner_id),
            "partner": {
                "id": str(item.partner.id),
                "partner_name": item.partner.partner_name,
                "is_active": item.partner.is_active,
            },
            "partner_type": {
                "id": str(item.partner_type.id),
                "code": item.partner_type.partner_type_code,
                "name": item.partner_type.partner_type_name,
            },
            "company_brand": item.company_brand,
            "company_legal_name": item.company_legal_name,
            "city": item.city,
            "country": item.country,
            "website": item.website,
            "folder_link": item.folder_link,
            "register_status": item.register_status,
            "business_description": item.business_description,
            "core_solution_category": item.core_solution_category,
            "partner_label": item.partner_label,
            "product": item.product,
            "contacts": [
                {
                    "id": str(contact.id),
                    "contact_type": contact.contact_type,
                    "name": contact.name,
                    "honorific": contact.honorific,
                    "position": contact.position,
                    "phone_number": contact.phone_number,
                    "email": contact.email,
                }
                for contact in item.contacts
            ],
            "contract_periods": [
                {
                    "id": str(period.id),
                    "previous_period_id": (
                        str(period.previous_period_id)
                        if period.previous_period_id else None
                    ),
                    "start_date": period.start_date.isoformat(),
                    "end_date": period.end_date.isoformat(),
                    "contract_type": period.contract_type,
                    "exclusivity_status": period.exclusivity_status,
                }
                for period in item.contract_periods
            ],
            "agreements": [
                {
                    "id": str(agreement.id),
                    "previous_agreement_id": (
                        str(agreement.previous_agreement_id)
                        if agreement.previous_agreement_id else None
                    ),
                    "agreement_type": agreement.agreement_type,
                    "status": agreement.status,
                    "start_date": (
                        agreement.start_date.isoformat()
                        if agreement.start_date else None
                    ),
                    "end_date": (
                        agreement.end_date.isoformat()
                        if agreement.end_date else None
                    ),
                    "file_url": agreement.file_url,
                }
                for agreement in item.agreements
            ],
            "documents": [
                {
                    "id": str(document.id),
                    "file_name": document.file_name,
                    "file_url": document.file_url,
                    "mime_type": document.mime_type,
                    "file_size": document.file_size,
                    "notes": document.notes,
                    "uploaded_at": (
                        document.uploaded_at.isoformat()
                        if document.uploaded_at else None
                    ),
                    "uploaded_by": (
                        str(document.uploaded_by)
                        if document.uploaded_by else None
                    ),
                }
                for document in item.documents
            ],
            "initiatives": [
                {
                    "id": str(initiative.id),
                    "project_id": (
                        str(initiative.project_id)
                        if initiative.project_id else None
                    ),
                    "product_id": (
                        str(initiative.product_id)
                        if initiative.product_id else None
                    ),
                    "end_user_id": (
                        str(initiative.end_user_id)
                        if initiative.end_user_id else None
                    ),
                    "contract_lead": initiative.contract_lead,
                }
                for initiative in item.initiatives
            ],
            "created_at": item.created_at.isoformat(),
            "updated_at": item.updated_at.isoformat(),
            "created_by": (
                str(item.created_by) if item.created_by else None
            ),
            "updated_by": (
                str(item.updated_by) if item.updated_by else None
            ),
        },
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
