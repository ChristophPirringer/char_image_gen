
from pathlib import Path
from PIL import Image


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

ASSET_DIR = PROJECT_ROOT / "assets"

EXPECTED_SIZE = (128, 128)

# These directories contain reference material,
# not production assets.
EXCLUDED_DIRECTORIES = {
    "guides",
    "references"
}


# --------------------------------------------------
# ASSET VALIDATION
# --------------------------------------------------

def validate_asset(file_path):

    problems = []

    try:
        with Image.open(file_path) as image:

            image.load()

            # Check actual image format
            if image.format != "PNG":
                problems.append("File is not a PNG")

            # Check dimensions
            if image.size != EXPECTED_SIZE:
                problems.append(
                    f"Incorrect dimensions: {image.size}"
                )

            # Check colour mode
            if image.mode != "RGBA":
                problems.append(
                    f"Incorrect colour mode: {image.mode}"
                )

            # Check alpha channel
            if image.mode == "RGBA":

                alpha = image.getchannel("A")
                alpha_min, alpha_max = alpha.getextrema()

                # Every asset must contain visible pixels
                if alpha_max == 0:
                    problems.append("Image is completely transparent")

                # Backgrounds are allowed to be fully opaque
                is_background = "backgrounds" in file_path.parts

                if not is_background and alpha_min == 255:
                    problems.append(
                        "Expected transparent background"
                    )

                # Determine visible image boundaries
                visible_bounds = alpha.getbbox()

            else:
                visible_bounds = None

            return problems, visible_bounds

    except Exception as error:

        problems.append(f"Could not read image: {error}")

        return problems, None


# --------------------------------------------------
# SCAN ASSET DIRECTORY
# --------------------------------------------------

def validate_all_assets():

    image_files = sorted(
        file
        for file in ASSET_DIR.rglob("*")
        if file.is_file()
        and file.suffix.lower() == ".png"
        and not EXCLUDED_DIRECTORIES.intersection(
            file.relative_to(ASSET_DIR).parts
        )
    )

    if not image_files:
        print("No assets found!")
        return

    passed = 0
    failed = 0

    print("\n===================================")
    print("       ASSET VALIDATION")
    print("===================================\n")

    print(f"Found {len(image_files)} PNG files.\n")

    for file_path in image_files:

        relative_path = file_path.relative_to(PROJECT_ROOT)

        print(f"Checking: {relative_path}")

        problems, bounds = validate_asset(file_path)

        if not problems:

            passed += 1

            print("  RESULT: PASS")
            print(f"  Visible bounds: {bounds}")

        else:

            failed += 1

            print("  RESULT: REVIEW")

            for problem in problems:
                print(f"  - {problem}")

        print()

    # --------------------------------------------------
    # SUMMARY
    # --------------------------------------------------

    print("===================================")
    print("         VALIDATION SUMMARY")
    print("===================================")

    print(f"Total assets: {len(image_files)}")
    print(f"Passed:       {passed}")
    print(f"Failed:       {failed}")

    if failed == 0:
        print("\nAll assets passed technical validation!")
    else:
        print("\nSome assets require attention.")

    print("===================================")


# --------------------------------------------------
# PROGRAM ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":

    validate_all_assets()
