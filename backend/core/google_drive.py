"""Google Drive integration for storing and retrieving educational documents."""
import base64
import io
import json
import os
import uuid
from typing import Optional, Tuple

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload, MediaIoBaseUpload

from .config import settings
from .logging import get_logger

logger = get_logger(__name__)


class GoogleDriveManager:
    """Manager for Google Drive operations with service account or development mock fallback."""

    SCOPES = ["https://www.googleapis.com/auth/drive"]

    def __init__(self):
        self.service = None
        self.mock_mode = False
        self.supports_all_drives = True
        self._drive_id_cache: dict[str, str] = {}
        self._initialize_service()

    def _load_service_account_credentials(self):
        # Prefer inline env JSON/base64 for serverless environments (e.g., Vercel)
        if settings.google_service_account_info:
            raw = settings.google_service_account_info.strip()
            try:
                info = json.loads(raw)
            except json.JSONDecodeError:
                decoded = base64.b64decode(raw).decode("utf-8")
                info = json.loads(decoded)
            return service_account.Credentials.from_service_account_info(info, scopes=self.SCOPES)

        if settings.google_service_account_json and os.path.exists(settings.google_service_account_json):
            return service_account.Credentials.from_service_account_file(
                settings.google_service_account_json,
                scopes=self.SCOPES,
            )

        return None

    def _initialize_service(self):
        try:
            credentials = self._load_service_account_credentials()
            if credentials is None:
                logger.info("Google Drive credentials not configured; using mock mode.")
                self.mock_mode = True
                return
            self.service = build("drive", "v3", credentials=credentials)
            logger.info("Google Drive service initialized successfully.")
        except Exception as exc:
            logger.warning("Failed to initialize Google Drive (%s); using mock mode.", exc)
            self.mock_mode = True

    def _mock_upload(self, filename: str) -> Tuple[str, str]:
        file_id = str(uuid.uuid4())
        shareable_link = f"https://drive.google.com/file/d/{file_id}/view"
        logger.info("[Mock Drive] Generated file_id=%s for %s", file_id, filename)
        return file_id, shareable_link

    def _get_shared_drive_id(self, folder_id: str) -> Optional[str]:
        if folder_id in self._drive_id_cache:
            return self._drive_id_cache[folder_id]
        try:
            file_info = (
                self.service.files()
                .get(fileId=folder_id, fields="driveId", supportsAllDrives=self.supports_all_drives)
                .execute()
            )
            drive_id = file_info.get("driveId")
            if drive_id:
                self._drive_id_cache[folder_id] = drive_id
            return drive_id
        except Exception as exc:
            logger.warning("Failed to get driveId for folder %s: %s", folder_id, exc)
            return None

    def upload_file(
        self,
        file_path: str,
        filename: str,
        mime_type: str,
        folder_id: Optional[str] = None,
        description: Optional[str] = None,
    ) -> Tuple[str, str]:
        if self.mock_mode:
            return self._mock_upload(filename)

        try:
            file_metadata = {"name": filename, "description": description or ""}
            drive_id = None
            if folder_id:
                file_metadata["parents"] = [folder_id]
                drive_id = self._get_shared_drive_id(folder_id)

            media = MediaFileUpload(file_path, mimetype=mime_type, resumable=True)
            create_kwargs = {
                "body": file_metadata,
                "media_body": media,
                "fields": "id, webViewLink, webContentLink",
                "supportsAllDrives": self.supports_all_drives,
            }
            if drive_id:
                create_kwargs["corpora"] = "drive"
                create_kwargs["driveId"] = drive_id

            created = self.service.files().create(**create_kwargs).execute()
            file_id = created.get("id")
            shareable_link = created.get("webViewLink", created.get("webContentLink"))
            self._share_file(file_id)
            return file_id, shareable_link
        except HttpError as error:
            error_msg = str(error)
            if any(code in error_msg for code in ("404", "403", "notFound", "storageQuotaExceeded")):
                logger.warning("Google Drive upload unavailable (%s); falling back to mock.", error_msg)
                return self._mock_upload(filename)
            raise RuntimeError(f"Failed to upload file to Google Drive: {error}") from error

    def upload_file_from_bytes(
        self,
        file_bytes: bytes,
        filename: str,
        mime_type: str,
        folder_id: Optional[str] = None,
        description: Optional[str] = None,
    ) -> Tuple[str, str]:
        if self.mock_mode:
            return self._mock_upload(filename)

        try:
            file_metadata = {"name": filename, "description": description or ""}
            drive_id = None
            if folder_id:
                file_metadata["parents"] = [folder_id]
                drive_id = self._get_shared_drive_id(folder_id)

            media = MediaIoBaseUpload(io.BytesIO(file_bytes), mimetype=mime_type, resumable=True)
            create_kwargs = {
                "body": file_metadata,
                "media_body": media,
                "fields": "id, webViewLink, webContentLink",
                "supportsAllDrives": self.supports_all_drives,
            }
            if drive_id:
                create_kwargs["corpora"] = "drive"
                create_kwargs["driveId"] = drive_id

            created = self.service.files().create(**create_kwargs).execute()
            file_id = created.get("id")
            shareable_link = created.get("webViewLink", created.get("webContentLink"))
            self._share_file(file_id)
            return file_id, shareable_link
        except HttpError as error:
            error_msg = str(error)
            if any(code in error_msg for code in ("404", "403", "notFound", "storageQuotaExceeded")):
                logger.warning("Google Drive upload unavailable (%s); falling back to mock.", error_msg)
                return self._mock_upload(filename)
            raise RuntimeError(f"Failed to upload file to Google Drive: {error}") from error

    async def upload_file_from_upload(
        self,
        file,
        filename: str,
        mime_type: str,
        folder_id: Optional[str] = None,
        description: Optional[str] = None,
    ) -> Tuple[str, str]:
        await file.seek(0)
        file_content = await file.read()
        return self.upload_file_from_bytes(
            file_bytes=file_content,
            filename=filename,
            mime_type=mime_type,
            folder_id=folder_id,
            description=description,
        )

    def delete_file(self, file_id: str) -> bool:
        if self.mock_mode:
            return True
        try:
            self.service.files().delete(fileId=file_id, supportsAllDrives=self.supports_all_drives).execute()
            return True
        except HttpError as error:
            raise RuntimeError(f"Failed to delete file from Google Drive: {error}") from error

    def get_file_info(self, file_id: str) -> Optional[dict]:
        if self.mock_mode:
            return {
                "id": file_id,
                "name": f"file_{file_id}.pdf",
                "mimeType": "application/pdf",
            }
        try:
            return (
                self.service.files()
                .get(
                    fileId=file_id,
                    fields="id, name, size, mimeType, webViewLink, webContentLink, createdTime, modifiedTime",
                    supportsAllDrives=self.supports_all_drives,
                )
                .execute()
            )
        except HttpError as error:
            logger.warning("Failed to get file info for %s: %s", file_id, error)
            return None

    def _share_file(self, file_id: str) -> None:
        try:
            self.service.permissions().create(
                fileId=file_id,
                body={"type": "anyone", "role": "reader"},
                fields="id",
                supportsAllDrives=self.supports_all_drives,
            ).execute()
        except HttpError as error:
            logger.warning("Failed to share file %s: %s", file_id, error)

    @staticmethod
    def get_direct_download_url(file_id: str) -> str:
        return f"https://drive.google.com/uc?export=download&id={file_id}"

    @staticmethod
    def get_preview_url(file_id: str) -> str:
        return f"https://drive.google.com/file/d/{file_id}/preview"

    @staticmethod
    def get_thumbnail_url(file_id: str, size: str = "w400") -> str:
        return f"https://drive.google.com/thumbnail?id={file_id}&sz={size}"


def get_drive_manager() -> GoogleDriveManager:
    return GoogleDriveManager()
