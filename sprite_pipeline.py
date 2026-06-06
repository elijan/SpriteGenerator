import os
from datetime import datetime
from dotenv import load_dotenv

from config import DIRECTIONS, GRID_SIZE, MAX_FRAMES, ENABLE_PIXELATION, STYLE_PROMPT
from image_utils import load_image_bytes, remove_background
from style_transfer import apply_style
from view_synthesis import synthesize_view
from video_utils import generate_animation, download_video
from sprite_utils import extract_frames, build_sprite_sheet

load_dotenv()


def make_output_dirs() -> dict[str, str]:
    """Create a timestamped output folder with views/, videos/, and sprites/ subdirs."""
    stamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    base = os.path.join("outputs", stamp)
    dirs = {
        "base":    base,
        "views":   os.path.join(base, "views"),
        "videos":  os.path.join(base, "videos"),
        "sprites": os.path.join(base, "sprites"),
    }
    for path in dirs.values():
        os.makedirs(path, exist_ok=True)
    return dirs


# ---------------------------------------------------------------------------
# Phase 1 — Generate a rotated still for each direction
# ---------------------------------------------------------------------------

def generate_views(clean_image_bytes: bytes, views_dir: str) -> dict[str, bytes]:
    """Repose the character for each direction and save stills to views_dir."""
    views = {}
    for key, cfg in DIRECTIONS.items():
        print(f"  [{key}] Synthesising view...")
        if cfg["view_prompt"] is None:
            image_bytes = clean_image_bytes
        else:
            image_bytes = synthesize_view(clean_image_bytes, cfg["view_prompt"])

        view_path = os.path.join(views_dir, f"view_{key}.png")
        with open(view_path, "wb") as f:
            f.write(image_bytes)
        print(f"  [{key}] Saved: {view_path}")

        views[key] = image_bytes
    return views


# ---------------------------------------------------------------------------
# Phase 2 — Animate each view and extract sprite sheet
# ---------------------------------------------------------------------------

def animate_view(direction_key: str, image_bytes: bytes, label: str, videos_dir: str, sprites_dir: str):
    video_path = os.path.join(videos_dir, f"walk_{direction_key}.mp4")
    sprite_path = os.path.join(sprites_dir, f"hero_walk_{direction_key}.png")

    video_url = generate_animation(label, image_bytes)
    download_video(video_url, video_path)
    print(f"  [{direction_key}] Video saved: {video_path}")

    frames = extract_frames(video_path, GRID_SIZE, MAX_FRAMES)
    if frames:
        build_sprite_sheet(frames, GRID_SIZE, sprite_path)
    else:
        print(f"  [{direction_key}] No frames extracted.")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    if not os.environ.get("REPLICATE_API_TOKEN"):
        print("Error: REPLICATE_API_TOKEN not set in .env")
        exit(1)

    character_source = os.environ.get("CHARACTER_INPUT")
    if not character_source:
        print("Error: CHARACTER_INPUT not set in .env (local path or URL to character image)")
        exit(1)

    dirs = make_output_dirs()
    mode = "Pixelated" if ENABLE_PIXELATION else "High Resolution"
    print(f"Sprite pipeline starting ({mode} mode)")
    print(f"Output folder: {dirs['base']}")

    print("\n[Stage 1] Removing background...")
    raw_bytes = load_image_bytes(character_source)
    clean_image_bytes = remove_background(raw_bytes)

    if STYLE_PROMPT:
        print(f"\n[Stage 2] Applying style transfer...")
        clean_image_bytes = apply_style(clean_image_bytes, STYLE_PROMPT)
        # Save the styled image for inspection
        styled_path = os.path.join(dirs["base"], "styled_character.png")
        with open(styled_path, "wb") as f:
            f.write(clean_image_bytes)
        print(f"  Styled character saved: {styled_path}")

    print("\n[Stage 3] Generating directional views...")
    views = generate_views(clean_image_bytes, dirs["views"])

    print("\n[Stage 4] Animating views and building sprite sheets...")
    for key, image_bytes in views.items():
        label = DIRECTIONS[key]["label"]
        print(f"\n  [{key}] Animating: {label}")
        try:
            animate_view(key, image_bytes, label, dirs["videos"], dirs["sprites"])
        except Exception as e:
            print(f"  [{key}] Failed: {e}")

    print(f"\nDone. All outputs saved to: {dirs['base']}")
