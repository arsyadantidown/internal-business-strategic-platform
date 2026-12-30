from contextlib import asynccontextmanager
from datetime import date, timedelta
from decimal import Decimal
from uuid import UUID

import pytest
import pytest_asyncio

from sqlalchemy import delete, select

from app.api.dashboard import repository as dashboard_repository
from app.api.projects.calculations import today_wib
from app.core.security import decode_access_token
from app.models.permission_model import Permission
from app.models.role_model import Role
from app.models.role_permission_model import RolePermission
from app.models.user_model import User
from tests.test_projects import project_payload


URL = "/api/v1/dashboard"
PROJECTS_URL = "/api/v1/projects"
FINANCIAL_KEYS = {"total_value_before_tax", "total_revenue", "total_net_profit", "roi_percent"}
GROUP_ENDPOINTS = ("projects-by-business-unit", "projects-by-industry")
ENDPOINTS = ("summary", *GROUP_ENDPOINTS)


@asynccontextmanager
async def without_grants(db, code, *codes):
    role_id = await db.scalar(select(Role.id).where(Role.code == code))
    query = delete(RolePermission).where(RolePermission.role_id == role_id)
    if codes:
        query = query.where(RolePermission.permission_id.in_(select(Permission.id).where(Permission.code.in_(codes))))
    removed = (await db.scalars(query.returning(RolePermission.permission_id))).all()
    try:
        await db.commit()
        yield
    finally:
        db.add_all([RolePermission(role_id=role_id, permission_id=pid) for pid in removed])
        await db.commit()


async def dashboard_data(client, headers, endpoint, **params):
    response = await client.get(f"{URL}/{endpoint}", headers=headers, params=params)
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["success"] is True
    return body["data"]


def assert_summary(data, *, total, active, statuses, value, profit):
    assert data["total_projects"] == total
    assert data["active_projects"] == active
    assert len(data["status_counts"]) == len(statuses)
    assert {row["code"]: row["count"] for row in data["status_counts"]} == statuses
    assert Decimal(str(data["total_value_before_tax"])) == Decimal(value)
    assert Decimal(str(data["total_revenue"])) == Decimal(value)
    assert Decimal(str(data["total_net_profit"])) == Decimal(profit)


@pytest_asyncio.fixture
async def dashboard_projects(client, admin, refs):
    # Proposal value/costs must never contribute to financial totals.
    cases = [
        ("ongoing", "ON_GOING", "ITMS", "GOVERNMENT", 2026, "1000.25", "200.10", "100.05"),
        ("closed", "CLOSED", "CSD", "AGRICULTURE", 2025, "2000.50", "500.20", "200.10"),
        ("proposal", "ON_PROPOSAL", "ITMS", "AGRICULTURE", 2026, "9000", "90", "10"),
        ("other", "ON_GOING", "CSD", "GOVERNMENT", 2026, "400.25", "50.10", "25.05"),
    ]
    projects = {}
    today = today_wib()
    for key, status, unit, industry, year, value, cogs, cost in cases:
        end = today if key == "other" else today - timedelta(days=1)
        payload = project_payload(
            refs,
            code=f"DASH_{key.upper()}",
            project_status_id=refs["status"][status],
            business_unit_id=refs["business_unit"][unit],
            year=year,
            start_date=(today - timedelta(days=10)).isoformat(),
            end_date=end.isoformat(),
            value_before_tax=value,
            financial={"cogs": cogs, "operational_cost": cost},
        )
        payload["customer"]["industry_id"] = refs["industry"][industry]
        response = await client.post(PROJECTS_URL, headers=admin, json=payload)
        assert response.status_code == 201, response.text
        projects[key] = response.json()["data"]["id"]
    return projects


async def test_summary_with_financial_permission(client, admin, refs, dashboard_projects):
    data = await dashboard_data(client, admin, "summary")
    assert_summary(
        data,
        total=4,
        active=2,
        statuses={"ON_GOING": 2, "CLOSED": 1, "ON_PROPOSAL": 1},
        value="3401.00",
        profit="2325.40",
    )
    assert data["roi_percent"] == 216.2
    assert data["overdue_projects"] == 1
    assert data["completion_rate"] == 25.0
    assert data["on_track_rate"] == 50.0
    assert set(data) == {
        "total_projects", "active_projects", "overdue_projects", "completion_rate",
        "status_counts", "on_track_rate", *FINANCIAL_KEYS,
    }
    for row in data["status_counts"]:
        assert row["id"] == refs["status"][row["code"]]
        assert row["name"]


async def test_summary_without_financial_permission(client, admin, db, dashboard_projects):
    visible = await dashboard_data(client, admin, "summary")
    async with without_grants(db, "SUPER_ADMIN", "financial.view"):
        hidden = await dashboard_data(client, admin, "summary")
    assert FINANCIAL_KEYS.isdisjoint(hidden)
    assert hidden["total_projects"] == 4
    assert hidden["active_projects"] == 2
    assert hidden["on_track_rate"] == 50.0
    assert hidden == {key: value for key, value in visible.items() if key not in FINANCIAL_KEYS}


@pytest.mark.parametrize(
    "endpoint, reference, expected",
    [
        (
            "projects-by-business-unit",
            "business_unit",
            [("ITMS", 2, "1000.25"), ("CSD", 2, "2400.75")],
        ),
        (
            "projects-by-industry",
            "industry",
            [("GOVERNMENT", 2, "1400.50"), ("AGRICULTURE", 2, "2000.50")],
        ),
    ],
)
async def test_grouped_projects(
    client, admin, refs, dashboard_projects, endpoint, reference, expected
):
    rows = await dashboard_data(client, admin, endpoint)
    assert len(rows) == len(expected)
    assert [row["code"] for row in rows] == [code for code, _, _ in expected]
    for row, (code, count, value) in zip(rows, expected):
        assert row["id"] == refs[reference][code]
        assert row["name"]
        assert row["project_count"] == count
        assert Decimal(str(row["total_value_before_tax"])) == Decimal(value)


@pytest.mark.parametrize("endpoint", GROUP_ENDPOINTS)
async def test_grouped_financial_fields_hidden(client, admin, db, dashboard_projects, endpoint):
    visible = await dashboard_data(client, admin, endpoint)
    async with without_grants(db, "SUPER_ADMIN", "financial.view"):
        hidden = await dashboard_data(client, admin, endpoint)
    assert len(hidden) == 2
    assert all("total_value_before_tax" not in row for row in hidden)
    assert hidden == [
        {key: value for key, value in row.items() if key != "total_value_before_tax"}
        for row in visible
    ]


@pytest.mark.parametrize(
    "filter_values, project_keys, active, statuses, value, profit, units, industries",
    [
        (
            {"year": 2026},
            ("ongoing", "proposal", "other"),
            2,
            {"ON_GOING": 2, "ON_PROPOSAL": 1},
            "1400.50",
            "1025.20",
            {"ITMS": (2, "1000.25"), "CSD": (1, "400.25")},
            {"GOVERNMENT": (2, "1400.50"), "AGRICULTURE": (1, "0")},
        ),
        (
            {"business_unit_id": "ITMS"},
            ("ongoing", "proposal"),
            1,
            {"ON_GOING": 1, "ON_PROPOSAL": 1},
            "1000.25",
            "700.10",
            {"ITMS": (2, "1000.25")},
            {"GOVERNMENT": (1, "1000.25"), "AGRICULTURE": (1, "0")},
        ),
        (
            {"industry_id": "AGRICULTURE"},
            ("closed", "proposal"),
            0,
            {"CLOSED": 1, "ON_PROPOSAL": 1},
            "2000.50",
            "1300.20",
            {"ITMS": (1, "0"), "CSD": (1, "2000.50")},
            {"AGRICULTURE": (2, "2000.50")},
        ),
        (
            {"year": 2026, "business_unit_id": "CSD", "industry_id": "GOVERNMENT"},
            ("other",),
            1,
            {"ON_GOING": 1},
            "400.25",
            "325.10",
            {"CSD": (1, "400.25")},
            {"GOVERNMENT": (1, "400.25")},
        ),
    ],
    ids=["year", "business-unit", "industry", "combined-and"],
)
async def test_filters_match_project_listing(
    client, admin, refs, dashboard_projects,
    filter_values, project_keys, active, statuses, value, profit, units, industries,
):
    params = dict(filter_values)
    for field, reference in (("business_unit_id", "business_unit"), ("industry_id", "industry")):
        if field in params:
            params[field] = refs[reference][params[field]]

    listed = await client.get(PROJECTS_URL, headers=admin, params=params)
    assert listed.status_code == 200, listed.text
    assert {row["id"] for row in listed.json()["data"]["items"]} == {
        dashboard_projects[key] for key in project_keys
    }

    data = await dashboard_data(client, admin, "summary", **params)
    assert_summary(
        data,
        total=len(project_keys),
        active=active,
        statuses=statuses,
        value=value,
        profit=profit,
    )
    assert data["overdue_projects"] == int("ongoing" in project_keys)
    assert data["completion_rate"] == round(statuses.get("CLOSED", 0) / len(project_keys) * 100, 1)
    expected_by_active = {(0, 0): None, (1, 0): 0.0, (1, 1): 100.0, (2, 1): 50.0}
    assert data["on_track_rate"] == expected_by_active[
        (active, int("other" in project_keys))
    ]
    for endpoint, expected in zip(GROUP_ENDPOINTS, (units, industries)):
        rows = await dashboard_data(client, admin, endpoint, **params)
        assert len(rows) == len(expected)
        assert {
            row["code"]: (row["project_count"], Decimal(str(row["total_value_before_tax"])))
            for row in rows
        } == {code: (count, Decimal(amount)) for code, (count, amount) in expected.items()}


async def test_soft_deleted_project_excluded(client, admin, dashboard_projects):
    before = await dashboard_data(client, admin, "summary")
    assert before["total_projects"] == 4
    response = await client.delete(
        f"{PROJECTS_URL}/{dashboard_projects['closed']}", headers=admin
    )
    assert response.status_code == 200, response.text

    data = await dashboard_data(client, admin, "summary")
    assert_summary(
        data,
        total=3,
        active=2,
        statuses={"ON_GOING": 2, "ON_PROPOSAL": 1},
        value="1400.50",
        profit="1025.20",
    )
    assert data["completion_rate"] == 0
    assert data["roi_percent"] == 273.2
    for endpoint, code, count, value in (
        ("projects-by-business-unit", "CSD", 1, "400.25"),
        ("projects-by-industry", "AGRICULTURE", 1, "0"),
    ):
        rows = await dashboard_data(client, admin, endpoint)
        assert sum(row["project_count"] for row in rows) == 3
        row = next(row for row in rows if row["code"] == code)
        assert row["project_count"] == count
        assert Decimal(str(row["total_value_before_tax"])) == Decimal(value)


@pytest.mark.parametrize("endpoint", ENDPOINTS)
async def test_dashboard_requires_role(client, no_role, endpoint):
    response = await client.get(f"{URL}/{endpoint}", headers=no_role)
    assert response.status_code == 403, response.text


async def test_empty_dashboard(client, admin):
    data = await dashboard_data(client, admin, "summary")
    assert_summary(data, total=0, active=0, statuses={}, value="0", profit="0")
    assert data["roi_percent"] is None
    assert data["on_track_rate"] is None
    assert data["completion_rate"] == 0
    assert data["overdue_projects"] == 0
    for endpoint in GROUP_ENDPOINTS:
        assert await dashboard_data(client, admin, endpoint) == []


@pytest.mark.parametrize(
    "value,cogs,expected", [("50", "100", -50.0), ("100", "100", 0.0), ("100", "0", None)]
)
async def test_summary_roi_edge_cases(client, admin, refs, value, cogs, expected):
    payload = project_payload(
        refs, code="ROI_EDGE", value_before_tax=value,
        financial={"cogs": cogs, "operational_cost": "0"},
    )
    response = await client.post(PROJECTS_URL, headers=admin, json=payload)
    assert response.status_code == 201, response.text
    data = await dashboard_data(client, admin, "summary")
    assert data["roi_percent"] == expected


@pytest.mark.parametrize(
    "end_offsets, expected",
    [
        ((0, 1), 100.0),
        ((-1, -1, 0, 1, 1, 1, 1, 1, 1, 1), 80.0),
        ((-2, -1), 0.0),
        ((-1, 0, 1), 66.7),
    ],
    ids=["all-on-track", "eight-of-ten", "all-overdue", "rounded"],
)
async def test_summary_on_track_rate(client, admin, refs, monkeypatch, end_offsets, expected):
    today = date(2026, 6, 15)
    monkeypatch.setattr(dashboard_repository, "today_wib", lambda: today)
    project_ids = []
    for index, offset in enumerate(end_offsets):
        payload = project_payload(
            refs,
            code=f"ON_TRACK_{index}",
            project_status_id=refs["status"]["ON_GOING"],
            start_date=(today - timedelta(days=10)).isoformat(),
            end_date=(today + timedelta(days=offset)).isoformat(),
        )
        response = await client.post(PROJECTS_URL, headers=admin, json=payload)
        assert response.status_code == 201, response.text
        project_ids.append(response.json()["data"]["id"])

    data = await dashboard_data(client, admin, "summary")
    assert data["active_projects"] == len(end_offsets)
    assert data["overdue_projects"] == sum(offset < 0 for offset in end_offsets)
    assert data["on_track_rate"] == expected

    if expected == 80.0:
        response = await client.delete(f"{PROJECTS_URL}/{project_ids[0]}", headers=admin)
        assert response.status_code == 200, response.text
        data = await dashboard_data(client, admin, "summary")
        assert data["active_projects"] == 9
        assert data["overdue_projects"] == 1
        assert data["on_track_rate"] == 88.9


# Persona policy approved by Arsyad: role-only dashboard entry with no admin bypass.
# Financial fields are masked separately, based on financial.view.
EXECUTIVE = tuple(f"{URL}/{endpoint}" for endpoint in ENDPOINTS)
ENGINEERING = "/api/v1/engineering-dashboard"
COMMERCIAL = "/api/v1/commercial-dashboard"
ROUTES = (*EXECUTIVE, ENGINEERING, COMMERCIAL)


@pytest.mark.parametrize("route", ROUTES)
async def test_persona_matrix(client, admin, engineer, commercial, no_role, route):
    for headers, allowed in ((admin, EXECUTIVE), (engineer, (ENGINEERING,)),
                             (commercial, (COMMERCIAL,)), (no_role, ())):
        response = await client.get(route, headers=headers)
        assert response.status_code == (200 if route in allowed else 403)
    assert (await client.get(route)).status_code == 403
    assert (await client.get(route, headers={"Authorization": "Bearer invalid"})).status_code == 401
    target = {ENGINEERING: "ENGINEER_PROJECT_LEAD", COMMERCIAL: "COMMERCIAL_PARTNERSHIP_OFFICER"}.get(
        route, "SUPER_ADMIN"
    )
    spoof = await client.get(route, headers={**no_role, "X-Role": target}, params={"role_code": target})
    assert spoof.status_code == 403


@pytest.mark.parametrize("code,fixture,routes", [
    ("SUPER_ADMIN", "admin", EXECUTIVE),
    ("COMMERCIAL_PARTNERSHIP_OFFICER", "commercial", (COMMERCIAL,)),
    ("ENGINEER_PROJECT_LEAD", "engineer", (ENGINEERING,)),
])
async def test_role_without_grants(client, db, request, code, fixture, routes, admin, commercial, engineer):
    headers = request.getfixturevalue(fixture)
    async with without_grants(db, code, "portfolio.view", "portfolio.manage"):
        for route in routes:
            data = (await client.get(route, headers=headers)).json()["data"]
            if code == "SUPER_ADMIN" and route.endswith("/summary"):
                assert FINANCIAL_KEYS.issubset(data)
            elif code == "COMMERCIAL_PARTNERSHIP_OFFICER":
                assert data["financial_visible"] is True
                assert "pipeline_value" in data["summary"]
            elif code == "ENGINEER_PROJECT_LEAD":
                assert "roi_percent" not in data["summary"]

    async with without_grants(db, code):
        for route in routes:
            assert (await client.get(route, headers=headers)).status_code == 200
        for path in ("projects", "projects/00000000-0000-0000-0000-000000000001",
                     "partnerships/categories", "projects/import/template"):
            assert (await client.get(f"/api/v1/{path}", headers=headers)).status_code == 403

    role = await db.scalar(select(Role).where(Role.code == code))
    try:
        role.is_active = False
        await db.commit()
        for route in ROUTES:
            assert (await client.get(route, headers=headers)).status_code == 403
    finally:
        role.is_active = True
        await db.commit()


async def test_role_change_with_same_token(client, no_role, db):
    user = await db.get(User, UUID(decode_access_token(no_role["Authorization"].split()[1])["sub"]))
    other = Role(code="TEST_OTHER_DASHBOARD", name="Other dashboard test")
    db.add(other)
    await db.flush()
    user.role_id = other.id
    await db.commit()
    try:
        for route in ROUTES:
            assert (await client.get(route, headers=no_role)).status_code == 403
    finally:
        user.role_id = None
        await db.flush()
        await db.delete(other)
        await db.commit()

    for code, allowed in [("SUPER_ADMIN", EXECUTIVE), ("ENGINEER_PROJECT_LEAD", (ENGINEERING,)),
                          ("COMMERCIAL_PARTNERSHIP_OFFICER", (COMMERCIAL,))]:
        user.role_id = await db.scalar(select(Role.id).where(Role.code == code))
        await db.commit()
        for route in ROUTES:
            response = await client.get(route, headers=no_role)
            assert response.status_code == (200 if route in allowed else 403)
