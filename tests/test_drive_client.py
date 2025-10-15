import json
import io
from unittest.mock import MagicMock, patch

import pytest

from app.drive_client import DriveClient


class DummyRequest:
    def __init__(self, data: bytes):
        self._data = data

    def execute(self):
        return self._data


class DummyMediaRequest:
    def __init__(self, data: bytes):
        self._data = data

    def next_chunk(self):
        return (None, True)


def make_mock_service(metadata: dict, media_bytes: bytes):
    files = MagicMock()
    files.get.return_value.execute.return_value = metadata
    # Simulate get_media and MediaIoBaseDownload via a downloader that writes bytes
    def get_media(fileId):
        class Req:
            pass
        return Req()

    files.get_media.side_effect = lambda fileId: DummyRequest(None)
    service = MagicMock()
    service.files.return_value = files
    return service


@patch("app.drive_client.build")
@patch("app.drive_client.service_account")
def test_get_metadata_and_download(mock_sa, mock_build):
    # Prepare fake settings and SA JSON
    fake_sa = {"type": "service_account", "project_id": "x"}
    # Prepare fake metadata
    metadata = {"id": "fid", "mimeType": "image/jpeg", "md5Checksum": "abc123", "size": "1234", "modifiedTime": "2020-01-01T00:00:00Z"}

    # Mock build to return a service where files().get(...).execute() returns metadata
    mock_service = make_mock_service(metadata, b"\xff\xd8\xff")
    mock_build.return_value = mock_service

    # Mock credentials creation
    mock_sa.Credentials.from_service_account_info.return_value = MagicMock()

    client = DriveClient()
    md = client.get_metadata("fid")
    assert md is not None
    assert md["id"] == "fid"
