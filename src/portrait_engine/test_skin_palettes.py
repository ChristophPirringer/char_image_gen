
from pathlib import Path
from PIL import Image, ImageDraw

from palette import recolor_image, load_skin_palettes
from fitting_rules import fit_ears


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

MASCULINE_DIR = PROJECT_ROOT / "assets/anatomy/human/masculine"
FEMININE_DIR = PROJECT_ROOT / "assets/anatomy/human/feminine"

EARS_PATH = (
    PROJECT_ROOT
    / "assets/facial_features/ears/human/ears_standard_01.png"
)

NOSE_PATH = (
    PROJECT_ROOT
    / "assets/facial_features/noses/human/nose_standard_01.png"
)

REFERENCE_HEAD_PATH = MASCULINE_DIR / "head_oval_01.png"

GUIDES_DIR = PROJECT_ROOT / "assets/guides"


# --------------------------------------------------
# PREVIEW SETTINGS
# --------------------------------------------------

PALETTE_NAMES = [
    "light",
    "medium",
    "olive",
    "dark"
]

PROFILES = {
    "masculine": MASCULINE_DIR,
    "feminine": FEMININE_DIR
}

CELL_WIDTH = 160
CELL_HEIGHT = 155

BACKGROUND_COLOR = (255, 255, 255, 255)
TEXT_COLOR = (0, 0, 0, 255)


# --------------------------------------------------
# LOAD ASSET
# --------------------------------------------------

def load_asset(path, name):

    if not path.exists():
        raise FileNotFoundError(
            f"{name} not found: {path}"
        )

    image = Image.open(path).convert("RGBA")

    if image.size != (128, 128):
        raise ValueError(
            f"{name} must be 128x128 pixels. "
            f"Found: {image.size}"
        )

    return image


# --------------------------------------------------
# CREATE PORTRAIT
# --------------------------------------------------

def create_portrait(
    body,
    ears,
    head,
    nose
):

    portrait = Image.new(
        "RGBA",
        (128, 128),
        (0, 0, 0, 0)
    )

    # Body first.
    portrait.alpha_composite(body)

    # Ears in front of body, behind head.
    portrait.alpha_composite(ears)

    # Head covers ear attachment points.
    portrait.alpha_composite(head)

    # Nose on top of head.
    portrait.alpha_composite(nose)

    return portrait


# --------------------------------------------------
# CREATE PALETTE PREVIEW
# --------------------------------------------------

def create_preview():

    palette_data = load_skin_palettes()

    # Load original assets.
    ears_original = load_asset(
        EARS_PATH,
        "Standard ears"
    )

    nose_original = load_asset(
        NOSE_PATH,
        "Standard nose"
    )

    reference_head = load_asset(
        REFERENCE_HEAD_PATH,
        "Reference head"
    )

    # Create a contact sheet.
    sheet = Image.new(
        "RGBA",
        (
            len(PROFILES) * CELL_WIDTH,
            len(PALETTE_NAMES) * CELL_HEIGHT
        ),
        BACKGROUND_COLOR
    )

    draw = ImageDraw.Draw(sheet)

    for row, palette_name in enumerate(PALETTE_NAMES):

        for column, (profile, directory) in enumerate(PROFILES.items()):

            print(
                f"Creating {profile} portrait "
                f"with {palette_name} skin"
            )

            # Load profile-specific assets.
            head = load_asset(
                directory / "head_oval_01.png",
                f"{profile} head"
            )

            body = load_asset(
                directory / "body_base_01.png",
                f"{profile} body"
            )

            # Fit ears to the original head.
            fitted_ears = fit_ears(
                ears_original,
                head,
                reference_head
            )

            # Apply the selected skin palette.
            recoloured_head = recolor_image(
                head,
                palette_name,
                palette_data
            )

            recoloured_body = recolor_image(
                body,
                palette_name,
                palette_data
            )

            recoloured_ears = recolor_image(
                fitted_ears,
                palette_name,
                palette_data
            )

            recoloured_nose = recolor_image(
                nose_original,
                palette_name,
                palette_data
            )

            # Assemble portrait.
            portrait = create_portrait(
                recoloured_body,
                recoloured_ears,
                recoloured_head,
                recoloured_nose
            )

            # Add white background.
            background = Image.new(
                "RGBA",
                (128, 128),
                BACKGROUND_COLOR
            )

            background.alpha_composite(portrait)

            # Position on contact sheet.
            x = column * CELL_WIDTH
            y = row * CELL_HEIGHT

            sheet.alpha_composite(
                background,
                (x + 16, y + 4)
            )

            draw.text(
                (x + 5, y + 135),
                f"{profile} / {palette_name}",
                fill=TEXT_COLOR
            )

    # Save preview.
    output_path = (
        GUIDES_DIR / "skin_palette_preview.png"
    )

    sheet.convert("RGB").save(output_path)

    print("\n===================================")
    print("SKIN PALETTE TEST COMPLETED")
    print("===================================")
    print(f"Palettes tested: {len(PALETTE_NAMES)}")
    print(f"Profiles tested: {len(PROFILES)}")
    print(f"Output: {output_path}")
    print("Original assets were not modified.")
    print("===================================")


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    required_paths = [
        MASCULINE_DIR,
        FEMININE_DIR,
        EARS_PATH,
        NOSE_PATH,
        REFERENCE_HEAD_PATH,
        GUIDES_DIR
    ]

    for path in required_paths:
        if not path.exists():
            raise FileNotFoundError(
                f"Required path not found: {path}"
            )

    create_preview()


if __name__ == "__main__":
    main()
