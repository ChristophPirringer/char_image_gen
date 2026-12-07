
from pathlib import Path
from PIL import Image, ImageDraw


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

HEADS_DIR = (
    PROJECT_ROOT / "assets/anatomy/human/masculine"
)

HAIR_DIR = (
    PROJECT_ROOT / "assets/hair/hairstyles/human/masculine"
)

EARS_PATH = (
    PROJECT_ROOT / "assets/facial_features/ears/human/ears_standard_01.png"
)

REAR_HAIR_PATH = HAIR_DIR / "hair_short_straight_rear_01.png"
FRONT_HAIR_PATH = HAIR_DIR / "hair_short_straight_front_01.png"

GUIDES_DIR = PROJECT_ROOT / "assets/guides"


# --------------------------------------------------
# CONTACT SHEET SETTINGS
# --------------------------------------------------

COLUMNS = 3
CELL_WIDTH = 160
CELL_HEIGHT = 155

BACKGROUND_COLOR = (255, 255, 255, 255)
TEXT_COLOR = (0, 0, 0, 255)


# --------------------------------------------------
# LOAD AND VALIDATE IMAGE
# --------------------------------------------------

def load_asset(path, asset_name):

    if not path.exists():
        raise FileNotFoundError(
            f"{asset_name} not found: {path}"
        )

    image = Image.open(path).convert("RGBA")

    if image.size != (128, 128):
        raise ValueError(
            f"{asset_name} must be 128x128 pixels. "
            f"Found: {image.size}"
        )

    return image


# --------------------------------------------------
# CREATE PORTRAIT
# --------------------------------------------------

def create_portrait(head, ears, rear_hair, front_hair):

    portrait = Image.new(
        "RGBA",
        (128, 128),
        (0, 0, 0, 0)
    )

    # Layer 1: Rear hair.
    portrait.alpha_composite(rear_hair)

    # Layer 2: Ears.
    portrait.alpha_composite(ears)

    # Layer 3: Head.
    portrait.alpha_composite(head)

    # Layer 4: Front hair.
    portrait.alpha_composite(front_hair)

    return portrait


# --------------------------------------------------
# CREATE CONTACT SHEET
# --------------------------------------------------

def create_contact_sheet():

    head_paths = sorted(
        HEADS_DIR.glob("head_*.png")
    )

    if not head_paths:
        raise FileNotFoundError(
            f"No head assets found in {HEADS_DIR}"
        )

    rear_hair = load_asset(
        REAR_HAIR_PATH,
        "Rear hair"
    )

    front_hair = load_asset(
        FRONT_HAIR_PATH,
        "Front hair"
    )

    ears = load_asset(
        EARS_PATH,
        "Standard ears"
    )

    rows = (len(head_paths) + COLUMNS - 1) // COLUMNS

    sheet = Image.new(
        "RGBA",
        (COLUMNS * CELL_WIDTH, rows * CELL_HEIGHT),
        BACKGROUND_COLOR
    )

    draw = ImageDraw.Draw(sheet)

    for index, head_path in enumerate(head_paths):

        print(f"Testing hairstyle with {head_path.name}")

        head = load_asset(
            head_path,
            head_path.name
        )

        portrait = create_portrait(
            head,
            ears,
            rear_hair,
            front_hair
        )

        # Place portrait on white background.
        background = Image.new(
            "RGBA",
            (128, 128),
            BACKGROUND_COLOR
        )

        background.alpha_composite(portrait)

        # Calculate contact sheet position.
        column = index % COLUMNS
        row = index // COLUMNS

        x = column * CELL_WIDTH
        y = row * CELL_HEIGHT

        sheet.alpha_composite(
            background,
            (x + 16, y + 4)
        )

        draw.text(
            (x + 5, y + 135),
            head_path.stem,
            fill=TEXT_COLOR
        )

    output_path = (
        GUIDES_DIR / "hairstyle_short_straight_masculine.png"
    )

    sheet.convert("RGB").save(output_path)

    print("\n===================================")
    print("HAIRSTYLE TEST COMPLETED")
    print("===================================")
    print(f"Head bases tested: {len(head_paths)}")
    print(f"Output: {output_path}")
    print("===================================")


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    required_paths = [
        HEADS_DIR,
        HAIR_DIR,
        EARS_PATH,
        REAR_HAIR_PATH,
        FRONT_HAIR_PATH,
        GUIDES_DIR
    ]

    for path in required_paths:
        if not path.exists():
            raise FileNotFoundError(
                f"Required path not found: {path}"
            )

    create_contact_sheet()


if __name__ == "__main__":
    main()
