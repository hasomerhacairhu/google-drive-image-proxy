"""Image processing helpers: inside-fit and cover-fit resizing with JPEG output."""
from io import BytesIO
from typing import Tuple

from PIL import Image, ImageOps

from .utils import validate_dimension


ALLOWED_RESIZE_MIMES = {"image/jpeg", "image/png", "image/webp"}


def inside_fit(image_bytes: bytes, max_dim: int, by: str = "width") -> bytes:
    """Resize an image preserving aspect ratio to fit within `max_dim` for the given edge.

    `by` should be 'width' or 'height'. No upscaling is performed; if the
    image is smaller than the target, the original bytes are returned.
    Returns JPEG bytes.
    """
    with Image.open(BytesIO(image_bytes)) as im:
        orig_w, orig_h = im.size
        if by == "width":
            target_w = validate_dimension(int(max_dim))
            if orig_w <= target_w:
                return image_bytes
            ratio = target_w / float(orig_w)
            target_h = int(orig_h * ratio)
        else:
            target_h = validate_dimension(int(max_dim))
            if orig_h <= target_h:
                return image_bytes
            ratio = target_h / float(orig_h)
            target_w = int(orig_w * ratio)

        out = im.resize((target_w, target_h), Image.LANCZOS)
        bio = BytesIO()
        out.convert("RGB").save(bio, format="JPEG", quality=92, optimize=True)
        return bio.getvalue()


def cover_fit(image_bytes: bytes, w: int, h: int) -> bytes:
    """Resize and crop image to exactly (w,h) using center crop and no upscaling.

    If either dimension is larger than the source, source bounds are used
    (no upscaling). Returns JPEG bytes.
    """
    w = validate_dimension(int(w))
    h = validate_dimension(int(h))
    with Image.open(BytesIO(image_bytes)) as im:
        orig_w, orig_h = im.size
        # If source is smaller than requested, use original bounds (no upscale)
        if orig_w <= w and orig_h <= h:
            return image_bytes

        # Use ImageOps.fit which performs center-crop to fill the target size
        out = ImageOps.fit(im, (w, h), Image.LANCZOS, centering=(0.5, 0.5))
        bio = BytesIO()
        out.convert("RGB").save(bio, format="JPEG", quality=92, optimize=True)
        return bio.getvalue()
