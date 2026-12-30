from app.api.dashboard.repository import DashboardRepository


class DashboardUseCase:
    def __init__(self, repository: DashboardRepository):
        self.repository = repository

    async def summary(
        self,
        *,
        include_financial: bool,
        **filters,
    ) -> dict:
        data = dict(await self.repository.summary(**filters))
        closed = data.pop("closed_projects")
        total = data["total_projects"]
        data["completion_rate"] = round(closed / total * 100, 1) if total else 0.0

        active = data["active_projects"]
        data["on_track_rate"] = (
            round((active - data["overdue_projects"]) / active * 100, 1)
            if active else None
        )

        cost = data.pop("total_cost")
        if include_financial:
            data["roi_percent"] = (
                round(float(data["total_net_profit"] / cost) * 100, 1)
                if cost else None
            )
        else:
            for key in ("total_value_before_tax", "total_revenue", "total_net_profit"):
                data.pop(key, None)
        return data

    async def projects_by_business_unit(
        self,
        *,
        include_financial: bool,
        **filters,
    ) -> list[dict]:
        rows = await self.repository.projects_by_business_unit(**filters)
        if not include_financial:
            rows = [dict(row) for row in rows]
            for row in rows:
                row.pop("total_value_before_tax", None)
        return rows

    async def projects_by_industry(
        self,
        *,
        include_financial: bool,
        **filters,
    ) -> list[dict]:
        rows = await self.repository.projects_by_industry(**filters)
        if not include_financial:
            rows = [dict(row) for row in rows]
            for row in rows:
                row.pop("total_value_before_tax", None)
        return rows
