from PIL import Image
from io import BytesIO

from app.imaging import inside_fit, cover_fit


def make_test_image(w: int, h: int, color=(255, 0, 0)) -> bytes:
    im = Image.new("RGB", (w, h), color)
    bio = BytesIO()
    im.save(bio, format="PNG")
    return bio.getvalue()


def test_inside_fit_width_no_upscale():
    img = make_test_image(400, 200)
    out = inside_fit(img, 800, by="width")
    # Should return original since no upscaling
    assert out == img


def test_inside_fit_width_downscale():
    img = make_test_image(1200, 600)
    out = inside_fit(img, 600, by="width")
    assert out != img


def test_cover_fit_crops_and_resizes():
    img = make_test_image(1200, 800)
    out = cover_fit(img, 400, 300)
    assert out != img
