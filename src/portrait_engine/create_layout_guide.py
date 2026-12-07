from pathlib import Path
from PIL import Image, ImageDraw


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_DIR = PROJECT_ROOT / "assets" / "guides"
OUTPUT_FILE = OUTPUT_DIR / "portrait_layout_guide.png"


# --------------------------------------------------
# CANVAS SETTINGS
# --------------------------------------------------

WIDTH = 128
HEIGHT = 128

image = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
draw = ImageDraw.Draw(image)


# --------------------------------------------------
# GUIDE COLOURS
# --------------------------------------------------

COLORS = {
    "head": (60, 180, 90, 220),
    "face": (240, 200, 60, 220),
    "ears": (180, 90, 220, 220),
    "neck": (240, 140, 50, 220),
    "body": (60, 140, 230, 220),
    "center": (255, 255, 255, 180),
    "features": (255, 80, 80, 220),
}


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def draw_dashed_horizontal(y, x_start, x_end, color):
    for x in range(x_start, x_end, 4):
        draw.line((x, y, min(x + 1, x_end), y), fill=color)


def draw_dashed_vertical(x, y_start, y_end, color):
    for y in range(y_start, y_end, 4):
        draw.line((x, y, x, min(y + 1, y_end)), fill=color)


# --------------------------------------------------
# CANVAS BOUNDARY
# --------------------------------------------------

draw.rectangle(
    (0, 0, 127, 127),
    outline=(150, 150, 150, 180)
)


# --------------------------------------------------
# ANATOMICAL REGIONS
# --------------------------------------------------

# Head
draw.rectangle(
    (36, 8, 91, 82),
    outline=COLORS["head"]
)

# Face
draw.rectangle(
    (42, 27, 85, 78),
    outline=COLORS["face"]
)

# Ears
draw.rectangle(
    (23, 39, 104, 68),
    outline=COLORS["ears"]
)

# Neck
draw.rectangle(
    (50, 76, 77, 101),
    outline=COLORS["neck"]
)

# Shoulders and upper torso
draw.rectangle(
    (8, 91, 119, 127),
    outline=COLORS["body"]
)


# --------------------------------------------------
# FACIAL ALIGNMENT
# --------------------------------------------------

# Vertical centre line
draw_dashed_vertical(64, 0, 127, COLORS["center"])

# Eye line
draw_dashed_horizontal(50, 40, 88, COLORS["features"])

# Nose line
draw_dashed_horizontal(64, 45, 83, COLORS["features"])

# Mouth line
draw_dashed_horizontal(74, 45, 83, COLORS["features"])


# --------------------------------------------------
# SAVE IMAGE
# --------------------------------------------------

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

image.save(
    OUTPUT_FILE,
    format="PNG",
    optimize=True
)

print("Portrait layout guide created successfully!")
print(f"Location: {OUTPUT_FILE}")
print(f"Dimensions: {WIDTH} x {HEIGHT}")