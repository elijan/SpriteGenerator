ENABLE_PIXELATION = False  # True = nearest-neighbour retro look; False = high-res LANCZOS
GRID_SIZE = 512            # Sprite frame dimensions (square)
MAX_FRAMES = 8             # Forward frames to extract — ping-pong doubles this for the final sheet
FRAME_SAMPLE_INTERVAL = 2  # Sample every Nth video frame
PING_PONG = True           # Mirror frames in reverse to create a seamless walk loop
BLACK_THRESHOLD = 15       # Pixel channel value below which a pixel is treated as background

REPLICATE_MODEL = "wan-video/wan-2.2-i2v-fast"  # cheapest i2v on Replicate (~11M runs)
REPLICATE_VIEW_MODEL = "black-forest-labs/flux-kontext-pro"  # img2img editing to repose/style character

# Set to None to skip style transfer, or provide a prompt describing the target art style.
# Examples:
#   "Convert to chibi style: oversized head, tiny rounded body, large sparkly eyes, short limbs. Keep pure black background."
#   "Convert to flat cartoon style: bold black outlines, solid bright colors, no shading. Keep pure black background."
#   "Convert to pixel art style: 16-bit retro look, limited color palette, crisp edges. Keep pure black background."
STYLE_PROMPT = "Convert to chibi style: oversized head, tiny rounded body, large sparkly eyes, short limbs. Keep pure black background."

# view_prompt: instruction sent to FLUX Kontext to repose the south-facing input image
# label: passed to the animator to describe the walk direction
DIRECTIONS = {
    #"S":  {"view_prompt": None,  "label": "walking south, toward the camera"},
    #"N":  {"view_prompt": "Rotate the character so their back faces the viewer, walking away. Keep the same art style, bold outlines, flat coloring, pure black background.", "label": "walking north, away from the camera"},
    "E":   {"view_prompt": "Rotate the character 90 degrees to show their right side profile only. Keep the same anime cel-shading art style, bold outlines, flat coloring, pure black background.", "label": "walking east in right-side profile"},
   # "W":  {"view_prompt": "Rotate the character 90 degrees to show their left side profile only. Keep the same anime cel-shading art style, bold outlines, flat coloring, pure black background.", "label": "walking west in left-side profile"},
   # "SE": {"view_prompt": "Rotate the character 45 degrees to show a three-quarter front-right view. Keep the same anime cel-shading art style, bold outlines, flat coloring, pure black background.", "label": "walking southeast in three-quarter front-right view"},
    #"SW": {"view_prompt": "Rotate the character 45 degrees to show a three-quarter front-left view. Keep the same anime cel-shading art style, bold outlines, flat coloring, pure black background.", "label": "walking southwest in three-quarter front-left view"},
}

# Image passed to the animator is already correctly rotated, so no rotation instructions needed.
BASE_PROMPT = (
    "2D cartoon game sprite sheet asset. "
    "Art style: anime cel-shading, bold clean outlines, flat coloring, pure black background. "
    "Animate exactly one complete walk cycle for this character {}, "
    "ending on the exact same pose as the first frame so the animation loops seamlessly. "
    "Keep the full body visible, consistent proportions, and the same art style throughout."
)
