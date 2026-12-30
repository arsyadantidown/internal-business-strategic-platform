import pytest

from tests.test_dashboard import without_grants
from tests.test_projects import project_payload

URL = "/api/v1/commercial-dashboard"


async def create(client, headers, refs, code, status, value="1000000", **override):
    body = project_payload(refs, code=code, project_status_id=refs["status"][status], value_before_tax=value, **override)
    response = await client.post("/api/v1/projects", json=body, headers=headers)
    assert response.status_code == 201, response.text


async def seed(client, admin, refs):
    await create(client, admin, refs, "C1", "ON_PROPOSAL", "5000000", account_manager="Sari")
    await create(client, admin, refs, "C2", "ON_GOING", "2000000", account_manager="Sari")
    await create(client, admin, refs, "C3", "CLOSED", "3000000", account_manager="Rina",
                 business_unit_id=refs["business_unit"]["CSD"], year=2025,
                 start_date="2025-01-01", end_date="2025-06-01")
    await create(client, admin, refs, "C4", "CANCELED", "700000", account_manager=None)


@pytest.mark.asyncio
async def test_requires_auth_and_role(client, no_role):
    assert (await client.get(URL)).status_code in (401, 403)
    assert (await client.get(URL, headers=no_role)).status_code == 403


@pytest.mark.asyncio
async def test_empty(client, commercial):
    d = (await client.get(URL, headers=commercial)).json()["data"]
    assert d["summary"]["total_deals"] == 0
    assert d["summary"]["win_rate_percent"] is None and d["summary"]["conversion_rate_percent"] is None
    assert d["summary"]["pipeline_value"] == "0.00" and d["open_proposals"] == []


@pytest.mark.asyncio
async def test_numbers_with_financial(client, admin, commercial, refs):
    await seed(client, admin, refs)
    d = (await client.get(URL, headers=commercial)).json()["data"]
    s = d["summary"]
    assert (s["total_deals"], s["pipeline"], s["won"], s["lost"]) == (4, 1, 2, 1)
    assert s["win_rate_percent"] == 66.7 and s["conversion_rate_percent"] == 50.0
    assert (s["pipeline_value"], s["won_value"], s["lost_value"], s["avg_won_value"]) == (
        "5000000.00", "5000000.00", "700000.00", "2500000.00")
    assert {f["code"]: f["count"] for f in d["funnel"]} == {"ON_GOING": 1, "ON_PROPOSAL": 1, "CLOSED": 1, "CANCELED": 1}
    bu = {x["business_unit"]: x for x in d["by_business_unit"]}
    assert bu["ITMS"]["total"] == 3 and bu["CSD"]["won"] == 1
    am = {x["account_manager"]: x for x in d["by_account_manager"]}
    assert am["Sari"]["won"] == 1 and am["Sari"]["pipeline"] == 1 and am["Rina"]["win_rate_percent"] == 100.0
    assert "(Belum ditentukan)" in am
    assert {x["year"] for x in d["by_year"]} == {2025, 2026}
    assert d["by_industry"][0]["total"] == 4 and d["top_customers"][0]["deals"] == 4
    assert d["top_partners"][0]["deals"] == 4
    assert [p["project_code"] for p in d["open_proposals"]] == ["C1"] and d["open_proposals"][0]["value"] == "5000000.00"


@pytest.mark.asyncio
async def test_money_hidden_without_financial_permission(client, admin, commercial, db, refs):
    await seed(client, admin, refs)
    visible = (await client.get(URL, headers=commercial)).json()["data"]
    async with without_grants(db, "COMMERCIAL_PARTNERSHIP_OFFICER", "financial.view"):
        response = await client.get(URL, headers=commercial)
    assert response.status_code == 200
    d = response.json()["data"]
    assert d["financial_visible"] is False and d["summary"]["won"] == 2
    for section, rows in visible.items():
        if isinstance(rows, list):
            assert d[section] == [
                {k: v for k, v in row.items() if k != "value" and not k.endswith("_value")}
                for row in rows
            ]
    for key in ("value", "_value", "avg_won"):
        assert key not in response.text.replace("conversion", "")


@pytest.mark.asyncio
async def test_filters_and_deleted(client, admin, commercial, refs):
    await seed(client, admin, refs)
    d = (await client.get(URL, params={"year": 2025}, headers=commercial)).json()["data"]
    assert d["summary"]["total_deals"] == 1 and d["summary"]["won"] == 1
    d = (await client.get(URL, params={"business_unit": "CSD"}, headers=commercial)).json()["data"]
    assert d["summary"]["total_deals"] == 1
    pid = (await client.get(URL, headers=commercial)).json()["data"]["open_proposals"][0]["id"]
    assert (await client.delete(f"/api/v1/projects/{pid}", headers=admin)).status_code in (200, 204)
    assert (await client.get(URL, headers=commercial)).json()["data"]["summary"]["pipeline"] == 0
