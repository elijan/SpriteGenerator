import io

import requests

from config import REPLICATE_VIEW_MODEL
from replicate_utils import run_with_retry


def synthesize_view(image_bytes: bytes, view_prompt: str) -> bytes:
    """
    Repose the character to face a different direction using FLUX Kontext image editing.
    Returns PNG bytes of the reposed character.
    """
    print(view_prompt)
    output = run_with_retry(
        REPLICATE_VIEW_MODEL,
        input={
            "input_image": io.BytesIO(image_bytes),
            "prompt": view_prompt,
            "output_format": "png",
        },
    )
    url = str(output)
    response = requests.get(url)
    response.raise_for_status()
    return response.content
