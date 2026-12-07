
from pathlib import Path
from PIL import Image, ImageDraw


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

MASCULINE_DIR = (
    PROJECT_ROOT / "assets/anatomy/human/masculine"
)

FEMININE_DIR = (
    PROJECT_ROOT / "assets/anatomy/human/feminine"
)

GUIDES_DIR = PROJECT_ROOT / "assets/guides"


# --------------------------------------------------
# FACIAL ANCHOR POSITIONS
# --------------------------------------------------

# These are provisional positions.
# We will visually inspect and adjust them later.

FACIAL_ANCHORS = {
    "left_eye": (52, 50),
    "right_eye": (76, 50),

    "left_eyebrow": (52, 44),
    "right_eyebrow": (76, 44),

    "nose": (64, 64),
    "mouth": (64, 74),
}


# --------------------------------------------------
# VISUAL SETTINGS
# --------------------------------------------------

COLUMNS = 3

CELL_WIDTH = 160
CELL_HEIGHT = 160

HEADER_HEIGHT = 35

BACKGROUND_COLOR = (255, 255, 255, 255)
TEXT_COLOR = (0, 0, 0, 255)

ANCHOR_COLORS = {
    "left_eye": (0, 100, 255, 255),
    "right_eye": (0, 100, 255, 255),

    "left_eyebrow": (0, 180, 180, 255),
    "right_eyebrow": (0, 180, 180, 255),

    "nose": (255, 140, 0, 255),
    "mouth": (220, 40, 40, 255),
}


# --------------------------------------------------
# DRAW ANCHOR MARKERS
# --------------------------------------------------

def draw_anchor(draw, position, color, radius=3):
    """
    Draw a small circular marker with crosshairs
    at the specified anchor position.
    """

    x, y = position

    draw.ellipse(
        (
            x - radius,
            y - radius,
            x + radius,
            y + radius
        ),
        fill=color,
        outline=(0, 0, 0, 255)
    )

    # Horizontal crosshair.
    draw.line(
        (x - 6, y, x + 6, y),
        fill=color,
        width=1
    )

    # Vertical crosshair.
    draw.line(
        (x, y - 6, x, y + 6),
        fill=color,
        width=1
    )


# --------------------------------------------------
# DRAW ALL FACIAL ANCHORS
# --------------------------------------------------

def draw_facial_anchors(image):
    """
    Overlay all provisional facial anchors
    on a head image.
    """

    result = image.copy()

    draw = ImageDraw.Draw(result)

    for anchor_name, position in FACIAL_ANCHORS.items():

        color = ANCHOR_COLORS[anchor_name]

        draw_anchor(
            draw,
            position,
            color
        )

    return result


# --------------------------------------------------
# CREATE CONTACT SHEET
# --------------------------------------------------

def create_contact_sheet(profile, head_directory):
    """
    Create a contact sheet showing all head bases
    with their proposed facial anchor positions.
    """

    head_paths = sorted(
        head_directory.glob("head_*.png")
    )

    if not head_paths:
        print(f"No head assets found in {head_directory}")
        return

    rows = (len(head_paths) + COLUMNS - 1) // COLUMNS

    sheet = Image.new(
        "RGBA",
        (
            COLUMNS * CELL_WIDTH,
            HEADER_HEIGHT + rows * CELL_HEIGHT
        ),
        BACKGROUND_COLOR
    )

    draw = ImageDraw.Draw(sheet)

    # Sheet title.
    draw.text(
        (10, 10),
        f"Facial Anchor Preview - {profile}",
        fill=TEXT_COLOR
    )

    for index, head_path in enumerate(head_paths):

        print(f"Processing {profile}: {head_path.name}")

        # Load head image.
        head = Image.open(head_path).convert("RGBA")

        if head.size != (128, 128):
            raise ValueError(
                f"Unexpected dimensions in {head_path.name}: "
                f"{head.size}"
            )

        # Draw facial anchors.
        preview = draw_facial_anchors(head)

        # Calculate contact sheet position.
        column = index % COLUMNS
        row = index // COLUMNS

        x = column * CELL_WIDTH
        y = HEADER_HEIGHT + row * CELL_HEIGHT

        # Create white background behind portrait.
        background = Image.new(
            "RGBA",
            (128, 128),
            BACKGROUND_COLOR
        )

        background.alpha_composite(preview)

        # Place portrait on contact sheet.
        sheet.alpha_composite(
            background,
            (x + 16, y + 2)
        )

        # Add head filename.
        draw.text(
            (x + 5, y + 134),
            head_path.stem,
            fill=TEXT_COLOR
        )

    # Save contact sheet.
    output_path = (
        GUIDES_DIR
        / f"facial_anchor_preview_{profile}.png"
    )

    sheet.convert("RGB").save(output_path)

    print(f"\nCreated: {output_path}")


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    required_paths = [
        MASCULINE_DIR,
        FEMININE_DIR,
        GUIDES_DIR
    ]

    for path in required_paths:
        if not path.exists():
            raise FileNotFoundError(
                f"Required path not found: {path}"
            )

    # Create masculine preview.
    create_contact_sheet(
        "masculine",
        MASCULINE_DIR
    )

    # Create feminine preview.
    create_contact_sheet(
        "feminine",
        FEMININE_DIR
    )

    print("\n===================================")
    print("FACIAL ANCHOR PREVIEWS COMPLETED")
    print("===================================")


if __name__ == "__main__":
    main()
