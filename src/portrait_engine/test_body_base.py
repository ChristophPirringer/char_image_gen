
from pathlib import Path
from PIL import Image, ImageDraw

from fitting_rules import fit_ears


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

MASCULINE_DIR = PROJECT_ROOT / "assets/anatomy/human/masculine"
FEMININE_DIR = PROJECT_ROOT / "assets/anatomy/human/feminine"

EARS_DIR = (
    PROJECT_ROOT
    / "assets/facial_features/ears/human"
)

EARS_PATH = EARS_DIR / "ears_standard_01.png"

GUIDES_DIR = PROJECT_ROOT / "assets/guides"

# Reference head used by the existing ear-fitting system.
REFERENCE_HEAD_PATH = MASCULINE_DIR / "head_oval_01.png"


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

def create_portrait(body, fitted_ears, head):

    portrait = Image.new(
        "RGBA",
        (128, 128),
        (0, 0, 0, 0)
    )

    # Layer 1: Body.
    portrait.alpha_composite(body)

    # Layer 2: Automatically fitted ears.
    portrait.alpha_composite(fitted_ears)

    # Layer 3: Head.
    portrait.alpha_composite(head)

    return portrait


# --------------------------------------------------
# CREATE CONTACT SHEET
# --------------------------------------------------

def create_contact_sheet(
    profile,
    head_directory,
    ears,
    reference_head
):

    body_path = head_directory / "body_base_01.png"

    head_paths = sorted(
        head_directory.glob("head_*.png")
    )

    if not head_paths:
        raise FileNotFoundError(
            f"No head assets found in {head_directory}"
        )

    body = load_asset(
        body_path,
        f"{profile} body base"
    )

    rows = (len(head_paths) + COLUMNS - 1) // COLUMNS

    sheet = Image.new(
        "RGBA",
        (COLUMNS * CELL_WIDTH, rows * CELL_HEIGHT),
        BACKGROUND_COLOR
    )

    draw = ImageDraw.Draw(sheet)

    for index, head_path in enumerate(head_paths):

        print(
            f"Testing {profile}: {head_path.name}"
        )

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
            fitted_ears,
            head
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
        GUIDES_DIR / f"body_base_preview_{profile}.png"
    )

    sheet.convert("RGB").save(output_path)

    print(f"Created: {output_path}")


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    required_paths = [
        MASCULINE_DIR,
        FEMININE_DIR,
        EARS_DIR,
        EARS_PATH,
        REFERENCE_HEAD_PATH,
        GUIDES_DIR,
        MASCULINE_DIR / "body_base_01.png",
        FEMININE_DIR / "body_base_01.png"
    ]

    for path in required_paths:
        if not path.exists():
            raise FileNotFoundError(
                f"Required path not found: {path}"
            )

    # Load ears and reference head once.
    ears = load_asset(
        EARS_PATH,
        "Standard ears"
    )

    reference_head = load_asset(
        REFERENCE_HEAD_PATH,
        "Reference head"
    )

    # Test masculine profile.
    create_contact_sheet(
        "masculine",
        MASCULINE_DIR,
        ears,
        reference_head
    )

    # Test feminine profile.
    create_contact_sheet(
        "feminine",
        FEMININE_DIR,
        ears,
        reference_head
    )

    print("\n===================================")
    print("BODY BASE TEST COMPLETED")
    print("===================================")
    print("Masculine heads tested: 9")
    print("Feminine heads tested: 9")
    print("Automatic ear fitting: enabled")
    print("===================================")


if __name__ == "__main__":
    main()
