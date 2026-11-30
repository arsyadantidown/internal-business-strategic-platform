import csv
import re

from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from io import BytesIO, StringIO
from typing import Any
from zipfile import BadZipFile

from openpyxl import Workbook, load_workbook
from openpyxl.utils.exceptions import InvalidFileException


# Kolom yang berasal dari rumus Excel.
# Nilainya tidak di-import karena backend menghitung ulang.
CALCULATED_HEADERS = {
    "No",
    "Project Value (after tax)",
    "Progress Completion",
    "%",
    "Total Days",
    "Remaining Days",
    "Revenue",
    "Net Profit",
}
PORTFOLIO_TEMPLATE_HEADERS = [
    "No",
    "Customer",
    "Customer Size",
    "Revenue/Annual Sales/Annual Budget",
    "Customer Type",
    "Industry",
    "Location",
    "Legal Structure",
    "Opportunity",
    "Project Name",
    "Year",
    "Contract/PO Name",
    "Contract/PO Number",
    "Business Unit",
    "Project ID",
    "Project Value (before tax)",
    "Project Value (after tax)",
    "Carry Over Value",
    "Project Status",
    "Progress Completion ",
    "%",
    "Project Manager",
    "Account Manager",
    "Start Date",
    "End Date",
    "Total Days",
    "Remaining Days",
    "Project Objective",
    "Project Description",
    "Project Background",
    "Project Challenges",
    "Project Solution",
    "Is Featured",
    "Revenue",
    "COGS",
    "Operational Costs",
    "Net Profit",
    "Product Use",
    "Frontend",
    "Backend",
    "Data & Storage",
    "Partner",
    "Partner Role",
    "Partner Contribution",
    "Success Metric Value",
    "Success Metric Label",
    "Success Metric Sort Order",
]

# Mapping header Excel ke nama field internal backend.
COLUMN_MAP = {
    "Customer": "customer_name",
    "Customer Size": "customer_size",
    "Revenue/Annual Sales/Annual Budget": "annual_revenue",
    "Customer Type": "customer_type",
    "Industry": "industry",
    "Location": "customer_location",
    "Legal Structure": "legal_structure",
    "Opportunity": "opportunity",
    "Project Name": "project_name",
    "Year": "year",
    "Contract/PO Name": "contract_name",
    "Contract/PO Number": "contract_number",
    "Business Unit": "business_unit",
    "Project ID": "project_code",
    "Project Value (before tax)": "value_before_tax",
    "Carry Over Value": "carry_over_value",
    "Project Status": "project_status",
    "Project Manager": "project_manager",
    "Account Manager": "account_manager",
    "Start Date": "start_date",
    "End Date": "end_date",
    "Project Objective": "project_objective",
    "Project Description": "project_description",
    "Project Background": "project_background",
    "Project Challenges": "project_challenges",
    "Project Solution": "project_solution",
    "Is Featured": "is_featured",
    "Partner Role": "partner_roles",
    "Partner Contribution": "partner_contributions",
    "Success Metric Value": "success_metric_values",
    "Success Metric Label": "success_metric_labels",
    "Success Metric Sort Order": "success_metric_sort_orders",
    "COGS": "cogs",
    "Operational Costs": "operational_cost",
    "Product Use": "products",
    "Frontend": "frontend",
    "Backend": "backend",
    "Data & Storage": "data_storage",
    "Partner": "partners",
}


# Required fields untuk validasi preview awal.
# Validasi master data/database dilakukan terpisah.
REQUIRED_FIELDS = {
    "customer_name",
    "project_name",
    "year",
    "business_unit",
    "project_code",
    "value_before_tax",
    "project_status",
    "start_date",
    "end_date",
}


def normalize_text(value: Any) -> str | None:
    """
    Merapikan nilai teks dari Excel.

    - Menghapus spasi berlebih.
    - Mengubah newline menjadi spasi.
    - Mengembalikan None jika kosong.
    """
    if value is None:
        return None

    text = str(value).strip()

    if not text:
        return None

    return " ".join(text.split())


def extract_customer_size_code(
    value: Any,
) -> str | None:
    """
    Mengambil kode Tier dari Customer Size.

    Contoh:
    Tier 1 : Strategic/Enterprise (>1T)

    menjadi:
    TIER_1
    """
    text = normalize_text(value)

    if text is None:
        return None

    match = re.search(
        r"\bTier\s*(\d+)\b",
        text,
        flags=re.IGNORECASE,
    )

    if match:
        return f"TIER_{int(match.group(1))}"

    # Accept integral Excel numbers/text; the master lookup decides allowed tiers.
    if re.fullmatch(r"[0-9]+(?:\.0+)?", text):
        return f"TIER_{int(Decimal(text))}"
    return None


def split_multi_value(
    value: Any,
) -> list[str]:
    """
    Memisahkan cell multi-value berdasarkan koma.

    Tanda kutip digunakan agar koma di dalam nama item
    tidak dianggap sebagai separator.

    Contoh:
    '"Vue.js (Vue, Vue2, Vue3)", Nuxt 3 (JavaScript)'

    menjadi:
    [
        "Vue.js (Vue, Vue2, Vue3)",
        "Nuxt 3 (JavaScript)",
    ]
    """
    text = normalize_text(value)

    if text is None:
        return []

    reader = csv.reader(
        StringIO(text),
        skipinitialspace=True,
    )

    values = next(reader, [])

    return [
        normalized
        for item in values
        if (
            normalized := normalize_text(item)
        ) is not None
    ]

def split_pipe_value(
    value: Any,
    *,
    keep_empty: bool = False,
) -> list[str]:
    text = normalize_text(value)

    if text is None:
        return []

    values = [item.strip() for item in text.split("|")]

    if keep_empty:
        return values

    return [item for item in values if item]

def parse_boolean(value: Any) -> bool | str:
    if value is None or str(value).strip() == "":
        return False

    if isinstance(value, bool):
        return value

    normalized = str(value).strip().lower()

    if normalized in {"true", "1", "yes", "ya"}:
        return True

    if normalized in {"false", "0", "no", "tidak"}:
        return False

    return str(value).strip()

def parse_integer_values(value: Any) -> list[int | str | None]:
    values = split_pipe_value(value, keep_empty=True)
    result = []

    for item in values:
        if not item:
            result.append(None)
            continue

        try:
            result.append(int(item))
        except ValueError:
            result.append(item)

    return result

def normalize_excel_date(
    value: Any,
):
    """
    Mengubah datetime hasil pembacaan Excel menjadi date.
    """
    if isinstance(value, datetime):
        return value.date()

    return value


def normalize_year(
    value: Any,
):
    """
    Excel dapat membaca tahun sebagai float,
    misalnya 2026.0.

    Fungsi ini mengubahnya menjadi integer 2026.
    """
    if (
        isinstance(value, float)
        and value.is_integer()
    ):
        return int(value)

    return value


def normalize_decimal(
    value: Any,
) -> Decimal | str | None:
    """
    Mengubah nilai financial menjadi Decimal.

    Cell kosong menjadi None; input tidak valid dipertahankan untuk error per baris.
    """
    if value is None:
        return None

    if (
        isinstance(value, str)
        and not value.strip()
    ):
        return None

    try:
        number = Decimal(str(value))
        if number.is_finite():
            return number
    except (InvalidOperation, ValueError):
        pass
    # Keep invalid/non-finite input JSON-safe instead of silently defaulting it.
    return str(value).strip()


def parse_portfolio_row(
    headers: list[Any],
    row: list[Any],
    row_number: int,
) -> dict:
    """
    Mengubah satu baris Excel menjadi struktur data internal
    untuk proses import preview.

    Kolom hasil perhitungan Excel diabaikan.
    """
    data: dict[str, Any] = {}

    for header, value in zip(
        headers,
        row,
    ):
        normalized_header = normalize_text(
            header
        )

        if normalized_header is None:
            continue

        # Kolom formula Excel tidak digunakan.
        if normalized_header in CALCULATED_HEADERS:
            continue

        field_name = COLUMN_MAP.get(
            normalized_header
        )

        # Header yang belum dikenal sementara diabaikan.
        if field_name is None:
            continue

        data[field_name] = value

    text_fields = {
        "customer_name",
        "annual_revenue",
        "customer_type",
        "industry",
        "customer_location",
        "legal_structure",
        "opportunity",
        "project_name",
        "contract_name",
        "contract_number",
        "business_unit",
        "project_code",
        "project_status",
        "project_manager",
        "account_manager",
        "project_objective",
        "project_description",
        "project_background",
        "project_challenges",
        "project_solution",
    }

    for field in text_fields:
        if field in data:
            data[field] = normalize_text(
                data[field]
            )

    data["customer_size"] = normalize_text(data.get("customer_size"))
    data["customer_size_code"] = extract_customer_size_code(data["customer_size"])

    data["year"] = normalize_year(
        data.get("year")
    )

    data["start_date"] = normalize_excel_date(
        data.get("start_date")
    )

    data["end_date"] = normalize_excel_date(
        data.get("end_date")
    )

    data["value_before_tax"] = normalize_decimal(
        data.get("value_before_tax")
    )

    data["carry_over_value"] = normalize_decimal(
        data.get("carry_over_value")
    )

    data["cogs"] = normalize_decimal(
        data.get("cogs")
    )

    data["operational_cost"] = normalize_decimal(
        data.get("operational_cost")
    )

    data["products"] = split_multi_value(
        data.get("products")
    )

    data["frontend"] = split_multi_value(
        data.get("frontend")
    )

    data["backend"] = split_multi_value(
        data.get("backend")
    )

    data["data_storage"] = split_multi_value(
        data.get("data_storage")
    )

    # Project fields
    data["is_featured"] = parse_boolean(
        data.get("is_featured")
    )

    # Partner fields
    partner_names = split_pipe_value(
        data.get("partners"),
        keep_empty=True,
    )

    partner_roles = split_pipe_value(
        data.get("partner_roles"),
        keep_empty=True,
    )

    partner_contributions = split_pipe_value(
        data.get("partner_contributions"),
        keep_empty=True,
    )

    data["partners"] = []

    parse_errors = []

    if partner_names:
        if len(partner_names) != len(partner_roles):
            parse_errors.append({
                "field": "partner_role",
                "code": "INVALID_PARTNER_COUNT",
                "message": (
                    "Jumlah Partner dan Partner Role harus sama."
                ),
            })

        elif (
            partner_contributions
            and len(partner_names) != len(partner_contributions)
        ):
            parse_errors.append({
                "field": "partner_contribution",
                "code": "INVALID_PARTNER_COUNT",
                "message": (
                    "Jumlah Partner dan Partner Contribution harus sama."
                ),
            })

        else:
            for index, (name, role) in enumerate(
                zip(partner_names, partner_roles)
            ):
                # Kedua kolom kosong: abaikan slot.
                if not name and not role:
                    continue

                # Salah satu kosong: error.
                if not name or not role:
                    parse_errors.append({
                        "field": "partners",
                        "code": "EMPTY_PARTNER_VALUE",
                        "message": (
                            f"Partner dan Partner Role ke-{index + 1} "
                            "harus diisi berpasangan."
                        ),
                    })
                    continue

                contribution = (
                    partner_contributions[index] or None
                    if partner_contributions
                    else None
                )

                data["partners"].append({
                    "partner_name": name,
                    "partner_role": role.lower(),
                    "partner_contribution": contribution,
                })

    elif partner_roles or partner_contributions:
        parse_errors.append({
            "field": "partners",
            "code": "PARTNER_NAME_REQUIRED",
            "message": (
                "Partner wajib diisi jika Partner Role "
                "atau Contribution diisi."
            ),
        })

    # Success Metrics fields
    metric_values = split_pipe_value(
        data.get("success_metric_values"),
        keep_empty=True,
    )

    metric_labels = split_pipe_value(
        data.get("success_metric_labels"),
        keep_empty=True,
    )

    metric_orders = parse_integer_values(
        data.get("success_metric_sort_orders")
    )

    data["success_metrics"] = []
    if len(metric_values) != len(metric_labels):
        parse_errors.append({
            "field": "success_metrics",
            "code": "INVALID_SUCCESS_METRIC_COUNT",
            "message": (
                "Jumlah Success Metric Value dan Label harus sama."
            ),
        })

    elif metric_orders and len(metric_orders) != len(metric_values):
        parse_errors.append({
            "field": "success_metric_sort_order",
            "code": "INVALID_SUCCESS_METRIC_COUNT",
            "message": (
                "Jumlah Success Metric Sort Order harus sama "
                "dengan jumlah Success Metric Value."
            ),
        })

    else:
        for index, (value, label) in enumerate(
            zip(metric_values, metric_labels)
        ):
            if not value and not label:
                continue

            if not value or not label:
                parse_errors.append({
                    "field": "success_metrics",
                    "code": "EMPTY_SUCCESS_METRIC",
                    "message": (
                        f"Success Metric Value dan Label "
                        f"ke-{index + 1} harus diisi berpasangan."
                    ),
                })
                continue

            sort_order = (
                metric_orders[index]
                if metric_orders and metric_orders[index] is not None
                else len(data["success_metrics"])
            )

            data["success_metrics"].append({
                "success_metric_value": value,
                "success_metric_label": label,
                "sort_order": sort_order,
            })

        if len(data["success_metrics"]) > 20:
            parse_errors.append({
                "field": "success_metrics",
                "code": "MAX_SUCCESS_METRICS",
                "message": "Maksimal 20 success metrics per project.",
            })
    data["_parse_errors"] = parse_errors

    # Nomor baris Excel asli untuk error preview.
    data["source_row"] = row_number

    return data


def validate_portfolio_row(
    data: dict,
) -> list[dict[str, str]]:
    """
    Melakukan validasi dasar satu baris hasil parsing Excel.

    Belum melakukan query ke database.
    """
    errors: list[dict[str, str]] = list(
        data.get("_parse_errors", [])
    )

    for index, metric in enumerate(data.get("success_metrics", [])):
        if len(metric["success_metric_value"]) > 50:
            errors.append({
                "field": "success_metric_value",
                "code": "MAX_LENGTH",
                "message": f"Success Metric Value ke-{index + 1} maksimal 50 karakter.",
            })

        if len(metric["success_metric_label"]) > 150:
            errors.append({
                "field": "success_metric_label",
                "code": "MAX_LENGTH",
                "message": f"Success Metric Label ke-{index + 1} maksimal 150 karakter.",
            })

    for index, partner in enumerate(data.get("partners", [])):
        contribution = partner.get("partner_contribution")

        if contribution and len(contribution) > 150:
            errors.append({
                "field": "partner_contribution",
                "code": "MAX_LENGTH",
                "message": (
                    f"Partner Contribution ke-{index + 1} "
                    "maksimal 150 karakter."
                ),
            })

    for field in REQUIRED_FIELDS:
        value = data.get(field)

        if (
            value is None
            or value == ""
        ):
            errors.append(
                {
                    "field": field,
                    "code": "REQUIRED_FIELD",
                    "message": (
                        f"{field} wajib diisi"
                    ),
                }
            )

    if data.get("customer_size") and not data.get("customer_size_code"):
        errors.append({
            "field": "customer_size",
            "code": "INVALID_CUSTOMER_SIZE",
            "message": "Customer Size harus berupa angka Tier bulat atau teks Tier N.",
        })

    for field in ("value_before_tax", "carry_over_value", "cogs", "operational_cost"):
        value = data.get(field)
        if value is not None and not isinstance(value, Decimal):
            errors.append({
                "field": field,
                "code": "INVALID_NUMBER",
                "message": f"{field} harus berupa angka yang valid.",
            })

    year = data.get("year")

    if (
        not isinstance(year, int)
        or isinstance(year, bool)
        or not 1900 <= year <= 2200
    ):
        errors.append({
            "field": "year",
            "code": "INVALID_YEAR",
            "message": "Year harus berupa integer antara 1900 sampai 2200.",
        })

    value_before_tax = data.get(
        "value_before_tax"
    )

    if (
        isinstance(value_before_tax, Decimal)
        and value_before_tax.is_finite()
        and value_before_tax < Decimal("0")
    ):
        errors.append(
            {
                "field": "value_before_tax",
                "code": "INVALID_VALUE",
                "message": (
                    "value_before_tax "
                    "tidak boleh negatif"
                ),
            }
        )

    start_date = data.get(
        "start_date"
    )

    end_date = data.get(
        "end_date"
    )

    if (
        start_date is not None
        and not isinstance(
            start_date,
            date,
        )
    ):
        errors.append(
            {
                "field": "start_date",
                "code": "INVALID_DATE",
                "message": (
                    "start_date tidak valid"
                ),
            }
        )

    if (
        end_date is not None
        and not isinstance(
            end_date,
            date,
        )
    ):
        errors.append(
            {
                "field": "end_date",
                "code": "INVALID_DATE",
                "message": (
                    "end_date tidak valid"
                ),
            }
        )

    if (
        isinstance(start_date, date)
        and isinstance(end_date, date)
        and end_date <= start_date
    ):
        errors.append(
            {
                "field": "end_date",
                "code": "INVALID_DATE_RANGE",
                "message": (
                    "end_date harus setelah "
                    "start_date"
                ),
            }
        )

    # Validate is_featured
    if data.get("is_featured") is not None:
        if not isinstance(data["is_featured"], bool):
            errors.append({
                "field": "is_featured",
                "code": "INVALID_BOOLEAN",
                "message": "Is Featured harus bernilai TRUE atau FALSE.",
            })

    # Validate partner roles
    for index, partner in enumerate(data.get("partners", [])):
        if partner["partner_role"] not in {"principal", "vendor"}:
            errors.append({
                "field": "partner_role",
                "code": "INVALID_PARTNER_ROLE",
                "message": (
                    f"Partner Role ke-{index + 1} harus principal atau vendor."
                ),
            })

    # Validate success metric sort order
    for index, metric in enumerate(data.get("success_metrics", [])):
        order = metric["sort_order"]

        if (
            not isinstance(order, int)
            or isinstance(order, bool)
            or not 0 <= order <= 32767
        ):
            errors.append({
                "field": "success_metric_sort_order",
                "code": "INVALID_SORT_ORDER",
                "message": (
                    f"Success Metric Sort Order ke-{index + 1} "
                    "harus berupa integer antara 0 sampai 32767."
                ),
            })

    return errors


def validate_import_rows(
    rows: list[dict],
) -> dict:
    """
    Memvalidasi seluruh baris hasil parsing Excel.

    Project ID yang muncul lebih dari sekali dalam file
    ditandai error tanpa membedakan huruf besar/kecil.
    """
    project_code_rows: dict[
        str,
        list[int],
    ] = {}

    for index, row in enumerate(rows):
        project_code = normalize_text(
            row.get("project_code")
        )

        if project_code is None:
            continue

        key = project_code.casefold()

        project_code_rows.setdefault(
            key,
            [],
        ).append(index)

    duplicate_indexes: set[int] = set()

    for indexes in (
        project_code_rows.values()
    ):
        if len(indexes) > 1:
            duplicate_indexes.update(
                indexes
            )

    preview_rows = []

    valid_rows = 0
    invalid_rows = 0

    for index, row in enumerate(rows):
        errors = validate_portfolio_row(
            row
        )

        warnings: list[
            dict[str, str]
        ] = []

        if index in duplicate_indexes:
            errors.append(
                {
                    "field": "project_code",
                    "code": (
                        "DUPLICATE_PROJECT_CODE"
                    ),
                    "message": (
                        "Project ID muncul lebih "
                        "dari sekali di file"
                    ),
                }
            )

        is_valid = len(errors) == 0

        if is_valid:
            valid_rows += 1
        else:
            invalid_rows += 1

        preview_rows.append(
            {
                "row": row.get(
                    "source_row"
                ),
                "valid": is_valid,
                "data": row,
                "errors": errors,
                "warnings": warnings,
            }
        )

    return {
        "total_rows": len(rows),
        "valid_rows": valid_rows,
        "invalid_rows": invalid_rows,
        "rows": preview_rows,
    }


def is_empty_excel_row(
    row: tuple[Any, ...],
) -> bool:
    """
    Mengecek apakah seluruh cell dalam satu baris Excel kosong.

    Ini penting karena workbook dapat memiliki max_row besar
    hanya karena formatting.
    """
    return all(
        normalize_text(value) is None
        for value in row
    )


def read_portfolio_workbook(
    file_content: bytes,
    sheet_name: str = "Sheet1",
) -> dict:
    """
    Membaca workbook Portfolio dari file .xlsx.

    Aturan:
    - Sheet utama: Sheet1
    - Header: baris 2
    - Data: mulai baris 3
    - Baris kosong diabaikan
    - Setiap row diparse dengan parse_portfolio_row()
    - Hasil akhir divalidasi untuk preview
    """
    try:
        workbook = load_workbook(
            filename=BytesIO(
                file_content
            ),
            read_only=True,
            data_only=False,
        )

    except (
        InvalidFileException,
        BadZipFile,
        OSError,
        ValueError,
    ) as exc:
        raise ValueError(
            "File Excel tidak valid "
            "atau tidak dapat dibaca"
        ) from exc

    if (
        sheet_name
        not in workbook.sheetnames
    ):
        workbook.close()

        raise ValueError(
            f"Sheet '{sheet_name}' "
            "tidak ditemukan"
        )

    worksheet = workbook[
        sheet_name
    ]

    # Header berada di baris 2.
    headers = [
        cell.value
        for cell in worksheet[2]
    ]

    if not any(
        normalize_text(header)
        for header in headers
    ):
        workbook.close()

        raise ValueError(
            "Header Excel pada baris 2 "
            "tidak ditemukan"
        )

    rows = []

    # Data dimulai dari baris 3.
    for row_number, row in enumerate(
        worksheet.iter_rows(
            min_row=3,
            max_col=len(headers),
            values_only=True,
        ),
        start=3,
    ):
        if is_empty_excel_row(row):
            continue

        parsed_row = parse_portfolio_row(
            headers=headers,
            row=list(row),
            row_number=row_number,
        )

        rows.append(
            parsed_row
        )

    workbook.close()

    return validate_import_rows(
        rows
    )
def build_portfolio_import_template() -> bytes:
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "Sheet1"

    worksheet["A1"] = "Customer Perspective"
    worksheet["I1"] = "Project Perspective"
    worksheet["AH1"] = "Financial Perspective"
    worksheet["AL1"] = "Tech Stack"
    worksheet["AP1"] = "Partner Perspective"
    worksheet["AS1"] = "Success Metrics"

    worksheet.merge_cells("A1:H1")
    worksheet.merge_cells("I1:AG1")
    worksheet.merge_cells("AH1:AK1")
    worksheet.merge_cells("AL1:AO1")
    worksheet.merge_cells("AP1:AR1")
    worksheet.merge_cells("AS1:AU1")

    for column_index, header in enumerate(
        PORTFOLIO_TEMPLATE_HEADERS,
        start=1,
    ):
        worksheet.cell(
            row=2,
            column=column_index,
            value=header,
        )

    worksheet.freeze_panes = "A3"

    output = BytesIO()
    workbook.save(output)
    workbook.close()

    return output.getvalue()