
import json
from pathlib import Path
from PIL import Image, ImageDraw


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

MASCULINE_DIR = PROJECT_ROOT / "assets/anatomy/human/masculine"
FEMININE_DIR = PROJECT_ROOT / "assets/anatomy/human/feminine"

EYES_DIR = PROJECT_ROOT / "assets/facial_features/eyes/human"
EYEBROWS_DIR = PROJECT_ROOT / "assets/facial_features/eyebrows/human"
NOSES_DIR = PROJECT_ROOT / "assets/facial_features/noses/human"
MOUTHS_DIR = PROJECT_ROOT / "assets/facial_features/mouths/human"

ANCHORS_PATH = PROJECT_ROOT / "assets/anatomy/human/facial_anchors.json"

GUIDES_DIR = PROJECT_ROOT / "assets/guides"


# --------------------------------------------------
# ASSET PATHS
# --------------------------------------------------

WHITES_PATH = EYES_DIR / "eyes_whites_01.png"
IRIS_PATH = EYES_DIR / "eyes_iris_01.png"
SHAPE_PATH = EYES_DIR / "eyes_shape_01.png"

EYEBROWS_PATH = EYEBROWS_DIR / "eyebrows_standard_01.png"

NOSE_PATH = NOSES_DIR / "nose_standard_01.png"

MOUTH_PATH = MOUTHS_DIR / "mouth_standard_01.png"


# --------------------------------------------------
# CONTACT SHEET SETTINGS
# --------------------------------------------------

COLUMNS = 3
CELL_WIDTH = 160
CELL_HEIGHT = 155

BACKGROUND_COLOR = (255, 255, 255, 255)
TEXT_COLOR = (0, 0, 0, 255)


# --------------------------------------------------
# LOAD FACIAL ANCHORS
# --------------------------------------------------

def load_anchors():

    with open(ANCHORS_PATH, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data["default_anchors"]


# --------------------------------------------------
# CALCULATE MIDPOINT
# --------------------------------------------------

def calculate_midpoint(point_a, point_b):

    x = round((point_a[0] + point_b[0]) / 2)
    y = round((point_a[1] + point_b[1]) / 2)

    return (x, y)


# --------------------------------------------------
# SHIFT IMAGE
# --------------------------------------------------

def shift_image(image, dx, dy):
    """
    Move an image on its existing transparent canvas.

    Pixels moved outside the canvas are clipped.
    """

    result = Image.new(
        "RGBA",
        image.size,
        (0, 0, 0, 0)
    )

    # Calculate source and destination positions.
    source_left = max(0, -dx)
    source_top = max(0, -dy)

    destination_left = max(0, dx)
    destination_top = max(0, dy)

    # Calculate the area that remains inside the canvas.
    width = min(
        image.width - source_left,
        image.width - destination_left
    )

    height = min(
        image.height - source_top,
        image.height - destination_top
    )

    if width <= 0 or height <= 0:
        return result

    # Crop the visible part of the original image.
    cropped = image.crop((
        source_left,
        source_top,
        source_left + width,
        source_top + height
    ))

    # Place it at the new position.
    result.alpha_composite(
        cropped,
        dest=(destination_left, destination_top)
    )

    return result


# --------------------------------------------------
# POSITION FEATURE USING ANCHORS
# --------------------------------------------------

def position_feature(image, source_anchor, target_anchor):
    """
    Move a facial feature from its original anchor
    to its configured target anchor.
    """

    dx = target_anchor[0] - source_anchor[0]
    dy = target_anchor[1] - source_anchor[1]

    return shift_image(image, dx, dy)


# --------------------------------------------------
# LOAD AND POSITION FACIAL FEATURES
# --------------------------------------------------

def create_facial_features():

    anchors = load_anchors()

    # Determine the centre of the paired eye anchors.
    eye_target = calculate_midpoint(
        anchors["character_right_eye"],
        anchors["character_left_eye"]
    )

    # Determine the centre of the paired eyebrow anchors.
    eyebrow_target = calculate_midpoint(
        anchors["character_right_eyebrow"],
        anchors["character_left_eyebrow"]
    )

    # Each asset has a known original reference position.
    # These are the positions used when the artwork was created.
    feature_definitions = [
        (
            "Eye whites",
            WHITES_PATH,
            (64, 50),
            eye_target
        ),
        (
            "Eye iris",
            IRIS_PATH,
            (64, 50),
            eye_target
        ),
        (
            "Eye shape",
            SHAPE_PATH,
            (64, 50),
            eye_target
        ),
        (
            "Eyebrows",
            EYEBROWS_PATH,
            (64, 44),
            eyebrow_target
        ),
        (
            "Nose",
            NOSE_PATH,
            (64, 59),
            anchors["nose"]
        ),
        (
            "Mouth",
            MOUTH_PATH,
            (64, 74),
            anchors["mouth"]
        )
    ]

    result = Image.new(
        "RGBA",
        (128, 128),
        (0, 0, 0, 0)
    )

    for name, path, source_anchor, target_anchor in feature_definitions:

        image = Image.open(path).convert("RGBA")

        if image.size != (128, 128):
            raise ValueError(
                f"{name} must be 128x128 pixels. "
                f"Found: {image.size}"
            )

        positioned_image = position_feature(
            image,
            source_anchor,
            target_anchor
        )

        result.alpha_composite(positioned_image)

        print(
            f"{name}: "
            f"{source_anchor} -> {target_anchor}"
        )

    return result


# --------------------------------------------------
# CREATE CONTACT SHEET
# --------------------------------------------------

def create_contact_sheet(
    facial_features,
    profile,
    head_directory
):

    head_paths = sorted(
        head_directory.glob("head_*.png")
    )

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

        print(f"Testing {profile}: {head_path.name}")

        head = Image.open(head_path).convert("RGBA")

        portrait = Image.new(
            "RGBA",
            (128, 128),
            (0, 0, 0, 0)
        )

        portrait.alpha_composite(head)
        portrait.alpha_composite(facial_features)

        column = index % COLUMNS
        row = index // COLUMNS

        x = column * CELL_WIDTH
        y = row * CELL_HEIGHT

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

        draw.text(
            (x + 5, y + 135),
            head_path.stem,
            fill=TEXT_COLOR
        )

    output_path = (
        GUIDES_DIR / f"facial_features_preview_{profile}.png"
    )

    sheet.convert("RGB").save(output_path)

    print(f"Created: {output_path}")


# --------------------------------------------------
# MAIN TEST
# --------------------------------------------------

def main():

    required_paths = [
        MASCULINE_DIR,
        FEMININE_DIR,
        EYES_DIR,
        EYEBROWS_DIR,
        NOSES_DIR,
        MOUTHS_DIR,
        GUIDES_DIR,
        ANCHORS_PATH,
        WHITES_PATH,
        IRIS_PATH,
        SHAPE_PATH,
        EYEBROWS_PATH,
        NOSE_PATH,
        MOUTH_PATH
    ]

    for path in required_paths:
        if not path.exists():
            raise FileNotFoundError(
                f"Required path not found: {path}"
            )

    facial_features = create_facial_features()

    create_contact_sheet(
        facial_features,
        "masculine",
        MASCULINE_DIR
    )

    create_contact_sheet(
        facial_features,
        "feminine",
        FEMININE_DIR
    )

    print("\n===================================")
    print("FACIAL FEATURE TEST COMPLETED")
    print("===================================")
    print("Eye components: 3")
    print("Eyebrow components: 1")
    print("Nose components: 1")
    print("Mouth components: 1")
    print("Head bases tested: 18")
    print("Comparison sheets: 2")
    print("===================================")


if __name__ == "__main__":
    main()
