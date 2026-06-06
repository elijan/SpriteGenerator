import io

import requests

from config import REPLICATE_VIEW_MODEL
from replicate_utils import run_with_retry


def apply_style(image_bytes: bytes, style_prompt: str) -> bytes:
    """
    Convert the character to a target art style using FLUX Kontext.
    style_prompt should describe the desired style transformation, e.g.:
      "Convert to chibi style: oversized head, tiny rounded body, large sparkly eyes, short limbs.
       Keep the same character identity, pure black background."
    """
    output = run_with_retry(
        REPLICATE_VIEW_MODEL,
        input={
            "input_image": io.BytesIO(image_bytes),
            "prompt": style_prompt,
            "output_format": "png",
        },
    )
    url = str(output)
    response = requests.get(url)
    response.raise_for_status()
    return response.content
