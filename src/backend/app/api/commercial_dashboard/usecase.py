"""Commercial dashboard (BRD FR-BP-04): sales pipeline, status prospek, conversion rate.
Read-only, dihitung dari tabel Portfolio. Aturan status (master project_statuses):
  ON_PROPOSAL = pipeline (masih negosiasi)
  ON_GOING + CLOSED = won (deal jadi)
  CANCELED = lost
Angka uang hanya muncul untuk user dengan permission financial.view."""

from decimal import Decimal

from sqlalchemy import and_, case, func, literal, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.projects.calculations import today_wib
from app.models.business_unit_model import BusinessUnit
from app.models.company_size_model import CompanySize
from app.models.customer_model import Customer
from app.models.customer_type_model import CustomerType
from app.models.industry_model import Industry
from app.models.partner_model import Partner
from app.models.project_model import Project
from app.models.project_partner_model import ProjectPartner
from app.models.project_status_model import ProjectStatus

PIPELINE = "ON_PROPOSAL"
WON = ("ON_GOING", "CLOSED")
LOST = "CANCELED"
TOP_N = 10
UNASSIGNED = "(Belum ditentukan)"


def pct(part: int, whole: int) -> float | None:
    return round(part * 100 / whole, 1) if whole else None


class CommercialDashboardUseCase:
    def __init__(self, db: AsyncSession, show_money: bool):
        self.db = db
        self.show_money = show_money

    async def get(self, year: int | None, business_unit_code: str | None) -> dict:
        db, money = self.db, self.show_money
        where = [Project.deleted_at.is_(None)]
        if year is not None:
            where.append(Project.year == year)
        if business_unit_code:
            where.append(
                Project.business_unit_id.in_(
                    select(BusinessUnit.id).where(BusinessUnit.business_unit_code == business_unit_code)
                )
            )
        code = ProjectStatus.project_status_code
        is_pipe, is_won, is_lost = code == PIPELINE, code.in_(WON), code == LOST

        def counts():
            return (
                func.count(Project.id),
                func.count(case((is_pipe, 1))),
                func.count(case((is_won, 1))),
                func.count(case((is_lost, 1))),
            )

        def vals():
            v = Project.value_before_tax
            return (
                func.coalesce(func.sum(case((is_pipe, v))), 0),
                func.coalesce(func.sum(case((is_won, v))), 0),
                func.coalesce(func.sum(case((is_lost, v))), 0),
            )

        def money_of(x) -> str:
            return str(Decimal(x).quantize(Decimal("0.01")))

        base = select(*counts(), *vals()).select_from(Project).join(
            ProjectStatus, ProjectStatus.id == Project.project_status_id
        )

        # ── ringkasan & funnel ──
        t = (await db.execute(base.where(*where))).one()
        total, pipe, won, lost = t[0], t[1], t[2], t[3]
        decided = won + lost
        summary = {
            "total_deals": total,
            "pipeline": pipe,
            "won": won,
            "lost": lost,
            "win_rate_percent": pct(won, decided),          # won / (won + lost)
            "conversion_rate_percent": pct(won, total),     # won / semua deal
        }
        if money:
            summary.update(
                pipeline_value=money_of(t[4]),
                won_value=money_of(t[5]),
                lost_value=money_of(t[6]),
                avg_won_value=money_of(Decimal(t[5]) / won) if won else None,
            )

        rows = (
            await db.execute(
                select(code, ProjectStatus.project_status_name, func.count(Project.id),
                       func.coalesce(func.sum(Project.value_before_tax), 0))
                .select_from(ProjectStatus)
                .outerjoin(Project, and_(Project.project_status_id == ProjectStatus.id, *where))
                .group_by(ProjectStatus.id)
                .order_by(ProjectStatus.sort_order)
            )
        ).all()
        funnel = []
        for r in rows:
            item = {"code": r[0], "name": r[1], "count": r[2]}
            if money:
                item["value"] = money_of(r[3])
            funnel.append(item)

        def breakdown_row(label_key, r):
            item = {label_key: r[0], "total": r[1], "pipeline": r[2], "won": r[3], "lost": r[4],
                    "win_rate_percent": pct(r[3], r[3] + r[4])}
            if money:
                item["pipeline_value"], item["won_value"] = money_of(r[5]), money_of(r[6])
            return item

        async def breakdown(label_col, *joins, label_key="name", order=None, limit=None, outer_from=None):
            q = select(label_col, *counts(), *vals()[:2]).select_from(Project).join(
                ProjectStatus, ProjectStatus.id == Project.project_status_id
            )
            for target, cond in joins:
                q = q.outerjoin(target, cond)
            q = q.where(*where).group_by(label_col).order_by(*(order or [func.count(Project.id).desc(), label_col]))
            if limit:
                q = q.limit(limit)
            return [breakdown_row(label_key, r) for r in (await db.execute(q)).all()]

        by_business_unit = await breakdown(
            BusinessUnit.business_unit_code,
            (BusinessUnit, BusinessUnit.id == Project.business_unit_id),
            label_key="business_unit", order=[BusinessUnit.business_unit_code],
        )
        by_year = await breakdown(Project.year, label_key="year", order=[Project.year])
        am = func.coalesce(func.nullif(func.trim(Project.account_manager), ""), literal(UNASSIGNED))
        by_account_manager = await breakdown(am, label_key="account_manager", limit=TOP_N)
        cust_join = (Customer, Customer.project_id == Project.id)
        by_industry = await breakdown(
            func.coalesce(Industry.industry_name, literal("(Tidak diisi)")), cust_join,
            (Industry, Industry.id == Customer.industry_id), label_key="industry", limit=TOP_N)
        by_customer_type = await breakdown(
            func.coalesce(CustomerType.customer_type_name, literal("(Tidak diisi)")), cust_join,
            (CustomerType, CustomerType.id == Customer.customer_type_id), label_key="customer_type")
        by_company_size = await breakdown(
            func.coalesce(CompanySize.company_size_name, literal("(Tidak diisi)")), cust_join,
            (CompanySize, CompanySize.id == Customer.company_size_id), label_key="company_size")

        # ── top customer ──
        q = (
            select(Customer.customer_name, func.count(Project.id),
                   func.count(case((is_won, 1))), func.coalesce(func.sum(case((is_won, Project.value_before_tax))), 0))
            .select_from(Customer)
            .join(Project, Project.id == Customer.project_id)
            .join(ProjectStatus, ProjectStatus.id == Project.project_status_id)
            .where(*where)
            .group_by(Customer.customer_name)
            .order_by(func.count(Project.id).desc(), Customer.customer_name)
            .limit(TOP_N)
        )
        top_customers = []
        for r in (await db.execute(q)).all():
            item = {"customer_name": r[0], "deals": r[1], "won": r[2]}
            if money:
                item["won_value"] = money_of(r[3])
            top_customers.append(item)

        # ── keterlibatan partner ──
        q = (
            select(Partner.partner_name, ProjectPartner.partner_role, func.count(func.distinct(Project.id)),
                   func.count(func.distinct(case((is_won, Project.id)))))
            .select_from(ProjectPartner)
            .join(Partner, Partner.id == ProjectPartner.partner_id)
            .join(Project, Project.id == ProjectPartner.project_id)
            .join(ProjectStatus, ProjectStatus.id == Project.project_status_id)
            .where(*where)
            .group_by(Partner.id, ProjectPartner.partner_role)
            .order_by(func.count(func.distinct(Project.id)).desc(), Partner.partner_name)
            .limit(TOP_N)
        )
        top_partners = [
            {"partner": r[0], "role": r[1], "deals": r[2], "won": r[3]} for r in (await db.execute(q)).all()
        ]

        # ── pipeline berjalan (proposal terdekat jatuh tempo) ──
        q = (
            select(Project.id, Project.project_code, Project.project_name, BusinessUnit.business_unit_code,
                   Project.account_manager, Project.start_date, Project.end_date, Customer.customer_name,
                   Project.value_before_tax)
            .select_from(Project)
            .join(ProjectStatus, ProjectStatus.id == Project.project_status_id)
            .join(BusinessUnit, BusinessUnit.id == Project.business_unit_id)
            .outerjoin(Customer, Customer.project_id == Project.id)
            .where(*where, is_pipe)
            .order_by(Project.start_date, Project.project_code)
            .limit(5)
        )
        open_proposals = []
        for r in (await db.execute(q)).all():
            item = {"id": str(r[0]), "project_code": r[1], "project_name": r[2], "business_unit": r[3],
                    "account_manager": r[4], "start_date": r[5].isoformat(), "end_date": r[6].isoformat(),
                    "customer_name": r[7]}
            if money:
                item["value"] = money_of(r[8])
            open_proposals.append(item)

        return {
            "as_of": today_wib().isoformat(),
            "filters": {"year": year, "business_unit": business_unit_code},
            "financial_visible": money,
            "summary": summary,
            "funnel": funnel,
            "by_business_unit": by_business_unit,
            "by_year": by_year,
            "by_account_manager": by_account_manager,
            "by_industry": by_industry,
            "by_customer_type": by_customer_type,
            "by_company_size": by_company_size,
            "top_customers": top_customers,
            "top_partners": top_partners,
            "open_proposals": open_proposals,
        }
