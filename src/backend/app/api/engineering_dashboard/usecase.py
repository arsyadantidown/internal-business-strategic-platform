from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dashboard.repository import DashboardRepository
from app.api.dashboard.usecase import DashboardUseCase
from app.api.projects.calculations import today_wib
from app.api.projects.repository import ProjectRepository
from app.api.projects.usecase import ProjectUseCase
from app.core.gcs import ObjectStorage
from app.models.business_unit_model import BusinessUnit


class EngineeringDashboardUseCase:
    def __init__(self, db: AsyncSession, show_money: bool, storage: ObjectStorage):
        self.db = db
        self.show_money = show_money
        self.storage = storage

    async def get(self, year: int | None, business_unit: str | None) -> dict:
        today = today_wib()
        filters = {"year": year}
        if business_unit is not None:
            filters["business_unit_id"] = await self.db.scalar(
                select(BusinessUnit.id).where(BusinessUnit.business_unit_code == business_unit)
            )

        # A missing ID would disable the repository filter entirely.
        if business_unit is not None and filters["business_unit_id"] is None:
            metrics = dict(total_projects=0, active_projects=0, overdue_projects=0,
                           on_track_rate=None, completion_rate=0.0, status_counts=[], roi_percent=None)
            industries = []
            featured = []
        else:
            dashboard = DashboardUseCase(DashboardRepository(self.db))
            metrics = await dashboard.summary(include_financial=self.show_money, as_of=today, **filters)
            industries = await dashboard.projects_by_industry(include_financial=False, **filters)
            page = await ProjectUseCase(ProjectRepository(self.db)).list_projects(
                **filters, is_featured=True, page=1, page_size=4, sort="-updated_at",
                storage=self.storage, include_financial=False,
            )
            fields = ("id", "project_code", "project_name", "cover_image_url")
            featured = [{key: item[key] for key in fields} for item in page["items"]]

        statuses = metrics["status_counts"]
        summary = {
            "total_projects": metrics["total_projects"],
            "active_projects": metrics["active_projects"],
            "completed_projects": sum(row["count"] for row in statuses if row["code"] == "CLOSED"),
            "overdue_projects": metrics["overdue_projects"],
            "on_track_rate": metrics["on_track_rate"],
            "completion_rate": metrics["completion_rate"],
            "average_project_performance": None,
        }
        if self.show_money:
            summary["roi_percent"] = metrics["roi_percent"]

        return {
            "as_of": today.isoformat(),
            "filters": {"year": year, "business_unit": business_unit},
            "financial_visible": self.show_money,
            "summary": summary,
            "status_counts": statuses,
            "by_industry": industries,
            "featured_portfolio": featured,
            "internal_resource_utilization": None,
            "historical_comparisons": None,
        }
