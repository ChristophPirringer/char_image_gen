
from pathlib import Path
from PIL import Image, ImageDraw
from fitting_rules import fit_ears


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

EARS_DIR = (
    PROJECT_ROOT / "assets/facial_features/ears/human"
)

GUIDES_DIR = PROJECT_ROOT / "assets/guides"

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
# CREATE CONTACT SHEET
# --------------------------------------------------

def create_contact_sheet(
    ear_name,
    ears,
    profile,
    head_directory,
    reference_head
):
    """
    Fit one ear variation to every head in a profile
    and create a labelled comparison sheet.
    """

    head_paths = sorted(head_directory.glob("head_*.png"))

    if not head_paths:
        print(f"No head assets found in {head_directory}")
        return

    rows = (len(head_paths) + COLUMNS - 1) // COLUMNS

    sheet = Image.new(
        "RGBA",
        (COLUMNS * CELL_WIDTH, rows * CELL_HEIGHT),
        BACKGROUND_COLOR
    )

    draw = ImageDraw.Draw(sheet)

    for index, head_path in enumerate(head_paths):

        print(
            f"Testing {ear_name} with "
            f"{profile}: {head_path.name}"
        )

        # Load the head.
        head = Image.open(head_path).convert("RGBA")

        # Fit the ears to this head.
        fitted_ears = fit_ears(
            ears,
            head,
            reference_head
        )

        # Composite ears first, then head.
        portrait = Image.new(
            "RGBA",
            (128, 128),
            (0, 0, 0, 0)
        )

        portrait.alpha_composite(fitted_ears)
        portrait.alpha_composite(head)

        # Calculate contact sheet position.
        column = index % COLUMNS
        row = index // COLUMNS

        x = column * CELL_WIDTH
        y = row * CELL_HEIGHT

        # Place portrait on white background.
        background = Image.new(
            "RGBA",
            (128, 128),
            BACKGROUND_COLOR
        )

        background.alpha_composite(portrait)

        sheet.alpha_composite(
            background,
            (x + 16, y + 4)
        )

        # Add filename below portrait.
        draw.text(
            (x + 5, y + 135),
            head_path.stem,
            fill=TEXT_COLOR
        )

    # Save comparison sheet.
    output_path = (
        GUIDES_DIR
        / f"ear_fitting_{ear_name}_{profile}.png"
    )

    sheet.convert("RGB").save(output_path)

    print(f"Created: {output_path}")


# --------------------------------------------------
# MAIN TEST
# --------------------------------------------------

def main():

    # Check required directories and reference head.
    required_paths = [
        MASCULINE_DIR,
        FEMININE_DIR,
        EARS_DIR,
        GUIDES_DIR,
        REFERENCE_HEAD_PATH
    ]

    for path in required_paths:
        if not path.exists():
            raise FileNotFoundError(
                f"Required path not found: {path}"
            )

    # Load reference head.
    reference_head = Image.open(
        REFERENCE_HEAD_PATH
    ).convert("RGBA")

    # Find all ear assets.
    ear_paths = sorted(
        EARS_DIR.glob("ears_*.png")
    )

    if not ear_paths:
        raise FileNotFoundError(
            f"No ear assets found in {EARS_DIR}"
        )

    print(f"\nFound {len(ear_paths)} ear assets.\n")

    # Test every ear variation.
    for ear_path in ear_paths:

        print(f"\n{'=' * 50}")
        print(f"Testing ear asset: {ear_path.name}")
        print(f"{'=' * 50}")

        ears = Image.open(ear_path).convert("RGBA")

        # Use filename without extension.
        ear_name = ear_path.stem

        # Test masculine heads.
        create_contact_sheet(
            ear_name,
            ears,
            "masculine",
            MASCULINE_DIR,
            reference_head
        )

        # Test feminine heads.
        create_contact_sheet(
            ear_name,
            ears,
            "feminine",
            FEMININE_DIR,
            reference_head
        )

    print("\n===================================")
    print("ALL EAR FITTING TESTS COMPLETED")
    print("===================================")
    print(f"Ear assets tested: {len(ear_paths)}")
    print("Head bases tested: 18")
    print(f"Comparison sheets: {len(ear_paths) * 2}")
    print("===================================")


if __name__ == "__main__":
    main()
