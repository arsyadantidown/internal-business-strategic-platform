"""Aturan permission turunan: role yang punya `<modul>.manage` otomatis boleh `<modul>.view`.

Contoh: `portfolio.manage` (tambah/ubah/hapus) juga boleh GET yang butuh `portfolio.view`.
Berlaku untuk semua modul (portfolio, partnership, dst.).
"""

from collections.abc import Iterable

VIEW_SUFFIX = ".view"
MANAGE_SUFFIX = ".manage"


def accepted_codes(permission_code: str) -> list[str]:
    """Daftar kode yang boleh memenuhi permission yang diminta.

    `portfolio.view` -> ["portfolio.view", "portfolio.manage"]; kode lain tetap persis.
    """
    if permission_code.endswith(VIEW_SUFFIX):
        module = permission_code[: -len(VIEW_SUFFIX)]
        return [permission_code, f"{module}{MANAGE_SUFFIX}"]
    return [permission_code]


def expand_permissions(codes: Iterable[str]) -> list[str]:
    """Tambahkan `<modul>.view` untuk setiap `<modul>.manage` (untuk response /me)."""
    result = set(codes)
    for code in list(result):
        if code.endswith(MANAGE_SUFFIX):
            result.add(f"{code[: -len(MANAGE_SUFFIX)]}{VIEW_SUFFIX}")
    return sorted(result)
