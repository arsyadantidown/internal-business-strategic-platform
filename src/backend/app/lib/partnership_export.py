"""Builder file Excel untuk export partnership (GET /partnerships/export).

File berisi 3 sheet:
- Partnerships      : 1 baris = 1 partnership
- Initiatives       : 1 baris = 1 inisiatif (project/product/end user)
- Contract History  : 1 baris = 1 periode kontrak
"""

from datetime import date, datetime, timezone
from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

XLSX_MEDIA_TYPE = (
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)

DATE_FORMAT = "DD-MM-YYYY"
DATETIME_FORMAT = "DD-MM-YYYY HH:MM"
MAX_COLUMN_WIDTH = 50
HEADER_FONT = Font(bold=True, color="FFFFFF")
HEADER_FILL = PatternFill("solid", fgColor="1F4E78")

PARTNERSHIP_HEADERS = [
    "No",
    "Company Brand",
    "Company Legal Name",
    "Partner Category",
    "Partner Type",
    "City",
    "Country",
    "Website",
    "Register Status",
    "Active",
    "Completion Status",
    "Missing Fields",
    "Business Description",
    "Core Solution Category",
    "Partner Label",
    "Product",
    "Primary Contact Name",
    "Primary Contact Honorific",
    "Primary Contact Position",
    "Primary Contact Phone",
    "Primary Contact Email",
    "Secondary Contact Name",
    "Secondary Contact Honorific",
    "Secondary Contact Position",
    "Secondary Contact Phone",
    "Secondary Contact Email",
    "Latest Contract Start Date",
    "Latest Contract End Date",
    "Latest Contract New/Renewal",
    "Latest Contract Exclusivity",
    "NDA",
    "PKS",
    "Folder Link",
    "Created At (WIB)",
    "Updated At (WIB)",
]

INITIATIVE_HEADERS = [
    "No",
    "Company Brand",
    "Partner Type",
    "Project Code",
    "Project Name",
    "Product",
    "End User",
    "Contract Lead",
]

CONTRACT_HEADERS = [
    "No",
    "Company Brand",
    "Partner Type",
    "Start Date",
    "End Date",
    "New/Renewal",
    "Exclusivity",
]

# Karakter awal yang membuat Excel menganggap teks sebagai rumus.
FORMULA_PREFIXES = ("=", "+", "-", "@")


def humanize(code: str | None) -> str | None:
    """NON_EXCLUSIVE -> Non Exclusive, BANGUNINDO -> Bangunindo."""
    if not code:
        return None
    return code.replace("_", " ").title()


def yes_no(value: bool) -> str:
    return "Yes" if value else "No"


def _to_local_naive(value: datetime, tz) -> datetime:
    # Excel tidak mendukung datetime dengan timezone.
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(tz).replace(tzinfo=None)


def _write_row(worksheet, values, tz) -> None:
    worksheet.append(
        [
            _to_local_naive(value, tz) if isinstance(value, datetime) else value
            for value in values
        ]
    )
    for cell in worksheet[worksheet.max_row]:
        value = cell.value
        if isinstance(value, datetime):
            cell.number_format = DATETIME_FORMAT
        elif isinstance(value, date):
            cell.number_format = DATE_FORMAT
        elif isinstance(value, str) and value.startswith(FORMULA_PREFIXES):
            # Simpan sebagai teks biasa, jangan dijalankan sebagai rumus.
            cell.data_type = "s"


def _new_sheet(workbook, title, headers, *, first=False):
    worksheet = workbook.active if first else workbook.create_sheet()
    worksheet.title = title
    worksheet.append(headers)
    for cell in worksheet[1]:
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(vertical="center", wrap_text=True)
    worksheet.freeze_panes = "A2"
    return worksheet


def _finish_sheet(worksheet) -> None:
    last_column = get_column_letter(worksheet.max_column)
    worksheet.auto_filter.ref = f"A1:{last_column}{worksheet.max_row}"
    for column_cells in worksheet.columns:
        longest = 0
        for cell in column_cells:
            if cell.value is None:
                continue
            if isinstance(cell.value, datetime):
                length = 16
            elif isinstance(cell.value, date):
                length = 10
            else:
                length = max(len(line) for line in str(cell.value).splitlines() or [""])
            longest = max(longest, length)
        letter = column_cells[0].column_letter
        worksheet.column_dimensions[letter].width = min(longest + 2, MAX_COLUMN_WIDTH)


def _latest_period(partnership):
    periods = list(partnership.contract_periods)
    if not periods:
        return None
    return max(periods, key=lambda period: period.start_date)


def _contact(partnership, contact_type):
    return next(
        (
            contact
            for contact in partnership.contacts
            if contact.contact_type == contact_type
        ),
        None,
    )


def _contact_values(contact):
    if contact is None:
        return [None] * 5
    return [
        contact.name,
        contact.honorific,
        contact.position,
        contact.phone_number,
        contact.email,
    ]


def build_partnership_export(rows, tz=timezone.utc) -> bytes:
    """rows = list of (partnership, completion_status_dict)."""
    workbook = Workbook()
    partnerships_sheet = _new_sheet(
        workbook, "Partnerships", PARTNERSHIP_HEADERS, first=True
    )
    initiatives_sheet = _new_sheet(workbook, "Initiatives", INITIATIVE_HEADERS)
    contracts_sheet = _new_sheet(workbook, "Contract History", CONTRACT_HEADERS)

    initiative_no = 0
    contract_no = 0

    for index, (partnership, completion) in enumerate(rows, start=1):
        partner_type = partnership.partner_type
        partner_category = partner_type.partner_category if partner_type else None
        type_name = partner_type.partner_type_name if partner_type else None
        latest = _latest_period(partnership)
        document_types = {doc.document_type for doc in partnership.documents}

        _write_row(
            partnerships_sheet,
            [
                index,
                partnership.company_brand,
                partnership.company_legal_name,
                partner_category.partner_category_name if partner_category else None,
                type_name,
                partnership.city,
                partnership.country,
                partnership.website,
                partnership.register_status,
                yes_no(bool(partnership.partner and partnership.partner.is_active)),
                completion["status"],
                ", ".join(completion["missing_fields"]) or None,
                partnership.business_description,
                partnership.core_solution_category,
                partnership.partner_label,
                partnership.product,
                *_contact_values(_contact(partnership, "PRIMARY")),
                *_contact_values(_contact(partnership, "SECONDARY")),
                latest.start_date if latest else None,
                latest.end_date if latest else None,
                humanize(latest.contract_type) if latest else None,
                humanize(latest.exclusivity_status) if latest else None,
                yes_no("NDA" in document_types),
                yes_no("PKS" in document_types),
                partnership.folder_link,
                partnership.created_at,
                partnership.updated_at,
            ],
            tz,
        )

        for initiative in partnership.initiatives:
            initiative_no += 1
            project = initiative.project
            _write_row(
                initiatives_sheet,
                [
                    initiative_no,
                    partnership.company_brand,
                    type_name,
                    project.project_code if project else None,
                    project.project_name if project else None,
                    initiative.product.product_name if initiative.product else None,
                    initiative.end_user.customer_name if initiative.end_user else None,
                    humanize(initiative.contract_lead),
                ],
                tz,
            )

        for period in partnership.contract_periods:
            contract_no += 1
            _write_row(
                contracts_sheet,
                [
                    contract_no,
                    partnership.company_brand,
                    type_name,
                    period.start_date,
                    period.end_date,
                    humanize(period.contract_type),
                    humanize(period.exclusivity_status),
                ],
                tz,
            )

    for worksheet in (partnerships_sheet, initiatives_sheet, contracts_sheet):
        _finish_sheet(worksheet)

    buffer = BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()
