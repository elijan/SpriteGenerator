import io

import requests

from config import BASE_PROMPT, REPLICATE_MODEL
from replicate_utils import run_with_retry


def download_video(url: str, output_path: str):
    """Download a video stream from a URL to a local file."""
    response = requests.get(url, stream=True)
    if response.status_code != 200:
        raise Exception(f"Download failed: HTTP {response.status_code}")
    with open(output_path, "wb") as f:
        for chunk in response.iter_content(chunk_size=1024 * 1024):
            if chunk:
                f.write(chunk)


def generate_animation(action_description: str, image_bytes: bytes) -> str:
    """Generate a character animation video via Replicate and return its URL."""
    prompt = BASE_PROMPT.format(action_description)
    output = run_with_retry(
        REPLICATE_MODEL,
        input={
            "image": io.BytesIO(image_bytes),
            "prompt": prompt,
            "aspect_ratio": "9:16",  # portrait suits upright characters
            "resolution": "720p",    # higher source resolution = sharper sprite frames
            "num_frames": 81,        # minimum the model accepts; still short enough for one walk cycle
            "sample_steps": 18,
        },
    )
    if not output:
        raise ValueError("Replicate returned no output.")
    return output[0] if isinstance(output, list) else output
