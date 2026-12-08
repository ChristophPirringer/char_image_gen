
from pathlib import Path
from collections import Counter, defaultdict
from PIL import Image


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

ASSET_DIRECTORIES = {
    "masculine_heads": (
        PROJECT_ROOT / "assets/anatomy/human/masculine"
    ),
    "feminine_heads": (
        PROJECT_ROOT / "assets/anatomy/human/feminine"
    ),
    "ears": (
        PROJECT_ROOT / "assets/facial_features/ears/human"
    ),
    "noses": (
        PROJECT_ROOT / "assets/facial_features/noses/human"
    )
}

BODY_FILES = [
    PROJECT_ROOT / "assets/anatomy/human/masculine/body_base_01.png",
    PROJECT_ROOT / "assets/anatomy/human/feminine/body_base_01.png"
]

OUTPUT_PATH = (
    PROJECT_ROOT / "assets/guides/skin_palette_audit.txt"
)


# --------------------------------------------------
# FIND ASSETS
# --------------------------------------------------

def find_assets():

    asset_paths = []

    # Find head, ear and nose assets.
    for category, directory in ASSET_DIRECTORIES.items():

        if not directory.exists():
            print(f"Warning: Directory not found: {directory}")
            continue

        if category in ("masculine_heads", "feminine_heads"):
            pattern = "head_*.png"

        elif category == "ears":
            pattern = "ears_*.png"

        else:
            pattern = "nose_*.png"

        for path in sorted(directory.glob(pattern)):
            asset_paths.append((category, path))

    # Add body assets.
    for path in BODY_FILES:

        if path.exists():
            asset_paths.append(("body", path))
        else:
            print(f"Warning: Body asset not found: {path}")

    return asset_paths


# --------------------------------------------------
# ANALYSE ONE IMAGE
# --------------------------------------------------

def analyse_image(path):

    image = Image.open(path).convert("RGBA")

    if image.size != (128, 128):
        raise ValueError(
            f"Unexpected dimensions in {path.name}: {image.size}"
        )

    colours = Counter()

    for red, green, blue, alpha in image.getdata():

        # Ignore fully transparent pixels.
        if alpha == 0:
            continue

        # Count RGB colours, ignoring alpha.
        # The recolouring system will preserve alpha.
        colour = (red, green, blue)

        colours[colour] += 1

    return colours


# --------------------------------------------------
# FORMAT COLOUR
# --------------------------------------------------

def format_colour(colour):

    red, green, blue = colour

    hexadecimal = (
        f"#{red:02X}{green:02X}{blue:02X}"
    )

    return (
        f"{hexadecimal} "
        f"RGB({red}, {green}, {blue})"
    )


# --------------------------------------------------
# CREATE AUDIT REPORT
# --------------------------------------------------

def create_report():

    assets = find_assets()

    if not assets:
        raise FileNotFoundError(
            "No skin-bearing assets were found."
        )

    report = []

    # Aggregate colour usage.
    total_colours = Counter()

    # Track which assets use each colour.
    colour_assets = defaultdict(list)

    report.append("=" * 65)
    report.append("SKIN PALETTE AUDIT")
    report.append("=" * 65)

    report.append("")
    report.append(f"Assets analysed: {len(assets)}")
    report.append("")

    # Analyse every asset individually.
    for category, path in assets:

        colours = analyse_image(path)

        total_colours.update(colours)

        report.append("-" * 65)
        report.append(f"ASSET: {path.name}")
        report.append(f"CATEGORY: {category}")
        report.append(f"UNIQUE COLOURS: {len(colours)}")
        report.append("")

        for colour, count in colours.most_common():

            colour_assets[colour].append(path.name)

            report.append(
                f"{format_colour(colour):30} "
                f"Pixels: {count:5}"
            )

        report.append("")

    # Aggregate results.
    report.append("=" * 65)
    report.append("AGGREGATE COLOUR PALETTE")
    report.append("=" * 65)
    report.append("")

    report.append(
        f"Total unique RGB colours: {len(total_colours)}"
    )

    report.append("")

    for colour, count in total_colours.most_common():

        report.append(
            f"{format_colour(colour):30} "
            f"Pixels: {count:7} "
            f"Assets: {len(colour_assets[colour]):2}"
        )

        report.append(
            "    Used in: "
            + ", ".join(colour_assets[colour])
        )

    report.append("")
    report.append("=" * 65)
    report.append("END OF AUDIT")
    report.append("=" * 65)

    # Save report.
    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        file.write("\n".join(report))

    print("\n".join(report))

    print("")
    print(f"Report saved to: {OUTPUT_PATH}")


# --------------------------------------------------
# MAIN
# --------------------------------------------------

if __name__ == "__main__":
    create_report()
