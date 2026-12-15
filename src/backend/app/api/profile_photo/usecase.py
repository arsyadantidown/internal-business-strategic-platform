"""Foto profil user yang sedang login.

File disimpan di bucket GCS privat; database hanya menyimpan kunci file-nya (`users.photo_key`).
Link untuk menampilkan foto dibuat baru setiap diminta, karena signed URL cepat kedaluwarsa."""

import logging
import uuid
from typing import BinaryIO

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.projects.file_rules import MB, detect_mime
from app.core.gcs import ObjectStorage, StorageError
from app.models.user_model import User

logger = logging.getLogger(__name__)

MAX_PHOTO_BYTES = 2 * MB  # sama dengan batas di FE
ALLOWED_PHOTO_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}


async def get_photo_url(storage: ObjectStorage, photo_key: str | None) -> str | None:
    """Link sementara untuk menampilkan foto, atau None bila user belum punya foto.
    Bila GCS bermasalah, kembalikan None (FE menampilkan inisial) agar /auth/me tetap jalan."""
    if not photo_key:
        return None

    content_type = next(
        (mime for mime, ext in ALLOWED_PHOTO_TYPES.items() if photo_key.endswith(ext)),
        "image/jpeg",
    )
    try:
        return await storage.preview_url(photo_key, content_type=content_type)
    except StorageError:
        logger.warning("Gagal membuat link foto profil: %s", photo_key)
        return None


async def _discard_object(storage: ObjectStorage, key: str) -> None:
    try:
        await storage.delete(key)
    except StorageError:
        logger.error("File yatim di bucket, perlu dibersihkan manual: %s", key)


async def upload_photo(
    db: AsyncSession,
    storage: ObjectStorage,
    user: User,
    fileobj: BinaryIO,
) -> str | None:
    fileobj.seek(0, 2)
    size = fileobj.tell()
    fileobj.seek(0)

    if size == 0:
        raise HTTPException(422, "File kosong.")
    if size > MAX_PHOTO_BYTES:
        raise HTTPException(413, "Ukuran foto maksimal 2 MB.")

    # Tipe dicek dari isi file, bukan dari nama file yang bisa dipalsukan.
    detected = detect_mime(fileobj)
    if detected not in ALLOWED_PHOTO_TYPES:
        raise HTTPException(422, "Foto harus berformat JPG, PNG, atau WebP.")

    old_key = user.photo_key
    new_key = f"users/{user.id}/photo/{uuid.uuid4()}{ALLOWED_PHOTO_TYPES[detected]}"

    try:
        await storage.upload(new_key, fileobj, detected)
    except StorageError as error:
        raise HTTPException(502, str(error))

    user.photo_key = new_key
    user.updated_by = user.id
    try:
        await db.commit()
    except Exception:
        # Database gagal setelah file terlanjur di bucket: hapus supaya tidak jadi file yatim.
        await db.rollback()
        await _discard_object(storage, new_key)
        raise

    if old_key:
        await _discard_object(storage, old_key)

    return await get_photo_url(storage, new_key)


async def delete_photo(
    db: AsyncSession,
    storage: ObjectStorage,
    user: User,
) -> None:
    old_key = user.photo_key
    if not old_key:
        return  # sudah tidak punya foto: tujuan hapus tercapai

    user.photo_key = None
    user.updated_by = user.id
    try:
        await db.commit()
    except Exception:
        await db.rollback()
        raise

    await _discard_object(storage, old_key)
