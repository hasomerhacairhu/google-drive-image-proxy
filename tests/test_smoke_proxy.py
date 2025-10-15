from fastapi.testclient import TestClient
from types import SimpleNamespace

from app.main import app


class DummyDC:
    def __init__(self, metadata, media_bytes):
        self._metadata = metadata
        self._media = media_bytes

    def get_metadata(self, fid):
        return self._metadata if fid == self._metadata.get("id") else None

    def download_media(self, fid, max_bytes=None):
        return self._media


def test_smoke_proxy_returns_original_and_headers(monkeypatch):
    """Simple smoke test: mock Drive client, fetch /id/{id}/ and check bytes + headers."""
    metadata = {"id": "smoke1", "mimeType": "image/jpeg", "md5Checksum": "smoke-md5", "size": 1234, "modifiedTime": "t"}
    media = b"\xFF\xD8SMOKEDATA\xFF\xD9"
    monkeypatch.setattr("app.main.get_drive_client", lambda: DummyDC(metadata, media))
    # Ensure allowlist is empty for this test so the route won't 403
    monkeypatch.setattr("app.main.get_settings", lambda: SimpleNamespace(whitelist_set=lambda: set(), MAX_ORIGINAL_BYTES=None, LOG_LEVEL='INFO', PORT=80))

    client = TestClient(app)
    r = client.get("/id/smoke1/")
    assert r.status_code == 200
    assert r.content == media
    # ETag includes md5 checksum in our etag_from_metadata implementation
    assert r.headers.get("ETag") == '"smoke-md5"'
    assert r.headers.get("Content-Type") == "image/jpeg"
    # Content-Length should match the media length
    assert int(r.headers.get("Content-Length", "0")) == len(media)
