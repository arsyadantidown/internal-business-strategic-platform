from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from app.api.partnerships.repository import PartnershipRepository
from app.api.partnerships.schema import (
    PartnershipCreateRequest,
    PartnershipUpdateRequest,
)
from app.models.partnership_model import Partnership
from app.models.partnership_contact_model import PartnershipContact
from app.models.partnership_contract_period_model import (
    PartnershipContractPeriod,
)
from app.models.partnership_agreement_model import PartnershipAgreement
from app.models.partnership_document_model import PartnershipDocument
from app.models.partnership_initiative_model import PartnershipInitiative

ALLOWED_PARTNER_TYPES_BY_CATEGORY = {
    "PRODUCT_PARTNER": {
        "TECHNOLOGY_PARTNER",
        "RND_PARTNER",
    },
    "CHANNEL_PARTNER": {
        "REFERRAL_PARTNER",
        "RESELLER_PARTNER",
        "TECHNOLOGY_DISTRIBUTOR",
    },
    "SERVICE_PARTNER": {
        "IMPLEMENTATION_PARTNER",
        "SOLUTION_PARTNER",
        "CONSULTING_PARTNER",
    },
    "MARKETING_PARTNER": {
        "EDUCATION_TALENT_PARTNER",
        "COMMUNITY_INDUSTRY_ASSOCIATION_PARTNER",
    },
}

class PartnershipUseCase:
    def __init__(self, repository: PartnershipRepository):
        self.repository = repository

    async def _get_or_404(self, partnership_id: UUID):
        partnership = await self.repository.get_by_id(partnership_id)

        if partnership is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Partnership tidak ditemukan",
            )

        return partnership

    async def _ensure_unique_legal_name(
        self,
        company_legal_name: str,
        exclude_id: UUID | None = None,
    ):
        existing = await self.repository.get_by_legal_name(
            company_legal_name
        )

        if existing and existing.id != exclude_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Company Legal Name sudah terdaftar",
            )

    async def _validate_partner_type(self, partner_type_id: UUID):
        result = await self.repository.get_partner_type(
            partner_type_id
        )

        if result is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Partner Type tidak ditemukan atau tidak aktif",
            )

        partner_type, partner_category = result

        allowed_types = ALLOWED_PARTNER_TYPES_BY_CATEGORY.get(
            partner_category.partner_category_code
        )

        if (
            allowed_types is None
            or partner_type.partner_type_code not in allowed_types
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Partner Type tidak termasuk konfigurasi resmi",
            )

        return partner_type

    def _validate_conditional_fields(self, partner_type, data):
        partner_type_code = partner_type.partner_type_code

        allowed_fields = {
            "TECHNOLOGY_PARTNER": {
                "business_description",
                "core_solution_category",
                "partner_label",
            },
            "IMPLEMENTATION_PARTNER": {
                "business_description",
                "core_solution_category",
            },
            "TECHNOLOGY_DISTRIBUTOR": {
                "product",
            },
            "RND_PARTNER": {
                "business_description",
            },
            "REFERRAL_PARTNER": {
                "business_description",
            },
            "RESELLER_PARTNER": {
                "business_description",
            },
            "SOLUTION_PARTNER": {
                "business_description",
            },
            "CONSULTING_PARTNER": {
                "business_description",
            },
            "EDUCATION_TALENT_PARTNER": {
                "business_description",
            },
            "COMMUNITY_INDUSTRY_ASSOCIATION_PARTNER": {
                "business_description",
            },
        }

        allowed = allowed_fields.get(partner_type_code)

        if allowed is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Konfigurasi Partner Type tidak valid",
            )

        conditional_fields = {
            "business_description",
            "core_solution_category",
            "partner_label",
            "product",
        }

        for field in conditional_fields - allowed:
            if getattr(data, field, None) is not None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=(
                        f"Field '{field}' tidak berlaku untuk "
                        f"Partner Type {partner_type.partner_type_name}"
                    ),
                )

        if (
            getattr(data, "initiatives", None)
            and partner_type_code not in {
                "RESELLER_PARTNER",
                "IMPLEMENTATION_PARTNER",
            }
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    "Initiatives hanya berlaku untuk Reseller Partner "
                    "dan Implementation Partner"
                ),
            )

    async def _validate_related_data(self, data):
        # Initial Partnership hanya boleh memiliki satu periode NEW.
        if len(data.contract_periods) > 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Partnership baru hanya boleh memiliki satu Contract Period awal",
            )

        for period in data.contract_periods:
            if period.contract_type != "NEW":
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Contract Period awal harus bertipe NEW",
                )

        # Agreement baru tidak boleh menunjuk agreement sebelumnya.
        for agreement in data.agreements:
            if agreement.previous_agreement_id is not None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Agreement awal tidak boleh memiliki previous_agreement_id",
                )

        # Validasi Initiative.
        for initiative in data.initiatives:
            if not await self.repository.project_exists(
                initiative.project_id
            ):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Project pada Initiative tidak ditemukan",
                )

            customer = await self.repository.get_customer_for_project(
                initiative.end_user_id,
                initiative.project_id,
            )

            if customer is None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="End User tidak terdaftar pada Project yang dipilih",
                )

            if initiative.product_id is not None:
                if not await self.repository.product_exists(
                    initiative.product_id
                ):
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Product pada Initiative tidak ditemukan",
                    )

    async def list_categories(self):
        return await self.repository.get_categories_with_types()

    async def list_partnerships(
        self,
        search: str | None = None,
        include_inactive: bool = False,
    ):
        return await self.repository.get_all(
            search=search,
            include_inactive=include_inactive,
        )

    async def get_detail(self, partnership_id: UUID):
        return await self._get_or_404(partnership_id)

    async def update(
        self,
        partnership_id: UUID,
        data: PartnershipUpdateRequest,
        current_user_id: UUID,
    ):
        partnership = await self._get_or_404(partnership_id)

        update_data = data.model_dump(exclude_unset=True)

        if not update_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Tidak ada data yang diperbarui",
            )

        partner_type = partnership.partner_type

        if "partner_type_id" in update_data:
            if update_data["partner_type_id"] is None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Partner Type tidak boleh kosong",
                )

            partner_type = await self._validate_partner_type(
                update_data["partner_type_id"]
            )

        if "company_legal_name" in update_data:
            await self._ensure_unique_legal_name(
                update_data["company_legal_name"],
                exclude_id=partnership.id,
            )

        class ConditionalData:
            pass

        conditional_data = ConditionalData()

        for field in (
            "business_description",
            "core_solution_category",
            "partner_label",
            "product",
        ):
            setattr(
                conditional_data,
                field,
                update_data.get(
                    field,
                    getattr(partnership, field),
                ),
            )

        conditional_data.initiatives = []

        self._validate_conditional_fields(
            partner_type,
            conditional_data,
        )

        try:
            for field, value in update_data.items():
                if field == "partner_type_id":
                    partnership.partner_type_id = value
                else:
                    setattr(partnership, field, value)

            partnership.updated_by = current_user_id

            await self.repository.save()

        except IntegrityError:
            await self.repository.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Partnership gagal diperbarui karena konflik database",
            )

        return partnership

    async def delete(
        self,
        partnership_id: UUID,
        current_user_id: UUID,
    ):
        partnership = await self._get_or_404(partnership_id)

        partnership.deleted_at = datetime.now(timezone.utc)
        partnership.updated_by = current_user_id

        await self.repository.save()

        return partnership

    async def create(
        self,
        data: PartnershipCreateRequest,
        current_user_id: UUID,
    ):
        partner_type = await self._validate_partner_type(
            data.partner_type_id
        )

        self._validate_conditional_fields(partner_type, data)

        await self._validate_related_data(data)

        await self._ensure_unique_legal_name(
            data.company_legal_name
        )

        try:
            partner = await self.repository.create_partner(
                data.company_brand
            )

            partnership = Partnership(
                partner_id=partner.id,
                partner_type_id=data.partner_type_id,
                company_brand=data.company_brand,
                company_legal_name=data.company_legal_name,
                city=data.city,
                country=data.country,
                website=data.website,
                folder_link=data.folder_link,
                register_status=data.register_status,
                business_description=data.business_description,
                core_solution_category=data.core_solution_category,
                partner_label=data.partner_label,
                product=data.product,
                created_by=current_user_id,
                updated_by=current_user_id,
            )

            partnership.contacts = [
                PartnershipContact(
                    contact_type="PRIMARY",
                    name=data.primary_contact.name,
                    honorific=data.primary_contact.honorific,
                    position=data.primary_contact.position,
                    phone_number=data.primary_contact.phone_number,
                    email=data.primary_contact.email,
                )
            ]

            if data.secondary_contact:
                partnership.contacts.append(
                    PartnershipContact(
                        contact_type="SECONDARY",
                        name=data.secondary_contact.name,
                        honorific=data.secondary_contact.honorific,
                        position=data.secondary_contact.position,
                        phone_number=data.secondary_contact.phone_number,
                        email=data.secondary_contact.email,
                    )
                )

            partnership.contract_periods = [
                PartnershipContractPeriod(
                    start_date=period.start_date,
                    end_date=period.end_date,
                    contract_type=period.contract_type,
                    exclusivity_status=period.exclusivity_status,
                )
                for period in data.contract_periods
            ]

            partnership.agreements = [
                PartnershipAgreement(
                    agreement_type=agreement.agreement_type,
                    status=agreement.status,
                    start_date=agreement.start_date,
                    end_date=agreement.end_date,
                    file_url=agreement.file_url,
                )
                for agreement in data.agreements
            ]

            partnership.documents = [
                PartnershipDocument(
                    file_name=document.file_name,
                    file_url=document.file_url,
                    mime_type=document.mime_type,
                    file_size=document.file_size,
                    notes=document.notes,
                    uploaded_by=current_user_id,
                )
                for document in data.documents
            ]

            partnership.initiatives = [
                PartnershipInitiative(
                    project_id=initiative.project_id,
                    product_id=initiative.product_id,
                    end_user_id=initiative.end_user_id,
                    contract_lead=initiative.contract_lead,
                )
                for initiative in data.initiatives
            ]

            await self.repository.create(partnership)
            await self.repository.save()

        except IntegrityError:
            await self.repository.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    "Partnership gagal dibuat karena data duplikat "
                    "atau konflik database"
                ),
            )

        return partnership



