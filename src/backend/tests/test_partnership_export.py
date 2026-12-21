"""GET /partnerships/export: file Excel (.xlsx) berisi data partnership."""

import uuid
from datetime import date, datetime
from io import BytesIO

import pytest
from openpyxl import load_workbook
from sqlalchemy import select, text

from app.lib.partnership_export import (
    CONTRACT_HEADERS,
    INITIATIVE_HEADERS,
    PARTNERSHIP_HEADERS,
    XLSX_MEDIA_TYPE,
)
from tests.test_projects import create, project_payload

URL = "/api/v1/partnerships/export"
PARTNERSHIPS_URL = "/api/v1/partnerships"


@pytest.fixture(autouse=True)
async def clean_partnership_tables(db):
    await db.execute(
        text(
            "TRUNCATE partnership_initiatives, partnership_documents, "
            "partnership_contract_periods, partnership_contacts, partnerships CASCADE"
        )
    )
    await db.commit()


@pytest.fixture
async def partnership_admin(db, admin):
    """Seed belum memetakan partnership.* ke role mana pun, jadi untuk tes ini
    SUPER_ADMIN diberi partnership.manage langsung di database tes."""
    await db.execute(
        text(
            "INSERT INTO role_permissions (role_id, permission_id) "
            "SELECT r.id, p.id FROM roles r, permissions p "
            "WHERE r.code = 'SUPER_ADMIN' AND p.code = 'partnership.manage' "
            "ON CONFLICT DO NOTHING"
        )
    )
    await db.commit()
    return admin


async def partner_type_id(db, code):
    from app.models.partner_type_model import PartnerType

    return str(
        (
            await db.execute(
                select(PartnerType.id).where(PartnerType.partner_type_code == code)
            )
        ).scalar_one()
    )


async def create_partnership(client, headers, body):
    response = await client.post(PARTNERSHIPS_URL, json=body, headers=headers)
    assert response.status_code in (200, 201), response.text
    return response.json()["data"]["id"]


def base_body(type_id, brand, **extra):
    body = {
        "partner_type_id": type_id,
        "company_brand": brand,
        "company_legal_name": f"PT {brand} {uuid.uuid4().hex[:6]}",
        "register_status": "Complete",
        "primary_contact": {"name": f"Kontak {brand}", "email": "a@example.com"},
    }
    body.update(extra)
    return body


@pytest.fixture
async def seeded(client, db, partnership_admin, refs):
    """Technology (lengkap, NDA, 2 periode kontrak) + Reseller (1 inisiatif)
    + Distributor (tidak lengkap, product kosong)."""
    from app.models.customer_model import Customer

    tech = await create_partnership(
        client,
        partnership_admin,
        base_body(
            await partner_type_id(db, "TECHNOLOGY_PARTNER"),
            "Alpha Tech",
            business_description="Vendor cloud",
            core_solution_category="Cloud",
            partner_label="Gold",
            city="Jakarta",
            secondary_contact={"name": "Budi", "position": "Sales"},
            contract_periods=[
                {
                    "start_date": "2024-01-01",
                    "end_date": "2025-01-01",
                    "contract_type": "NEW",
                    "exclusivity_status": "NON_EXCLUSIVE",
                }
            ],
            documents=[{"document_type": "NDA", "file_url": "https://example.com/nda.pdf"}],
        ),
    )
    # Periode perpanjangan ditambahkan langsung ke DB (POST hanya menerima 1 periode awal).
    await db.execute(
        text(
            "INSERT INTO partnership_contract_periods "
            "(id, partnership_id, start_date, end_date, contract_type, exclusivity_status) "
            "VALUES (:id, :pid, '2025-01-01', '2028-01-01', 'RENEWAL', 'EXCLUSIVE')"
        ),
        {"id": uuid.uuid4(), "pid": uuid.UUID(tech)},
    )
    await db.commit()

    response = await create(client, partnership_admin, project_payload(refs, code="EXP_1"))
    assert response.status_code in (200, 201), response.text
    project_id = response.json()["data"]["id"]
    customer_id = (
        await db.execute(select(Customer.id).where(Customer.project_id == uuid.UUID(project_id)))
    ).scalar_one()

    await create_partnership(
        client,
        partnership_admin,
        base_body(
            await partner_type_id(db, "RESELLER_PARTNER"),
            "Beta Reseller",
            business_description="Reseller lokal",
            initiatives=[
                {
                    "project_id": project_id,
                    "product_id": refs["products"][0],
                    "end_user_id": str(customer_id),
                    "contract_lead": "BANGUNINDO",
                }
            ],
        ),
    )
    await create_partnership(
        client,
        partnership_admin,
        base_body(await partner_type_id(db, "TECHNOLOGY_DISTRIBUTOR"), "Gamma Distributor"),
    )


def open_xlsx(response):
    assert response.status_code == 200, response.text
    assert response.headers["content-type"] == XLSX_MEDIA_TYPE
    assert response.headers["content-disposition"].startswith('attachment; filename="partnerships_')
    return load_workbook(BytesIO(response.content))


def header(sheet):
    return [cell.value for cell in sheet[1]]


def rows_as_dicts(sheet):
    keys = header(sheet)
    return [dict(zip(keys, row)) for row in sheet.iter_rows(min_row=2, values_only=True)]


async def test_export_all_has_three_sheets_and_data(client, partnership_admin, seeded):
    workbook = open_xlsx(await client.get(URL, headers=partnership_admin))
    assert workbook.sheetnames == ["Partnerships", "Initiatives", "Contract History"]
    assert header(workbook["Partnerships"]) == PARTNERSHIP_HEADERS
    assert header(workbook["Initiatives"]) == INITIATIVE_HEADERS
    assert header(workbook["Contract History"]) == CONTRACT_HEADERS

    rows = rows_as_dicts(workbook["Partnerships"])
    assert [row["Company Brand"] for row in rows] == ["Alpha Tech", "Beta Reseller", "Gamma Distributor"]

    alpha = rows[0]
    assert alpha["No"] == 1
    assert alpha["Partner Category"] == "Product Partner"
    assert alpha["Partner Type"] == "Technology Partner"
    assert alpha["City"] == "Jakarta"
    assert alpha["Active"] == "Yes"
    assert alpha["Completion Status"] == "COMPLETE"
    assert alpha["Primary Contact Name"] == "Kontak Alpha Tech"
    assert alpha["Secondary Contact Name"] == "Budi"
    assert alpha["Secondary Contact Position"] == "Sales"
    # Kontrak terbaru = periode dengan start_date paling akhir.
    assert alpha["Latest Contract Start Date"] == datetime(2025, 1, 1)
    assert alpha["Latest Contract End Date"] == datetime(2028, 1, 1)
    assert alpha["Latest Contract New/Renewal"] == "Renewal"
    assert alpha["Latest Contract Exclusivity"] == "Exclusive"
    assert alpha["NDA"] == "Yes"
    assert alpha["PKS"] == "No"
    assert isinstance(alpha["Created At (WIB)"], datetime)

    gamma = rows[2]
    assert gamma["Completion Status"] == "INCOMPLETE"
    assert "partner_identity.product" in gamma["Missing Fields"]
    assert gamma["Latest Contract Start Date"] is None

    initiatives = rows_as_dicts(workbook["Initiatives"])
    assert len(initiatives) == 1
    assert initiatives[0]["Company Brand"] == "Beta Reseller"
    assert initiatives[0]["Project Code"] == "EXP_1"
    assert initiatives[0]["End User"] == "PT Bank Mandiri"
    assert initiatives[0]["Contract Lead"] == "Bangunindo"

    contracts = rows_as_dicts(workbook["Contract History"])
    assert [(row["Company Brand"], row["New/Renewal"]) for row in contracts] == [
        ("Alpha Tech", "New"),
        ("Alpha Tech", "Renewal"),
    ]
    assert contracts[0]["Exclusivity"] == "Non Exclusive"


async def test_export_search_filter(client, partnership_admin, seeded):
    workbook = open_xlsx(await client.get(URL, params={"search": "beta"}, headers=partnership_admin))
    assert [row["Company Brand"] for row in rows_as_dicts(workbook["Partnerships"])] == ["Beta Reseller"]


async def test_export_completion_status_filter(client, partnership_admin, seeded):
    workbook = open_xlsx(
        await client.get(URL, params={"completion_status": "INCOMPLETE"}, headers=partnership_admin)
    )
    assert [row["Company Brand"] for row in rows_as_dicts(workbook["Partnerships"])] == ["Gamma Distributor"]


async def test_export_empty_returns_header_only(client, partnership_admin):
    workbook = open_xlsx(await client.get(URL, headers=partnership_admin))
    assert workbook["Partnerships"].max_row == 1
    assert header(workbook["Partnerships"]) == PARTNERSHIP_HEADERS


async def test_export_formula_like_text_stays_text(client, db, partnership_admin):
    await create_partnership(
        client,
        partnership_admin,
        base_body(
            await partner_type_id(db, "RESELLER_PARTNER"),
            "=HYPERLINK(\"http://evil\")",
        ),
    )
    workbook = open_xlsx(await client.get(URL, headers=partnership_admin))
    cell = workbook["Partnerships"]["B2"]
    assert cell.data_type == "s"
    assert cell.value == "=HYPERLINK(\"http://evil\")"


async def test_export_invalid_completion_status_is_422(client, partnership_admin):
    response = await client.get(URL, params={"completion_status": "DONE"}, headers=partnership_admin)
    assert response.status_code == 422


async def test_export_requires_manage_permission(client, engineer, commercial):
    # Role tanpa partnership.manage (sesuai seed saat ini) ditolak.
    for headers in (engineer, commercial):
        response = await client.get(URL, headers=headers)
        assert response.status_code == 403, response.text


async def test_export_requires_login(client):
    # Tanpa token: ditolak oleh HTTPBearer (sama seperti tes project).
    response = await client.get(URL)
    assert response.status_code in (401, 403)
