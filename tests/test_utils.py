import pytest

from app.utils import extract_drive_id, etag_from_metadata, validate_dimension, coerce_dimensions


def test_extract_drive_id_from_various_urls():
    samples = [
        ("https://drive.google.com/file/d/1A2b3C4d5EfGhIjK/view?usp=sharing", "1A2b3C4d5EfGhIjK"),
        ("https://drive.google.com/open?id=1A2b3C4d5EfGhIjK", "1A2b3C4d5EfGhIjK"),
        ("https://docs.google.com/document/d/1A2b3C4d5EfGhIjK/edit", "1A2b3C4d5EfGhIjK"),
        ("https://drive.google.com/file/d/1g68Vv3JbaWW1Yn3t9pHrE3IdDmjhHxtk/view?usp=drive_link", "1g68Vv3JbaWW1Yn3t9pHrE3IdDmjhHxtk"),
        ("1A2b3C4d5EfGhIjK", "1A2b3C4d5EfGhIjK"),
        ("", None),
        ("https://example.com/noid/here", None),
    ]
    for url, expected in samples:
        assert extract_drive_id(url) == expected


def test_etag_prefers_md5():
    et = etag_from_metadata("id1", "abcdef", "2020-01-01T00:00:00Z", 12345)
    assert et == '"abcdef"'


def test_etag_fallback_hash():
    et = etag_from_metadata("id2", None, "2020-01-02T00:00:00Z", 54321)
    assert et.startswith('"') and et.endswith('"') and len(et) > 10


def test_validate_dimension_accepts_valid():
    assert validate_dimension(1) == 1
    assert validate_dimension(10000) == 10000


def test_validate_dimension_rejects_invalid():
    with pytest.raises(ValueError):
        validate_dimension(0)
    with pytest.raises(ValueError):
        validate_dimension(10001)
    with pytest.raises(ValueError):
        validate_dimension("10")


def test_coerce_dimensions():
    assert coerce_dimensions(100, None) == (100, None)
    assert coerce_dimensions(None, 200) == (None, 200)
    assert coerce_dimensions(100, 200) == (100, 200)
