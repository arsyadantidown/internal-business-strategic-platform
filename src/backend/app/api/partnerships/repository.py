from uuid import UUID
from typing import Any

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.partnership_model import Partnership
from app.models.partner_type_model import PartnerType
from app.models.partnership_contract_period_model import PartnershipContractPeriod
from app.models.partnership_document_model import PartnershipDocument
from app.models.partnership_initiative_model import PartnershipInitiative
from app.models.project_model import Project
from app.models.product_model import Product
from app.models.customer_model import Customer
from app.models.partner_model import Partner
from app.models.partner_category_model import PartnerCategory
from app.models.activity_log_model import ActivityLog
from app.models.user_model import User
from app.models.role_model import Role

class PartnershipRepository:
    def __init__(self, db: AsyncSession):
        self.db = db


    async def get_all(
        self,
        search: str | None = None,
        include_inactive: bool = False,
    ):
        query = (
            select(Partnership)
            .where(Partnership.deleted_at.is_(None))
            .options(
                selectinload(Partnership.partner),
                selectinload(Partnership.partner_type).selectinload(
                    PartnerType.partner_category
                ),
                selectinload(Partnership.contacts),
                selectinload(Partnership.created_by_user),
                selectinload(Partnership.updated_by_user),
                selectinload(Partnership.initiatives),
                 
            )
        )

        if search:
            term = f"%{search.strip()}%"
            query = query.where(
                or_(
                    Partnership.company_brand.ilike(term),
                    Partnership.company_legal_name.ilike(term),
                )
            )

        if not include_inactive:
            query = query.join(
                Partner,
                Partnership.partner_id == Partner.id,
            ).where(
                Partner.is_active.is_(True)
            )

        result = await self.db.execute(
            query.order_by(Partnership.company_brand.asc())
        )

        return result.scalars().all()

    async def get_by_id(self, partnership_id: UUID):
        query = (
            select(Partnership)
            .where(
                Partnership.id == partnership_id,
                Partnership.deleted_at.is_(None),
            )
            .options(
                selectinload(Partnership.partner),
                selectinload(Partnership.partner_type).selectinload(
                    PartnerType.partner_category
                ),
                selectinload(Partnership.contacts),
                selectinload(Partnership.contract_periods),
                selectinload(Partnership.documents),
                selectinload(Partnership.initiatives).selectinload(
                    PartnershipInitiative.project
                ),
                selectinload(Partnership.initiatives).selectinload(
                    PartnershipInitiative.product
                ),
                selectinload(Partnership.initiatives).selectinload(
                    PartnershipInitiative.end_user
                ),
            )
        )

        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def get_partner_type(self, partner_type_id: UUID):
        result = await self.db.execute(
            select(PartnerType, PartnerCategory)
            .join(
                PartnerCategory,
                PartnerType.partner_category_id == PartnerCategory.id,
            )
            .where(
                PartnerType.id == partner_type_id,
                PartnerType.is_active.is_(True),
                PartnerCategory.is_active.is_(True),
            )
        )

        row = result.one_or_none()

        if row is None:
            return None

        partner_type, partner_category = row
        return partner_type, partner_category

    async def get_by_legal_name(self, company_legal_name: str):
        result = await self.db.execute(
            select(Partnership).where(
                Partnership.deleted_at.is_(None),
                Partnership.company_legal_name.ilike(
                    company_legal_name.strip()
                ),
            )
        )
        return result.scalar_one_or_none()

    async def get_contract_period(
        self,
        partnership_id: UUID,
        period_id: UUID,
    ):
        result = await self.db.execute(
            select(PartnershipContractPeriod).where(
                PartnershipContractPeriod.id == period_id,
                PartnershipContractPeriod.partnership_id == partnership_id,
            )
        )
        return result.scalar_one_or_none()

    async def get_document(
        self,
        partnership_id: UUID,
        document_id: UUID,
    ):
        result = await self.db.execute(
            select(PartnershipDocument).where(
                PartnershipDocument.id == document_id,
                PartnershipDocument.partnership_id == partnership_id,
            )
        )
        return result.scalar_one_or_none()

    async def project_exists(self, project_id: UUID) -> bool:
        result = await self.db.execute(
            select(Project.id).where(
                Project.id == project_id,
                Project.deleted_at.is_(None),
            )
        )
        return result.scalar_one_or_none() is not None

    async def product_exists(self, product_id: UUID) -> bool:
        result = await self.db.execute(
            select(Product.id).where(Product.id == product_id)
        )
        return result.scalar_one_or_none() is not None

    async def customer_exists(self, customer_id: UUID) -> bool:
        result = await self.db.execute(
            select(Customer.id).where(Customer.id == customer_id)
        )
        return result.scalar_one_or_none() is not None

    async def get_customer_for_project(
        self,
        customer_id: UUID,
        project_id: UUID,
    ):
        result = await self.db.execute(
            select(Customer).join(
                Project,
                Project.id == Customer.project_id,
            ).where(
                Customer.id == customer_id,
                Customer.project_id == project_id,
                Project.deleted_at.is_(None),
            )
        )
        return result.scalar_one_or_none()

    async def create_partner(self, partner_name: str):
        partner_name = partner_name.strip()

        result = await self.db.execute(
            select(Partner).where(
                func.lower(Partner.partner_name) == partner_name.lower()
            )
        )

        partner = result.scalar_one_or_none()

        if partner is not None:
            return partner

        partner = Partner(
            partner_name=partner_name,
            is_active=True,
        )

        self.db.add(partner)
        await self.db.flush()

        return partner

    async def create(self, partnership: Partnership):
        self.db.add(partnership)
        await self.db.flush()
        return partnership
    
    async def add_document(self, document: PartnershipDocument):
        self.db.add(document)
        await self.db.flush()
        return document

    async def delete_document(self, document: PartnershipDocument):
        await self.db.delete(document)
        await self.db.flush()
    
    async def get_categories_with_types(self):
        category_result = await self.db.execute(
            select(PartnerCategory)
            .where(PartnerCategory.is_active.is_(True))
            .order_by(PartnerCategory.sort_order.asc())
        )
        categories = category_result.scalars().all()

        type_result = await self.db.execute(
            select(PartnerType)
            .where(PartnerType.is_active.is_(True))
            .order_by(PartnerType.sort_order.asc())
        )
        partner_types = type_result.scalars().all()

        types_by_category = {}

        for partner_type in partner_types:
            types_by_category.setdefault(
                partner_type.partner_category_id, []
            ).append(partner_type)

        return [
            (category, types_by_category.get(category.id, []))
            for category in categories
        ]
    
    async def save(self):
        await self.db.commit()

    async def rollback(self):
        await self.db.rollback()

    async def add_activity_log(
        self,
        *,
        action: str,
        actor_id: UUID,
        entity_id: UUID | None,
        entity_name: str,
        details: dict[str, Any] | None = None,
    ):
        result = await self.db.execute(
            select(User, Role)
            .outerjoin(Role, User.role_id == Role.id)
            .where(User.id == actor_id)
        )

        row = result.one_or_none()

        if row is None:
            raise ValueError("Actor untuk ActivityLog tidak ditemukan")

        user, role = row

        activity = ActivityLog(
            action=action,
            actor_id=user.id,
            actor_name=user.full_name,
            actor_role_id=user.role_id,
            actor_role_name=role.name if role else None,
            entity_type="PARTNERSHIP",
            entity_id=entity_id,
            entity_name=entity_name,
            details=details,
        )

        self.db.add(activity)
        await self.db.flush()

        return activity