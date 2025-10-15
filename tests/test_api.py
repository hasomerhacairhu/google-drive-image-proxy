from fastapi.testclient import TestClient
import base64

from app.main import app


class DummyDC:
    def __init__(self, metadata, media_bytes):
        self._metadata = metadata
        self._media = media_bytes

    def get_metadata(self, fid):
        return self._metadata if fid == self._metadata.get("id") else None

    def download_media(self, fid, max_bytes=None):
        return self._media


def test_byurl_redirect(monkeypatch):
    client = TestClient(app)
    url = "https://drive.google.com/file/d/1g68Vv3JbaWW1Yn3t9pHrE3IdDmjhHxtk/view?usp=drive_link"
    enc = base64.urlsafe_b64encode(url.encode()).decode()
    # Our extract_drive_id expects plain encoding; use urllib encoding instead
    import urllib.parse
    enc2 = urllib.parse.quote_plus(url)
    # Do not follow redirects here; we want to assert the initial 302 response
    r = client.get(f"/{enc2}", follow_redirects=False)
    assert r.status_code == 302


def test_stream_original_and_etag(monkeypatch):
    # Setup dummy drive client
    metadata = {"id": "fid", "mimeType": "image/jpeg", "md5Checksum": "abc123", "size": 10, "modifiedTime": "t"}
    media = b"origbytes"
    monkeypatch.setattr("app.main.get_drive_client", lambda: DummyDC(metadata, media))
    client = TestClient(app)
    r = client.get("/id/fid/")
    assert r.status_code == 200
    assert r.headers.get("ETag") == '"abc123"'

    # Conditional GET returns 304
    r2 = client.get("/id/fid/", headers={"If-None-Match": '"abc123"'})
    assert r2.status_code == 304


def test_resize_endpoints(monkeypatch):
    metadata = {"id": "fid2", "mimeType": "image/jpeg", "md5Checksum": "def456", "size": 100, "modifiedTime": "t"}
    media = b"fakeimagebytes"
    monkeypatch.setattr("app.main.get_drive_client", lambda: DummyDC(metadata, media))
    # Monkeypatch imaging functions to return predictable bytes
    monkeypatch.setattr("app.main.inside_fit", lambda b, dim, by="width": b"inside")
    monkeypatch.setattr("app.main.cover_fit", lambda b, w, h: b"cover")
    client = TestClient(app)
    r = client.get("/id/fid2/w/100")
    assert r.status_code == 200 and r.content == b"inside"
    r2 = client.get("/id/fid2/h/100")
    assert r2.status_code == 200 and r2.content == b"inside"
    r3 = client.get("/id/fid2/200/100")
    assert r3.status_code == 200 and r3.content == b"cover"
