from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from app.api.partnerships.repository import PartnershipRepository
from app.api.partnerships.schema import (
    PartnershipCreateRequest,
    PartnershipDetailResponse,
    PartnershipUpdateRequest,
)
from app.models.partnership_model import Partnership
from app.models.partnership_contact_model import PartnershipContact
from app.models.partnership_contract_period_model import (
    PartnershipContractPeriod,
)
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

REQUIRED_COMPLETION_FIELDS_BY_PARTNER_TYPE = {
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

PARTNER_TYPES_REQUIRING_INITIATIVES = {
    "RESELLER_PARTNER",
    "IMPLEMENTATION_PARTNER",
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
        page: int = 1,
        page_size: int = 10,
        completion_status: str | None = None,
    ):
        partnerships = await self.repository.get_all(
            search=search,
            include_inactive=include_inactive,
        )

        results = [
            {
                "partnership": partnership,
                "completion_status": self._get_completion_status(
                    partnership
                ),
            }
            for partnership in partnerships
        ]

        if completion_status:
            results = [
                item
                for item in results
                if item["completion_status"]["status"] == completion_status
            ]

        total = len(results)

        start = (page - 1) * page_size
        end = start + page_size

        return {
            "items": results[start:end],
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total": total,
                "total_pages": (
                    (total + page_size - 1) // page_size
                ),
            },
        }

    def _get_completion_status(self, partnership):
        partner_type_code = partnership.partner_type.partner_type_code

        required_fields = {
            "partner_identity.partner_type": partner_type_code,
            "partner_identity.company_brand": partnership.company_brand,
            "partner_identity.company_legal_name": partnership.company_legal_name,
            "contacts.primary.name": next(
                (
                    contact.name
                    for contact in partnership.contacts
                    if contact.contact_type == "PRIMARY"
                ),
                None,
            ),
        }

        conditional_fields = (
            REQUIRED_COMPLETION_FIELDS_BY_PARTNER_TYPE.get(
                partner_type_code,
                set(),
            )
        )

        for field in conditional_fields:
            required_fields[f"partner_identity.{field}"] = getattr(
                partnership,
                field,
                None,
            )

        if partner_type_code in PARTNER_TYPES_REQUIRING_INITIATIVES:
            required_fields["initiatives"] = (
                len(partnership.initiatives) > 0
            )

        missing_fields = [
            field
            for field, value in required_fields.items()
            if (
                value is None
                or (isinstance(value, str) and not value.strip())
                or (field == "initiatives" and not value)
            )
        ]

        total_required_fields = len(required_fields)
        completed_fields = total_required_fields - len(missing_fields)
    

        return {
            "status": (
                "COMPLETE"
                if not missing_fields
                else "INCOMPLETE"
            ),
            "completed_fields": completed_fields,
            "total_required_fields": total_required_fields,
            "missing_fields": missing_fields,
        }

    def get_completion_status(self, partnership):
        return self._get_completion_status(partnership)

    async def get_detail(
        self,
        partnership_id: UUID,
    ) -> PartnershipDetailResponse:
        partnership = await self._get_or_404(partnership_id)

        partner_type = partnership.partner_type
        partner_category = partner_type.partner_category

        contacts = {
            contact.contact_type: contact
            for contact in partnership.contacts
        }

        return PartnershipDetailResponse(
            id=partnership.id,

            partner_identity={
                "partner_category": {
                    "id": partner_category.id,
                    "code": partner_category.partner_category_code,
                    "name": partner_category.partner_category_name,
                    "description": partner_category.partner_category_description,
                },
                "partner_type": {
                    "id": partner_type.id,
                    "code": partner_type.partner_type_code,
                    "name": partner_type.partner_type_name,
                    "description": partner_type.partner_type_description,
                },
                "company_brand": partnership.company_brand,
                "company_legal_name": partnership.company_legal_name,
                "business_description": partnership.business_description,
                "core_solution_category": partnership.core_solution_category,
                "city": partnership.city,
                "country": partnership.country,
                "website": partnership.website,
                "partner_label": partnership.partner_label,
                "product": partnership.product,
            },

            partnership_status={
                "register_status": partnership.register_status,
            },

            completion_status=self._get_completion_status(partnership),

            contract={
                "periods": partnership.contract_periods,
                "documents": partnership.documents,
            },

            contacts={
                "primary": contacts.get("PRIMARY"),
                "secondary": contacts.get("SECONDARY"),
            },

            initiatives=[
                {
                    "id": initiative.id,
                    "project": initiative.project,
                    "product": initiative.product,
                    "end_user": initiative.end_user,
                    "contract_lead": initiative.contract_lead,
                }
                for initiative in partnership.initiatives
            ],

            resources={
                "folder_link": partnership.folder_link,
                "notes": partnership.resources_notes,
            },
        )


    async def update(
        self,
        partnership_id: UUID,
        data: PartnershipUpdateRequest,
        current_user_id: UUID,
    ):
        partnership = await self._get_or_404(partnership_id)
        old_snapshot = {
            **self._get_activity_snapshot(partnership),
            **self._get_activity_nested_snapshot(partnership),
        }

        new_documents = data.documents or []

        update_data = data.model_dump(
            exclude_unset=True,
            exclude={
                "documents",
                "primary_contact",
                "secondary_contact",
                "contract_periods",
                "initiatives",
                "resources",
            },
        )

        has_primary_contact = "primary_contact" in data.model_fields_set
        has_secondary_contact = "secondary_contact" in data.model_fields_set
        has_contract_periods = "contract_periods" in data.model_fields_set
        has_initiatives = "initiatives" in data.model_fields_set
        has_resources = "resources" in data.model_fields_set

        if has_primary_contact and data.primary_contact is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Primary Contact tidak boleh kosong",
            )

        if has_contract_periods and data.contract_periods is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Contract Periods tidak boleh null. Gunakan [] untuk menghapus.",
            )

        if has_initiatives and data.initiatives is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Initiatives tidak boleh null. Gunakan [] untuk menghapus.",
            )

        if has_resources and data.resources is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Resources tidak boleh null",
            )

        if not (
            update_data
            or new_documents
            or has_primary_contact
            or has_secondary_contact
            or has_contract_periods
            or has_initiatives
            or has_resources
        ):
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

        effective_initiatives = (
            data.initiatives
            if has_initiatives
            else partnership.initiatives
        )

        conditional_data.initiatives = effective_initiatives

        self._validate_conditional_fields(
            partner_type,
            conditional_data,
        )

        # Validasi initiative jika dikirim.
        if has_initiatives:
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

        try:
            # Update field Partnership dan Partner.
            for field, value in update_data.items():
                if field == "partner_type_id":
                    partnership.partner_type_id = value
                elif field == "is_active":
                    partnership.partner.is_active = value
                else:
                    setattr(partnership, field, value)

            # Update Resources hanya untuk field yang dikirim.
            if has_resources:
                resources_data = data.resources.model_dump(
                    exclude_unset=True,
                )

                if "folder_link" in resources_data:
                    partnership.folder_link = resources_data["folder_link"]

                if "notes" in resources_data:
                    partnership.resources_notes = resources_data["notes"]

            # Update Primary Contact.
            if has_primary_contact:
                primary = next(
                    (
                        contact
                        for contact in partnership.contacts
                        if contact.contact_type == "PRIMARY"
                    ),
                    None,
                )

                if primary is None:
                    primary = PartnershipContact(
                        contact_type="PRIMARY"
                    )
                    partnership.contacts.append(primary)

                primary.name = data.primary_contact.name
                primary.honorific = data.primary_contact.honorific
                primary.position = data.primary_contact.position
                primary.phone_number = data.primary_contact.phone_number
                primary.email = data.primary_contact.email

            # Update atau hapus Secondary Contact.
            if has_secondary_contact:
                secondary = next(
                    (
                        contact
                        for contact in partnership.contacts
                        if contact.contact_type == "SECONDARY"
                    ),
                    None,
                )

                if data.secondary_contact is None:
                    if secondary is not None:
                        partnership.contacts.remove(secondary)
                else:
                    if secondary is None:
                        secondary = PartnershipContact(
                            contact_type="SECONDARY"
                        )
                        partnership.contacts.append(secondary)

                    secondary.name = data.secondary_contact.name
                    secondary.honorific = data.secondary_contact.honorific
                    secondary.position = data.secondary_contact.position
                    secondary.phone_number = data.secondary_contact.phone_number
                    secondary.email = data.secondary_contact.email

            # Replace Contract Periods hanya jika dikirim.
            if has_contract_periods:
                partnership.contract_periods = [
                    PartnershipContractPeriod(
                        start_date=period.start_date,
                        end_date=period.end_date,
                        contract_type=period.contract_type,
                        exclusivity_status=period.exclusivity_status,
                    )
                    for period in data.contract_periods
                ]

            # Replace Initiatives hanya jika dikirim.
            if has_initiatives:
                partnership.initiatives = [
                    PartnershipInitiative(
                        project_id=initiative.project_id,
                        product_id=initiative.product_id,
                        end_user_id=initiative.end_user_id,
                        contract_lead=initiative.contract_lead,
                    )
                    for initiative in data.initiatives
                ]

            # Dokumen tetap append, bukan replace.
            if new_documents:
                partnership.documents.extend(
                    PartnershipDocument(
                        document_type=document.document_type,
                        file_url=document.file_url,
                        notes=document.notes,
                        uploaded_by=current_user_id,
                    )
                    for document in new_documents
                )
                
            partnership.updated_by = current_user_id

            new_snapshot = {
                **self._get_activity_snapshot(partnership),
                **self._get_activity_nested_snapshot(partnership),
            }

            changes = {
                field: {
                    "old": old_value,
                    "new": new_snapshot[field],
                }
                for field, old_value in old_snapshot.items()
                if old_value != new_snapshot[field]
            }

            await self.repository.add_activity_log(
                action="UPDATED",
                actor_id=current_user_id,
                entity_id=partnership.id,
                entity_name=partnership.company_brand,
                details={
                    "changes": changes,
                },
            )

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

        try:
            partnership.deleted_at = datetime.now(timezone.utc)
            partnership.updated_by = current_user_id

            await self.repository.add_activity_log(
                action="DELETED",
                actor_id=current_user_id,
                entity_id=partnership.id,
                entity_name=partnership.company_brand,
                details={
                    "snapshot": {
                        **self._get_activity_snapshot(partnership),
                        **self._get_activity_nested_snapshot(partnership),
                    },
                },
            )

            await self.repository.save()

        except IntegrityError:
            await self.repository.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Partnership gagal dihapus karena konflik database",
            )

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
                folder_link=data.resources.folder_link,
                resources_notes=data.resources.notes,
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

            partnership.documents = [
                PartnershipDocument(
                    document_type=document.document_type,
                    file_url=document.file_url,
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

            await self.repository.add_activity_log(
                action="CREATED",
                actor_id=current_user_id,
                entity_id=partnership.id,
                entity_name=partnership.company_brand,
                details={
                    "snapshot": {
                        **self._get_activity_snapshot(
                            partnership,
                            partner_is_active=partner.is_active,
                        ),
                        **self._get_activity_nested_snapshot(partnership),
                    },
                },
            )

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

    async def get_kpi(self):
        partnerships = await self.repository.get_all(
            include_inactive=True,
        )

        total_partnerships = len(partnerships)

        active_partnerships = 0
        inactive_partnerships = 0
        completed_partnerships = 0
        incomplete_partnerships = 0

        for partnership in partnerships:
            if partnership.partner.is_active:
                active_partnerships += 1
            else:
                inactive_partnerships += 1

            completion = self._get_completion_status(partnership)

            if completion["status"] == "COMPLETE":
                completed_partnerships += 1
            else:
                incomplete_partnerships += 1

        return {
            "total_partnerships": total_partnerships,
            "active_partnerships": active_partnerships,
            "inactive_partnerships": inactive_partnerships,
            "completed_partnerships": completed_partnerships,
            "incomplete_partnerships": incomplete_partnerships,
        }

    def _get_activity_snapshot(
        self,
        partnership,
        partner_is_active=None,
    ):
        if partner_is_active is None:
            partner_is_active = (
                partnership.partner.is_active
                if partnership.partner
                else None
            )

        return {
            "company_brand": partnership.company_brand,
            "company_legal_name": partnership.company_legal_name,
            "partner_type_id": (
                str(partnership.partner_type_id)
                if partnership.partner_type_id
                else None
            ),
            "city": partnership.city,
            "country": partnership.country,
            "website": partnership.website,
            "register_status": partnership.register_status,
            "business_description": partnership.business_description,
            "core_solution_category": partnership.core_solution_category,
            "partner_label": partnership.partner_label,
            "product": partnership.product,
            "is_active": partner_is_active,
        }

    def _get_activity_nested_snapshot(self, partnership):
        return {
            "primary_contact": next(
                (
                    {
                        "name": contact.name,
                        "honorific": contact.honorific,
                        "position": contact.position,
                    }
                    for contact in partnership.contacts
                    if contact.contact_type == "PRIMARY"
                ),
                None,
            ),
            "secondary_contact": next(
                (
                    {
                        "name": contact.name,
                        "honorific": contact.honorific,
                        "position": contact.position,
                    }
                    for contact in partnership.contacts
                    if contact.contact_type == "SECONDARY"
                ),
                None,
            ),
            "contract_periods": [
                {
                    "start_date": (
                        period.start_date.isoformat()
                        if period.start_date
                        else None
                    ),
                    "end_date": (
                        period.end_date.isoformat()
                        if period.end_date
                        else None
                    ),
                    "contract_type": period.contract_type,
                    "exclusivity_status": period.exclusivity_status,
                }
                for period in partnership.contract_periods
            ],
            "initiatives": [
                {
                    "project_id": str(item.project_id),
                    "product_id": (
                        str(item.product_id)
                        if item.product_id
                        else None
                    ),
                    "end_user_id": str(item.end_user_id),
                    "contract_lead": item.contract_lead,
                }
                for item in partnership.initiatives
            ],
            "resources": {
                "folder_link": partnership.folder_link,
                "notes": partnership.resources_notes,
            },
            "documents": [
                {
                    "document_type": document.document_type,
                    "notes": document.notes,
                }
                for document in partnership.documents
            ],
        }