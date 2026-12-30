from datetime import date, datetime, timezone
from uuid import UUID

import pytest
from sqlalchemy import delete, select

from app.api.dashboard import repository
from app.api.engineering_dashboard import usecase
from app.models.permission_model import Permission
from app.models.project_model import Project
from app.models.role_model import Role
from app.models.role_permission_model import RolePermission
from tests.test_projects import create, project_payload

URL = "/api/v1/engineering-dashboard"
pytestmark = pytest.mark.asyncio


async def read(client, headers, **params):
    response = await client.get(URL, headers=headers, params=params)
    assert response.status_code == 200, response.text
    body = response.json()
    assert set(body) == {"success", "message", "data", "meta"}
    assert body["success"] is True
    return body["data"]


async def test_access(client, admin, commercial, no_role, engineer, db):
    assert (await client.get(URL)).status_code in (401, 403)
    for headers in (admin, commercial, no_role):
        assert (await client.get(URL, headers=headers, params={"role_code": "ENGINEER_PROJECT_LEAD"})).status_code == 403

    role = await db.scalar(select(Role).where(Role.code == "ENGINEER_PROJECT_LEAD"))
    role.is_active = False
    try:
        await db.commit()
        assert (await client.get(URL, headers=engineer)).status_code == 403
    finally:
        role.is_active = True
        await db.commit()


async def test_empty_without_grants(client, engineer, db):
    role_id = await db.scalar(select(Role.id).where(Role.code == "ENGINEER_PROJECT_LEAD"))
    grants = (await db.scalars(select(RolePermission.permission_id).where(RolePermission.role_id == role_id))).all()
    try:
        await db.execute(delete(RolePermission).where(RolePermission.role_id == role_id))
        await db.commit()
        data = await read(client, engineer)
        assert data["summary"] == {
            "total_projects": 0, "active_projects": 0, "completed_projects": 0,
            "overdue_projects": 0, "on_track_rate": None, "completion_rate": 0.0,
            "average_project_performance": None,
        }
        assert data["internal_resource_utilization"] is data["historical_comparisons"] is None
        assert data["status_counts"] == data["by_industry"] == data["featured_portfolio"] == []
    finally:
        db.add_all([RolePermission(role_id=role_id, permission_id=pid) for pid in grants])
        await db.commit()


async def test_metrics(client, admin, engineer, refs, db, monkeypatch):
    today = date(2026, 6, 15)
    # Simulate crossing midnight WIB between request start and aggregation.
    monkeypatch.setattr(repository, "today_wib", lambda: date(2026, 6, 16))
    monkeypatch.setattr(usecase, "today_wib", lambda: today)
    for code, status, end in [("LATE", "ON_GOING", 14), ("TODAY", "ON_GOING", 15), ("DONE", "CLOSED", 13)]:
        response = await create(client, admin, project_payload(
            refs, code=code, start_date="2026-01-01", end_date=f"2026-06-{end}",
            project_status_id=refs["status"][status],
        ))
        assert response.status_code == 201, response.text
    data = await read(client, engineer)
    assert data["as_of"] == "2026-06-15"
    assert data["financial_visible"] is False
    assert data["summary"] == {
        "total_projects": 3, "active_projects": 2, "completed_projects": 1,
        "overdue_projects": 1, "on_track_rate": 50.0, "completion_rate": 33.3,
        "average_project_performance": None,
    }
    assert [(r["code"], r["project_count"]) for r in data["by_industry"]] == [("GOVERNMENT", 3)]
    assert set(data["by_industry"][0]) == {"id", "code", "name", "project_count"}
    assert all(set(row) == {"id", "code", "name", "count"} for row in data["status_counts"])

    role_id = await db.scalar(select(Role.id).where(Role.code == "ENGINEER_PROJECT_LEAD"))
    permission_id = await db.scalar(select(Permission.id).where(Permission.code == "financial.view"))
    grant = RolePermission(role_id=role_id, permission_id=permission_id)
    db.add(grant)
    try:
        await db.commit()
        visible = await read(client, engineer)
        assert visible["financial_visible"] is True
        assert visible["summary"] == {**data["summary"], "roi_percent": 233.3}
    finally:
        await db.delete(grant)
        await db.commit()


async def test_filters_and_featured(client, admin, engineer, refs, db):
    ids = []
    for i in range(9):
        year = 2025 if i == 6 else 2026
        unit = "CSD" if i == 7 else "ITMS"
        response = await create(client, admin, project_payload(
            refs, code=f"ENG_{i}", is_featured=i != 5, year=year,
            business_unit_id=refs["business_unit"][unit],
            start_date=f"{year}-01-01", end_date=f"{year}-12-31",
        ))
        assert response.status_code == 201, response.text
        pid = response.json()["data"]["id"]
        if i == 8:
            assert (await client.delete(f"/api/v1/projects/{pid}", headers=admin)).status_code == 200
            continue
        project = await db.get(Project, UUID(pid))
        project.updated_at = datetime(2026, 1, min(i + 1, 4), tzinfo=timezone.utc)
        ids.append(pid)
    await db.commit()
    for params, count in [({}, 8), ({"year": 2026}, 7), ({"business_unit": "ITMS"}, 7),
                          ({"year": 2026, "business_unit": "ITMS"}, 6)]:
        data = await read(client, engineer, **params)
        assert data["summary"]["total_projects"] == count
        assert data["by_industry"][0]["project_count"] == count
        assert data["status_counts"][0]["count"] == count
    cards = data["featured_portfolio"]
    assert [row["id"] for row in cards] == sorted(ids[3:5]) + [ids[2], ids[1]]
    for row in cards:
        assert set(row) == {"id", "project_code", "project_name", "cover_image_url"}
        assert row["cover_image_url"] is None
    empty = await read(client, engineer, business_unit="UNKNOWN")
    assert empty["summary"]["total_projects"] == 0
    assert empty["by_industry"] == empty["featured_portfolio"] == empty["status_counts"] == []
