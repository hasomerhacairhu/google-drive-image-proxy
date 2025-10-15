import os
import logging
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from .config import get_settings
from .utils import extract_drive_id, etag_from_metadata
from .drive_client import get_drive_client
from .imaging import inside_fit, cover_fit, ALLOWED_RESIZE_MIMES
from fastapi import HTTPException, Response, Request
from fastapi.responses import RedirectResponse
import urllib.parse
import uuid


app = FastAPI(title="Google Drive Image Proxy")

logger = logging.getLogger("image-proxy")

# Simple request-id middleware and structured logging


@app.middleware("http")
async def add_request_id(request: Request, call_next):
    req_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    # attach to state for handlers
    request.state.request_id = req_id
    logger.info("request.start", extra={"request_id": req_id, "method": request.method, "path": request.url.path})
    resp = await call_next(request)
    resp.headers["X-Request-ID"] = req_id
    logger.info("request.end", extra={"request_id": req_id, "status_code": resp.status_code})
    return resp


@app.on_event("startup")
def validate_config():
    """Load and validate configuration on startup. Fail-fast on errors."""
    try:
        settings = get_settings()
    except Exception as exc:
        # If settings fail to load, raise to prevent the app from starting.
        logger.error("Configuration validation failed: %s", exc)
        raise
    log_level = settings.LOG_LEVEL if hasattr(settings, "LOG_LEVEL") else os.getenv("LOG_LEVEL", "INFO")
    numeric = logging.DEBUG if str(log_level).upper() == "DEBUG" else logging.INFO
    logging.basicConfig(level=numeric)
    logger.info("Configuration loaded, starting app on port %s", settings.PORT)


@app.get("/healthz")
def healthz():
    """Minimal liveness endpoint required by the SDS."""
    settings = get_settings()
    return JSONResponse({"status": "ok", "port": settings.PORT})



# byurl handler moved below route definitions to avoid shadowing other routes.


def _cache_headers(etag: str):
    return {"ETag": etag, "Cache-Control": "public, max-age=86400, stale-while-revalidate=86400"}


@app.get("/id/{file_id}/")
def stream_original(file_id: str, request: Request):
    settings = get_settings()
    dc = get_drive_client()
    meta = dc.get_metadata(file_id)
    # Diagnostic logging: record whether metadata was found and key fields
    if meta is None:
        logger.debug("metadata.missing", extra={"request_id": request.state.request_id, "file_id": file_id})
    else:
        logger.debug("metadata.found", extra={"request_id": request.state.request_id, "file_id": file_id, "parents": meta.get("parents"), "driveId": meta.get("driveId")})
    if not meta:
        raise HTTPException(status_code=404, detail="file not found or inaccessible")
    # Parent/drive allowlist enforcement
    whitelist = settings.whitelist_set()
    parents = meta.get("parents") or []
    drive_id = meta.get("driveId")
    allowed = bool(whitelist & set(parents)) or (drive_id in whitelist)
    if whitelist and not allowed:
        raise HTTPException(status_code=403, detail="file not in allowed parents or drive")

    size = meta.get("size") or 0
    if settings.MAX_ORIGINAL_BYTES and size > settings.MAX_ORIGINAL_BYTES:
        raise HTTPException(status_code=413, detail="file exceeds maximum allowed size")

    etag = etag_from_metadata(file_id, meta.get("md5Checksum"), meta.get("modifiedTime"), size)
    # Conditional GET: respect If-None-Match
    client_etag = request.headers.get("if-none-match")
    if client_etag and client_etag == etag:
        headers = _cache_headers(etag)
        return Response(status_code=304, headers=headers)

    try:
        media = dc.download_media(file_id, max_bytes=settings.MAX_ORIGINAL_BYTES)
    except Exception as exc:
        logger.warning("download failed for %s: %s", file_id, exc)
        raise HTTPException(status_code=500, detail="failed to download media")
    if media is None:
        raise HTTPException(status_code=500, detail="failed to download media")

    headers = _cache_headers(etag)
    return Response(content=media, media_type=meta.get("mimeType", "application/octet-stream"), headers=headers)


# Debug endpoints removed. Use developer scripts in dev/scripts/ for diagnostics.


@app.get("/id/{file_id}/w/{w}")
def resize_width(file_id: str, w: int, request: Request):
    settings = get_settings()
    dc = get_drive_client()
    meta = dc.get_metadata(file_id)
    if not meta:
        raise HTTPException(status_code=404, detail="file not found or inaccessible")
    mime = meta.get("mimeType")
    if mime not in ALLOWED_RESIZE_MIMES:
        raise HTTPException(status_code=415, detail="unsupported media type for resize")
    client_etag = request.headers.get("if-none-match")
    etag = etag_from_metadata(file_id, meta.get("md5Checksum"), meta.get("modifiedTime"), meta.get("size"))
    if client_etag and client_etag == etag:
        headers = _cache_headers(etag)
        return Response(status_code=304, headers=headers)

    try:
        media = dc.download_media(file_id, max_bytes=settings.MAX_ORIGINAL_BYTES)
    except Exception as exc:
        logger.warning("download failed for %s: %s", file_id, exc)
        raise HTTPException(status_code=500, detail="failed to download media")
    if media is None:
        raise HTTPException(status_code=500, detail="failed to download media")
    out = inside_fit(media, w, by="width")
    headers = _cache_headers(etag)
    return Response(content=out, media_type="image/jpeg", headers=headers)


@app.get("/id/{file_id}/h/{h}")
def resize_height(file_id: str, h: int, request: Request):
    settings = get_settings()
    dc = get_drive_client()
    meta = dc.get_metadata(file_id)
    if not meta:
        raise HTTPException(status_code=404, detail="file not found or inaccessible")
    mime = meta.get("mimeType")
    if mime not in ALLOWED_RESIZE_MIMES:
        raise HTTPException(status_code=415, detail="unsupported media type for resize")
    client_etag = request.headers.get("if-none-match")
    etag = etag_from_metadata(file_id, meta.get("md5Checksum"), meta.get("modifiedTime"), meta.get("size"))
    if client_etag and client_etag == etag:
        headers = _cache_headers(etag)
        return Response(status_code=304, headers=headers)

    try:
        media = dc.download_media(file_id, max_bytes=settings.MAX_ORIGINAL_BYTES)
    except Exception as exc:
        logger.warning("download failed for %s: %s", file_id, exc)
        raise HTTPException(status_code=500, detail="failed to download media")
    if media is None:
        raise HTTPException(status_code=500, detail="failed to download media")
    out = inside_fit(media, h, by="height")
    headers = _cache_headers(etag)
    return Response(content=out, media_type="image/jpeg", headers=headers)


@app.get("/id/{file_id}/{w}/{h}")
def resize_cover(file_id: str, w: int, h: int, request: Request):
    settings = get_settings()
    dc = get_drive_client()
    meta = dc.get_metadata(file_id)
    if not meta:
        raise HTTPException(status_code=404, detail="file not found or inaccessible")
    mime = meta.get("mimeType")
    if mime not in ALLOWED_RESIZE_MIMES:
        raise HTTPException(status_code=415, detail="unsupported media type for resize")
    client_etag = request.headers.get("if-none-match")
    etag = etag_from_metadata(file_id, meta.get("md5Checksum"), meta.get("modifiedTime"), meta.get("size"))
    if client_etag and client_etag == etag:
        headers = _cache_headers(etag)
        return Response(status_code=304, headers=headers)

    try:
        media = dc.download_media(file_id, max_bytes=settings.MAX_ORIGINAL_BYTES)
    except Exception as exc:
        logger.warning("download failed for %s: %s", file_id, exc)
        raise HTTPException(status_code=500, detail="failed to download media")
    if media is None:
        raise HTTPException(status_code=500, detail="failed to download media")
    out = cover_fit(media, w, h)
    headers = _cache_headers(etag)
    return Response(content=out, media_type="image/jpeg", headers=headers)


# byurl handler placed after specific routes so it doesn't shadow them
@app.get("/{encoded:path}")
def byurl(encoded: str, request: Request):
    # Use raw ASGI path if available so we can preserve percent-encoding
    raw_path = request.scope.get("raw_path")
    if raw_path is not None:
        try:
            rp = raw_path.decode("latin-1")
            encoded_raw = rp[1:]
        except Exception:
            encoded_raw = encoded
    else:
        encoded_raw = encoded

    logger.info("byurl.received", extra={"request_id": request.state.request_id, "encoded": encoded_raw})
    tried = []
    try:
        decoded = urllib.parse.unquote_plus(encoded_raw)
        tried.append(decoded)
    except Exception:
        decoded = None

    try:
        decoded2 = urllib.parse.unquote(encoded_raw)
        if decoded2 and decoded2 not in tried:
            tried.append(decoded2)
    except Exception:
        decoded2 = None

    import base64
    decoded3 = None
    try:
        pad = encoded_raw + "=" * ((4 - len(encoded_raw) % 4) % 4)
        decoded3 = base64.urlsafe_b64decode(pad).decode("utf-8")
        if decoded3 and decoded3 not in tried:
            tried.append(decoded3)
    except Exception:
        decoded3 = None

    tried.append(encoded_raw)

    file_id = None
    for candidate in tried:
        if not candidate:
            continue
        fid = extract_drive_id(candidate)
        if fid:
            file_id = fid
            break
    if not file_id:
        raise HTTPException(status_code=400, detail="could not extract file id")
    return RedirectResponse(url=f"/id/{file_id}/", status_code=302)
# ASGI entrypoint variable `app` is exposed for Uvicorn.
