import cv2
from PIL import Image

from config import ENABLE_PIXELATION, FRAME_SAMPLE_INTERVAL, BLACK_THRESHOLD, PING_PONG


def _chroma_key_black(image: Image.Image) -> Image.Image:
    """Replace near-black pixels with full transparency."""
    data = image.getdata()
    new_data = [
        (0, 0, 0, 0) if (p[0] < BLACK_THRESHOLD and p[1] < BLACK_THRESHOLD and p[2] < BLACK_THRESHOLD) else p
        for p in data
    ]
    image.putdata(new_data)
    return image


def _resize_frame(image: Image.Image, size: int) -> Image.Image:
    if ENABLE_PIXELATION:
        return image.resize((size, size), Image.NEAREST)
    return image.resize((size, size), Image.Resampling.LANCZOS)


def extract_frames(video_path: str, grid_size: int, max_frames: int) -> list[Image.Image]:
    """
    Sample frames from a video, apply black chroma-key, and resize to grid_size.
    Returns up to max_frames RGBA PIL images.
    """
    cap = cv2.VideoCapture(video_path)
    frames: list[Image.Image] = []
    count = 0

    while cap.isOpened() and len(frames) < max_frames:
        ret, frame = cap.read()
        if not ret:
            break
        if count % FRAME_SAMPLE_INTERVAL == 0:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(rgb).convert("RGBA")
            img = _chroma_key_black(img)
            img = _resize_frame(img, grid_size)
            frames.append(img)
        count += 1

    cap.release()
    return frames


def build_sprite_sheet(frames: list[Image.Image], grid_size: int, output_path: str):
    """
    Tile frames horizontally and save as a transparent PNG sprite sheet.
    If PING_PONG is enabled, mirrors the frames in reverse (excluding endpoints)
    so the animation loops seamlessly: [1..N] + [N-1..2].
    """
    if PING_PONG and len(frames) > 2:
        frames = frames + frames[-2:0:-1]  # forward + reverse middle frames

    sheet_width = len(frames) * grid_size
    sheet = Image.new("RGBA", (sheet_width, grid_size), (0, 0, 0, 0))
    for i, frame in enumerate(frames):
        sheet.paste(frame, (i * grid_size, 0))
    sheet.save(output_path, "PNG")
    print(f"Saved: {output_path} ({sheet_width}x{grid_size}px, {len(frames)} frames)")
