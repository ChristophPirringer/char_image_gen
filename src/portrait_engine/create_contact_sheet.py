
from pathlib import Path
from math import ceil

from PIL import Image, ImageDraw, ImageFont


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

ASSET_DIR = (
    PROJECT_ROOT
    / "assets"
    / "anatomy"
    / "human"
    / "masculine"
)

OUTPUT_DIR = PROJECT_ROOT / "assets" / "guides"

OUTPUT_FILE = OUTPUT_DIR / "human_masculine_contact_sheet.png"


# --------------------------------------------------
# DISPLAY SETTINGS
# --------------------------------------------------

SCALE = 3
COLUMNS = 3

IMAGE_SIZE = 128
PREVIEW_SIZE = IMAGE_SIZE * SCALE

PADDING = 16
LABEL_HEIGHT = 36
GAP = 18
MARGIN = 20

CELL_WIDTH = PREVIEW_SIZE + PADDING * 2
CELL_HEIGHT = PREVIEW_SIZE + LABEL_HEIGHT + PADDING * 2


# --------------------------------------------------
# CREATE TRANSPARENCY CHECKERBOARD
# --------------------------------------------------

def create_checkerboard(size):

    image = Image.new("RGB", size, (240, 240, 240))
    draw = ImageDraw.Draw(image)

    tile_size = 24

    for y in range(0, size[1], tile_size):
        for x in range(0, size[0], tile_size):

            if (x // tile_size + y // tile_size) % 2 == 0:

                draw.rectangle(
                    (
                        x,
                        y,
                        x + tile_size - 1,
                        y + tile_size - 1
                    ),
                    fill=(205, 205, 205)
                )

    return image.convert("RGBA")


# --------------------------------------------------
# LOAD ASSETS
# --------------------------------------------------

files = sorted(ASSET_DIR.glob("*.png"))

if not files:
    raise FileNotFoundError("No PNG assets found!")

rows = ceil(len(files) / COLUMNS)


# --------------------------------------------------
# CREATE CONTACT SHEET
# --------------------------------------------------

sheet_width = (
    MARGIN * 2
    + COLUMNS * CELL_WIDTH
    + (COLUMNS - 1) * GAP
)

sheet_height = (
    MARGIN * 2
    + rows * CELL_HEIGHT
    + (rows - 1) * GAP
)

sheet = Image.new(
    "RGB",
    (sheet_width, sheet_height),
    (245, 245, 245)
)

draw = ImageDraw.Draw(sheet)

font = ImageFont.load_default()

checkerboard = create_checkerboard(
    (PREVIEW_SIZE, PREVIEW_SIZE)
)


# --------------------------------------------------
# PROCESS EACH PORTRAIT
# --------------------------------------------------

for index, file_path in enumerate(files):

    column = index % COLUMNS
    row = index // COLUMNS

    x = MARGIN + column * (CELL_WIDTH + GAP)
    y = MARGIN + row * (CELL_HEIGHT + GAP)

    # Draw card background
    draw.rectangle(
        (
            x,
            y,
            x + CELL_WIDTH,
            y + CELL_HEIGHT
        ),
        fill=(255, 255, 255),
        outline=(170, 170, 170)
    )

    # Load original image
    with Image.open(file_path) as source:

        image = source.convert("RGBA")

    # Enlarge using nearest-neighbour scaling
    image = image.resize(
        (PREVIEW_SIZE, PREVIEW_SIZE),
        Image.Resampling.NEAREST
    )

    # Display transparency through checkerboard
    preview = Image.alpha_composite(
        checkerboard.copy(),
        image
    )

    # Position image
    image_x = x + PADDING
    image_y = y + LABEL_HEIGHT

    sheet.paste(
        preview.convert("RGB"),
        (image_x, image_y)
    )

    # Add filename
    draw.text(
        (x + PADDING, y + 10),
        file_path.stem,
        fill=(30, 30, 30),
        font=font
    )


# --------------------------------------------------
# SAVE RESULT
# --------------------------------------------------

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

sheet.save(
    OUTPUT_FILE,
    format="PNG",
    optimize=True
)

print("Contact sheet created successfully!")
print(f"Assets displayed: {len(files)}")
print(f"Output: {OUTPUT_FILE}")
print(f"Dimensions: {sheet.size}")
