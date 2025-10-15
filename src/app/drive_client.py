"""Google Drive client helpers: Service Account auth, metadata, and media.

Notes:
- Uses `googleapiclient.discovery.build` with credentials from `GCP_SA_JSON`.
- Provides `get_cached_metadata` with an in-memory TTL cache.
- Provides `download_media` which streams bytes with max-size enforcement.
"""
import io
import json
import logging
from typing import Dict, Optional

from cachetools import TTLCache, cached
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

from .config import get_settings

logger = logging.getLogger("image-proxy.drive")

# Metadata cache: small in-memory TTL cache to reduce API calls.
_METADATA_CACHE = TTLCache(maxsize=1024, ttl=600)


class DriveClient:
    def __init__(self, settings=None):
        self.settings = settings or get_settings()
        self._service = None

    def _build_service(self):
        if self._service is None:
            sa_json = json.loads(self.settings.GCP_SA_JSON)
            creds = service_account.Credentials.from_service_account_info(sa_json, scopes=["https://www.googleapis.com/auth/drive.readonly"])  # type: ignore
            self._service = build("drive", "v3", credentials=creds, cache_discovery=False)
        return self._service

    @cached(_METADATA_CACHE)
    def get_metadata(self, file_id: str) -> Optional[Dict]:
        """Retrieve file metadata for `file_id` from Drive.

        Returns a dict with fields: id, mimeType, md5Checksum, size, modifiedTime, parents, driveId
        or None if not found or inaccessible.
        """
        svc = self._build_service()
        try:
            fields = "id,mimeType,md5Checksum,size,modifiedTime,parents,driveId"
            # When accessing files on Shared Drives we must set supportsAllDrives=True
            res = svc.files().get(fileId=file_id, fields=fields, supportsAllDrives=True).execute()
            # normalize size to int if present
            if res.get("size") is not None:
                res["size"] = int(res["size"])
            return res
        except Exception as exc:
            logger.warning("Failed to fetch metadata for %s: %s", file_id, exc)
            return None

    def download_media(self, file_id: str, max_bytes: Optional[int] = None) -> Optional[bytes]:
        """Download the full media bytes for file_id, enforcing `max_bytes`.

        Returns bytes or None on error. Raises ValueError if size exceeds max_bytes.
        """
        svc = self._build_service()
        # When downloading from Shared Drives include supportsAllDrives
        req = svc.files().get_media(fileId=file_id, supportsAllDrives=True)
        fh = io.BytesIO()
        downloader = MediaIoBaseDownload(fh, req)
        done = False
        try:
            while not done:
                status, done = downloader.next_chunk()
                if max_bytes is not None and fh.tell() > max_bytes:
                    raise ValueError("file exceeds max allowed size")
            return fh.getvalue()
        except ValueError:
            raise
        except Exception as exc:
            logger.warning("Failed to download media for %s: %s", file_id, exc)
            return None


def get_drive_client() -> DriveClient:
    return DriveClient()
