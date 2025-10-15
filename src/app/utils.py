"""Utility helpers: Drive ID extraction, ETag generation, and input guards."""
import hashlib
import re
from typing import Optional


# Common Drive URL patterns that contain the file ID. We'll extract the
# first matching 33+ character ID-like token (Drive file IDs vary but are
# typically long alphanumeric strings with - and _).
_DRIVE_ID_RE = re.compile(
    # Accept common Drive URL fragments and capture the following ID-like token.
    # Tests use short synthetic IDs, so allow IDs with length >= 4.
    r"(?:/d/|id=|open\?id=|file/d/|document/d/|folders/|/uc\?id=)([A-Za-z0-9_-]{4,})"
)


def extract_drive_id(url: str) -> Optional[str]:
    """Extract a Google Drive file ID from a variety of Drive URL forms.

    Returns the ID as a string or None if no ID could be found.
    """
    if not url:
        return None
    m = _DRIVE_ID_RE.search(url)
    if m:
        return m.group(1)
    # As a fallback, treat the full URL as an encoded id if it looks like
    # a raw ID (no slashes, reasonable length).
    if re.fullmatch(r"[A-Za-z0-9_-]{4,}", url.strip()):
        return url.strip()
    return None


def etag_from_metadata(id: str, md5: Optional[str], modified_time: Optional[str], size: Optional[int]) -> str:
    """Return an ETag string preferring Drive's `md5Checksum` when present.

    If `md5` is present, return it quoted. Otherwise compute an SHA1 over
    the tuple (id, modified_time, size) for stable change detection.
    """
    if md5:
        # Drive md5Checksum is already hex; quote it for ETag header usage.
        return f'"{md5}"'
    base = f"{id}:{modified_time or ''}:{size or 0}"
    h = hashlib.sha1(base.encode("utf-8")).hexdigest()
    return f'"{h}"'


def validate_dimension(value: int) -> int:
    """Validate a single dimension value within [1, 10000]."""
    if not isinstance(value, int):
        raise ValueError("dimension must be an integer")
    if value < 1 or value > 10000:
        raise ValueError("dimension must be between 1 and 10000")
    return value


def coerce_dimensions(w: Optional[int], h: Optional[int]) -> tuple:
    """Coerce and validate width and height; return a (w,h) tuple.

    If either is None, return the other as-is (caller should interpret).
    """
    if w is not None:
        w = validate_dimension(int(w))
    if h is not None:
        h = validate_dimension(int(h))
    return w, h
