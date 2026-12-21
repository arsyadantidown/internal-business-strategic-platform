from datetime import datetime, timedelta, timezone

from app.api.partnership_export.repository import PartnershipExportRepository
from app.api.partnerships.repository import PartnershipRepository
from app.api.partnerships.usecase import PartnershipUseCase
from app.lib.partnership_export import build_partnership_export

WIB = timezone(timedelta(hours=7))


class PartnershipExportUseCase:
    def __init__(
        self,
        repository: PartnershipExportRepository,
        partnership_use_case: PartnershipUseCase,
    ):
        self.repository = repository
        # Dipakai hanya untuk menghitung completion status dengan aturan
        # yang sama persis dengan list/detail partnership (tidak diubah).
        self.partnership_use_case = partnership_use_case

    async def export(
        self,
        search: str | None = None,
        include_inactive: bool = False,
        completion_status: str | None = None,
    ) -> tuple[bytes, str]:
        partnerships = await self.repository.get_for_export(
            search=search,
            include_inactive=include_inactive,
        )

        rows = []
        for partnership in partnerships:
            completion = self.partnership_use_case.get_completion_status(
                partnership
            )
            if (
                completion_status
                and completion["status"] != completion_status
            ):
                continue
            rows.append((partnership, completion))

        now = datetime.now(WIB)
        content = build_partnership_export(rows, tz=WIB)
        filename = f"partnerships_{now:%Y%m%d_%H%M}.xlsx"
        return content, filename


def build_use_case(db) -> PartnershipExportUseCase:
    return PartnershipExportUseCase(
        PartnershipExportRepository(db),
        PartnershipUseCase(PartnershipRepository(db)),
    )
