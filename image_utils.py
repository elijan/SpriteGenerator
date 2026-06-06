import io

import requests
from PIL import Image
from rembg import remove


def load_image_bytes(source: str) -> bytes:
    """Load raw image bytes from a local file path or a URL."""
    if source.startswith("http://") or source.startswith("https://"):
        response = requests.get(source)
        response.raise_for_status()
        return response.content
    with open(source, "rb") as f:
        return f.read()


def remove_background(image_bytes: bytes) -> bytes:
    """Remove the background and return a transparent RGBA PNG."""
    output = remove(image_bytes)
    img = Image.open(io.BytesIO(output)).convert("RGBA")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()
