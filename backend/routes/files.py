"""Google Drive File Access Routes (download, preview, thumbnail, metadata)."""
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import RedirectResponse

from ..core.google_drive import GoogleDriveManager

router = APIRouter(tags=["files"])


@router.get("/download/{file_id}")
async def download_file(file_id: str):
    """Redirect to Google Drive direct download link."""
    drive_manager = GoogleDriveManager()
    return RedirectResponse(url=drive_manager.get_direct_download_url(file_id))


@router.get("/preview/{file_id}")
async def preview_file(file_id: str):
    """Redirect to embeddable Google Drive preview link."""
    drive_manager = GoogleDriveManager()
    return RedirectResponse(url=drive_manager.get_preview_url(file_id))


@router.get("/thumbnail/{file_id}")
async def get_thumbnail(file_id: str, size: str = "w400"):
    """Return Google Drive thumbnail URL for a file."""
    drive_manager = GoogleDriveManager()
    return {
        "thumbnail_url": drive_manager.get_thumbnail_url(file_id, size),
        "file_id": file_id,
    }


@router.get("/info/{file_id}")
async def get_file_info(file_id: str):
    """Fetch file metadata from Google Drive."""
    drive_manager = GoogleDriveManager()
    file_info = drive_manager.get_file_info(file_id)
    if not file_info:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found in Google Drive",
        )
    return file_info
