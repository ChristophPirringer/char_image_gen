
from pathlib import Path
from PIL import Image, ImageDraw

from fitting_rules import fit_ears


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

HEADS_DIR = PROJECT_ROOT / "assets/anatomy/human/feminine"
MASCULINE_DIR = PROJECT_ROOT / "assets/anatomy/human/masculine"

BODY_PATH = HEADS_DIR / "body_base_01.png"

EARS_PATH = (
    PROJECT_ROOT
    / "assets/facial_features/ears/human/ears_standard_01.png"
)

HAIR_DIR = (
    PROJECT_ROOT / "assets/hair/hairstyles/human/feminine"
)

REAR_HAIR_PATH = HAIR_DIR / "hair_medium_straight_rear_01.png"
FRONT_HAIR_PATH = HAIR_DIR / "hair_medium_straight_front_01.png"

REFERENCE_HEAD_PATH = MASCULINE_DIR / "head_oval_01.png"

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
# LOAD AND VALIDATE ASSET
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




def create_portrait(
    body,
    rear_hair,
    fitted_ears,
    head,
    front_hair
):

    portrait = Image.new(
        "RGBA",
        (128, 128),
        (0, 0, 0, 0)
    )

    # Rear hair behind everything.
    portrait.alpha_composite(rear_hair)

    # Body covers rear hair around neck and shoulders.
    portrait.alpha_composite(body)

    # Ears in front of the body.
    portrait.alpha_composite(fitted_ears)

    # Head covers ear attachment points.
    portrait.alpha_composite(head)

    # Front hair.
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

    body = load_asset(BODY_PATH, "Feminine body base")
    ears = load_asset(EARS_PATH, "Standard ears")

    rear_hair = load_asset(
        REAR_HAIR_PATH,
        "Rear hair"
    )

    front_hair = load_asset(
        FRONT_HAIR_PATH,
        "Front hair"
    )

    reference_head = load_asset(
        REFERENCE_HEAD_PATH,
        "Reference head"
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

        # Fit ears to the current head.
        fitted_ears = fit_ears(
            ears,
            head,
            reference_head
        )

        # Assemble portrait.
        portrait = create_portrait(
            body,
            rear_hair,
            fitted_ears,
            head,
            front_hair
        )

        # Place portrait on white background.
        background = Image.new(
            "RGBA",
            (128, 128),
            BACKGROUND_COLOR
        )

        background.alpha_composite(portrait)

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
        GUIDES_DIR / "hairstyle_medium_straight_feminine.png"
    )

    sheet.convert("RGB").save(output_path)

    print("\n===================================")
    print("FEMININE HAIRSTYLE TEST COMPLETED")
    print("===================================")
    print(f"Head bases tested: {len(head_paths)}")
    print(f"Output: {output_path}")
    print("Automatic ear fitting: enabled")
    print("===================================")


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    required_paths = [
        HEADS_DIR,
        BODY_PATH,
        EARS_PATH,
        HAIR_DIR,
        REAR_HAIR_PATH,
        FRONT_HAIR_PATH,
        REFERENCE_HEAD_PATH,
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
