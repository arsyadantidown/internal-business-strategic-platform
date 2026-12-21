
import logging
import uuid
from typing import BinaryIO
from uuid import UUID

from fastapi import HTTPException

from app.api.partnerships.repository import PartnershipRepository
from app.api.projects import file_rules
from app.core.gcs import ObjectStorage, StorageError
from app.models.partnership_document_model import PartnershipDocument
from app.settings import settings

logger = logging.getLogger(__name__)


def storage_unavailable(error: StorageError) -> HTTPException:
    return HTTPException(502, str(error))


class PartnershipDocumentFileUseCase:
    def __init__(
        self,
        repository: PartnershipRepository,
        storage: ObjectStorage,
    ):
        self.repository = repository
        self.storage = storage

    async def _get_document_or_404(
        self,
        partnership_id: UUID,
        document_id: UUID,
    ) -> PartnershipDocument:
        document = await self.repository.get_document(
            partnership_id,
            document_id,
        )

        if document is None:
            raise HTTPException(404, "Document tidak ditemukan.")

        return document

    async def upload(
        self,
        partnership_id: UUID,
        document_id: UUID,
        *,
        fileobj: BinaryIO,
        filename: str | None,
        declared_type: str | None,
    ) -> dict:
        document = await self._get_document_or_404(
            partnership_id,
            document_id,
        )

        fileobj.seek(0, 2)
        size = fileobj.tell()
        fileobj.seek(0)

        if size == 0:
            raise HTTPException(422, "File kosong.")

        max_size = file_rules.max_bytes("document")
        if size > max_size:
            limit_mb = max_size // file_rules.MB
            raise HTTPException(
                413,
                f"Ukuran file melebihi batas {limit_mb} MB.",
            )

        detected = file_rules.detect_mime(fileobj)
        allowed = file_rules.ALLOWED_TYPES["document"]

        if detected is None or detected not in allowed:
            raise HTTPException(
                422,
                f"Tipe file tidak diizinkan. Diizinkan: {', '.join(sorted(allowed))}.",
            )

        if declared_type and declared_type not in (
            detected,
            "application/octet-stream",
        ):
            raise HTTPException(
                422,
                "Content-Type tidak cocok dengan isi file.",
            )

        clean_name = file_rules.clean_filename(filename)
        key = (
            f"partnerships/{partnership_id}/documents/"
            f"{document_id}/{uuid.uuid4()}{allowed[detected]}"
        )

        try:
            await self.storage.upload(key, fileobj, detected)
        except StorageError as error:
            raise storage_unavailable(error)

        old_key = document.file_key

        document.file_key = key
        document.file_name = clean_name
        document.mime_type = detected
        document.file_size = size

        try:
            await self.repository.save()
        except Exception:
            await self.repository.rollback()
            await self._discard_object(key)
            raise

        if old_key and old_key != key:
            await self._discard_object(old_key)

        return self._file_metadata(document)

    async def download_link(
        self,
        partnership_id: UUID,
        document_id: UUID,
    ) -> dict:
        document = await self._get_document_or_404(
            partnership_id,
            document_id,
        )

        if not document.file_key:
            raise HTTPException(
                404,
                "Document belum memiliki file upload.",
            )

        try:
            url = await self.storage.signed_url(
                document.file_key,
                filename=document.file_name or "document",
                content_type=document.mime_type or "application/octet-stream",
            )
        except StorageError as error:
            raise storage_unavailable(error)

        return {
            **self._file_metadata(document),
            "download_url": url,
            "expires_in_seconds": settings.GCS_SIGNED_URL_TTL_SECONDS,
        }

    async def delete_file(
        self,
        partnership_id: UUID,
        document_id: UUID,
    ) -> dict:
        document = await self._get_document_or_404(
            partnership_id,
            document_id,
        )

        old_key = document.file_key

        if not old_key and document.file_url:
            await self.repository.delete_document(document)

            try:
                await self.repository.save()
            except Exception:
                await self.repository.rollback()
                raise

            return {
                "message": "Document berhasil dihapus.",
            }

        if not old_key:
            raise HTTPException(
                404,
                "Document tidak memiliki file.",
            )

        if document.file_url:
            document.file_key = None
            document.file_name = None
            document.mime_type = None
            document.file_size = None

            try:
                await self.repository.save()
            except Exception:
                await self.repository.rollback()
                raise

            await self._discard_object(old_key)

            return {
                "message": "File Document berhasil dihapus.",
            }

        await self.repository.delete_document(document)

        try:
            await self.repository.save()
        except Exception:
            await self.repository.rollback()
            raise

        await self._discard_object(old_key)

        return {
            "message": "Document berhasil dihapus.",
        }


    async def _discard_object(self, key: str) -> None:
        try:
            await self.storage.delete(key)
        except StorageError:
            logger.error(
                "File Document yatim di bucket, perlu dibersihkan manual: %s",
                key,
            )

    @staticmethod
    def _file_metadata(document: PartnershipDocument) -> dict:
        return {
            "document_id": str(document.id),
            "document_type": document.document_type,
            "file_name": document.file_name,
            "mime_type": document.mime_type,
            "file_size": document.file_size,
            "has_uploaded_file": bool(document.file_key),
        }

    async def delete_document(
        self,
        partnership_id: UUID,
        document_id: UUID,
    ) -> dict:
        document = await self._get_document_or_404(
            partnership_id,
            document_id,
        )

        file_key = document.file_key

        try:
            await self.repository.delete_document(document)
            await self.repository.save()
        except Exception:
            await self.repository.rollback()
            raise

        if file_key:
            await self._discard_object(file_key)

        return {
            "message": "Document berhasil dihapus.",
        }
