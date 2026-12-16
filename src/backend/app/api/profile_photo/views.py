from fastapi import APIRouter, Depends, File, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.auth.dependencies import get_current_user
from app.api.profile_photo import usecase
from app.connections.session import get_db
from app.core.gcs import ObjectStorage, get_storage
from app.core.responses import success_response
from app.models.user_model import User

router = APIRouter(prefix="/auth/me/photo", tags=["Profile"])


@router.put("", status_code=status.HTTP_200_OK)
async def upload_my_photo(
    file: UploadFile = File(..., description="JPG, PNG, atau WebP. Maksimal 2 MB."),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    storage: ObjectStorage = Depends(get_storage),
):
    photo_url = await usecase.upload_photo(db, storage, current_user, file.file)
    return success_response(
        message="Foto profil berhasil diperbarui",
        data={"photo_url": photo_url},
    )


@router.delete("", status_code=status.HTTP_200_OK)
async def delete_my_photo(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    storage: ObjectStorage = Depends(get_storage),
):
    await usecase.delete_photo(db, storage, current_user)
    return success_response(
        message="Foto profil berhasil dihapus",
        data={"photo_url": None},
    )
