import os
import sys
import json
import tempfile
from datetime import datetime
from celery import Celery
from sqlmodel import Session
from dotenv import load_dotenv

# Ensure root pipeline modules are importable
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

load_dotenv()

from image_utils import load_image_bytes, remove_background
from style_transfer import apply_style
from view_synthesis import synthesize_view
from video_utils import generate_animation, download_video
from sprite_utils import extract_frames, build_sprite_sheet
from api.database import engine
from api.models import Job, JobResult, Asset
from api.s3_utils import upload_bytes, upload_file

REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
celery_app = Celery("spritegen", broker=REDIS_URL, backend=REDIS_URL)

GRID_SIZE = 512
MAX_FRAMES = 8

DIRECTION_CONFIGS = {
    "S":  {"view_prompt": None, "label": "walking south, toward the camera"},
    "N":  {"view_prompt": "Rotate the character so their back faces the viewer. Keep pure black background.", "label": "walking north, away from the camera"},
    "E":  {"view_prompt": "Rotate the character 90 degrees to show their right side profile. Keep pure black background.", "label": "walking east in right-side profile"},
    "W":  {"view_prompt": "Rotate the character 90 degrees to show their left side profile. Keep pure black background.", "label": "walking west in left-side profile"},
    "SE": {"view_prompt": "Rotate the character 45 degrees to a three-quarter front-right view. Keep pure black background.", "label": "walking southeast"},
    "SW": {"view_prompt": "Rotate the character 45 degrees to a three-quarter front-left view. Keep pure black background.", "label": "walking southwest"},
}


@celery_app.task(bind=True)
def run_pipeline(self, job_id: int):
    with Session(engine) as session:
        job = session.get(Job, job_id)
        asset = session.get(Asset, job.asset_id)
        job.status = "running"
        session.commit()

        try:
            directions = json.loads(job.directions)

            # Stage 1: load + remove background
            image_bytes = load_image_bytes(asset.s3_url)
            clean_bytes = remove_background(image_bytes)

            # Stage 2: optional style transfer
            if job.style_prompt:
                clean_bytes = apply_style(clean_bytes, job.style_prompt)
                upload_bytes(clean_bytes, f"jobs/{job_id}/styled.png")

            # Stage 3+4: view synthesis → animate → sprite sheet
            for direction in directions:
                cfg = DIRECTION_CONFIGS.get(direction)
                if not cfg:
                    continue

                view_bytes = (
                    synthesize_view(clean_bytes, cfg["view_prompt"])
                    if cfg["view_prompt"]
                    else clean_bytes
                )
                view_url = upload_bytes(view_bytes, f"jobs/{job_id}/views/{direction}.png")

                tmp_video = os.path.join(tempfile.gettempdir(), f"sprite_{job_id}_{direction}.mp4")
                video_url_str = generate_animation(cfg["label"], view_bytes)
                download_video(video_url_str, tmp_video)

                frames = extract_frames(tmp_video, GRID_SIZE, MAX_FRAMES)
                sprite_url = None
                if frames:
                    if len(frames) > 2:
                        frames = frames + frames[-2:0:-1]  # ping-pong loop
                    tmp_sprite = os.path.join(tempfile.gettempdir(), f"sprite_{job_id}_{direction}.png")
                    build_sprite_sheet(frames, GRID_SIZE, tmp_sprite)
                    sprite_url = upload_file(tmp_sprite, f"jobs/{job_id}/sprites/{direction}.png")
                    os.remove(tmp_sprite)

                if os.path.exists(tmp_video):
                    os.remove(tmp_video)

                result = JobResult(
                    job_id=job_id,
                    direction=direction,
                    view_url=view_url,
                    sprite_url=sprite_url,
                )
                session.add(result)
                session.commit()

            job.status = "completed"
            job.completed_at = datetime.utcnow()
            session.commit()

        except Exception as e:
            job.status = "failed"
            job.error = str(e)
            job.completed_at = datetime.utcnow()
            session.commit()
            raise
