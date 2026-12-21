from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.partner_model import Partner
from app.models.partner_type_model import PartnerType
from app.models.partnership_initiative_model import PartnershipInitiative
from app.models.partnership_model import Partnership


class PartnershipExportRepository:
    """Ambil semua partnership untuk export Excel (tanpa pagination).

    Filter `search` dan `include_inactive` sama dengan GET /partnerships
    (PartnershipRepository.get_all), tetapi relasi yang dimuat lebih lengkap
    karena Excel butuh kontrak, dokumen, dan detail inisiatif.
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_for_export(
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

        if search and search.strip():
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
            ).where(Partner.is_active.is_(True))

        result = await self.db.execute(
            query.order_by(Partnership.company_brand.asc())
        )
        return result.scalars().all()
