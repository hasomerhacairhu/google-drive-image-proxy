from fastapi.testclient import TestClient
from app.main import app
import pytest


class DummyDC:
    def __init__(self, metadata, media_bytes=None, download_raises=None):
        self._metadata = metadata
        self._media = media_bytes
        self._raises = download_raises

    def get_metadata(self, fid):
        if self._metadata and fid == self._metadata.get("id"):
            return self._metadata
        return None

    def download_media(self, fid, max_bytes=None):
        if self._raises:
            raise self._raises
        return self._media


def test_403_parent_not_allowed(monkeypatch):
    # Metadata parents do not intersect whitelist
    metadata = {"id": "fid", "mimeType": "image/jpeg", "parents": ["other"]}
    monkeypatch.setattr("app.main.get_drive_client", lambda: DummyDC(metadata, b"x"))
    # set whitelist via env
    import os
    os.environ["DRIVE_PARENT_WHITELIST"] = "allowed"
    client = TestClient(app)
    r = client.get("/id/fid/")
    assert r.status_code == 403


def test_415_unsupported_mime(monkeypatch):
    metadata = {"id": "fid2", "mimeType": "image/svg+xml", "parents": ["allowed"]}
    monkeypatch.setattr("app.main.get_drive_client", lambda: DummyDC(metadata, b"x"))
    import os
    os.environ["DRIVE_PARENT_WHITELIST"] = "allowed"
    client = TestClient(app)
    r = client.get("/id/fid2/w/100")
    assert r.status_code == 415


def test_413_too_large(monkeypatch):
    metadata = {"id": "fid3", "mimeType": "image/jpeg", "size": 99999999, "parents": ["allowed"]}
    monkeypatch.setattr("app.main.get_drive_client", lambda: DummyDC(metadata, b"x"))
    import os
    os.environ["DRIVE_PARENT_WHITELIST"] = "allowed"
    # Ensure MAX_ORIGINAL_BYTES is small
    os.environ["MAX_ORIGINAL_BYTES"] = "100"
    client = TestClient(app)
    r = client.get("/id/fid3/")
    assert r.status_code == 413


def test_404_not_found(monkeypatch):
    # Drive client returns None metadata
    monkeypatch.setattr("app.main.get_drive_client", lambda: DummyDC(None, None))
    client = TestClient(app)
    r = client.get("/id/nope/")
    assert r.status_code == 404


def test_500_on_download_failure(monkeypatch):
    metadata = {"id": "fid4", "mimeType": "image/jpeg", "size": 10, "parents": ["allowed"]}
    monkeypatch.setattr("app.main.get_drive_client", lambda: DummyDC(metadata, download_raises=RuntimeError("boom")))
    import os
    os.environ["DRIVE_PARENT_WHITELIST"] = "allowed"
    client = TestClient(app)
    r = client.get("/id/fid4/")
    assert r.status_code == 500
