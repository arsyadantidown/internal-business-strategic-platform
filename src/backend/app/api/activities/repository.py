from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.activity_log_model import ActivityLog

class ActivityRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all(
        self,
        page: int = 1,
        page_size: int = 10,
        action: str | None = None,
        entity_type: str | None = None,
    ):
        filters = []

        if action:
            filters.append(ActivityLog.action == action)

        if entity_type:
            filters.append(ActivityLog.entity_type == entity_type)

        count_query = (
            select(func.count(ActivityLog.id))
            .where(*filters)
        )

        total_result = await self.db.execute(count_query)
        total = total_result.scalar_one()

        query = (
            select(ActivityLog)
            .where(*filters)
            .order_by(
                ActivityLog.created_at.desc(),
                ActivityLog.id.desc(),
            )
            .offset((page - 1) * page_size)
            .limit(page_size)
        )

        result = await self.db.execute(query)

        return {
            "items": result.scalars().all(),
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total": total,
                "total_pages": (
                    (total + page_size - 1) // page_size
                ),
            },
        }
