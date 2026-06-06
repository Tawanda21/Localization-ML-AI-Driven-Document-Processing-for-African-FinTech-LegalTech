from PIL import Image, ImageFilter, ImageOps
import io


def preprocess_image(image_bytes: bytes) -> bytes:
    """Basic preprocessing: convert to grayscale, autocontrast, median filter.

    Returns PNG bytes of the processed image.
    """
    try:
        img = Image.open(io.BytesIO(image_bytes)).convert("L")
        img = ImageOps.autocontrast(img)
        img = img.filter(ImageFilter.MedianFilter(size=3))
        out = io.BytesIO()
        img.save(out, format="PNG")
        return out.getvalue()
    except Exception:
        return image_bytes
