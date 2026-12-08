
import json
from pathlib import Path
from PIL import Image


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

SKIN_PALETTE_PATH = (
    PROJECT_ROOT / "assets/palettes/skin_palettes.json"
)


# --------------------------------------------------
# LOAD PALETTES
# --------------------------------------------------

def load_skin_palettes():

    with open(
        SKIN_PALETTE_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


# --------------------------------------------------
# CONVERT HEX COLOUR TO RGB
# --------------------------------------------------

def hex_to_rgb(hex_colour):

    hex_colour = hex_colour.lstrip("#")

    return tuple(
        int(hex_colour[index:index + 2], 16)
        for index in (0, 2, 4)
    )


# --------------------------------------------------
# RECOLOUR IMAGE
# --------------------------------------------------

def recolor_image(image, palette_name, palette_data=None):
    """
    Replace exact RGB colours in an RGBA image.

    Transparent pixels remain unchanged.
    Unmapped colours remain unchanged.
    Alpha values are preserved.

    image:
        Original PIL image.

    palette_name:
        Name of the selected palette.

    palette_data:
        Optional loaded palette configuration.
        If omitted, the skin palette file is loaded.
    """

    if palette_data is None:
        palette_data = load_skin_palettes()

    palettes = palette_data["palettes"]
    source_palette = palette_data["source_palette"]

    if palette_name not in palettes:
        raise ValueError(
            f"Unknown skin palette: {palette_name}"
        )

    selected_palette = palettes[palette_name]

    # Create a mapping from original RGB values
    # to the selected palette's RGB values.
    colour_mapping = {}

    for role, source_hex in source_palette.items():

        if role == "preserved":
            continue

        target_hex = selected_palette[role]

        source_rgb = hex_to_rgb(source_hex)
        target_rgb = hex_to_rgb(target_hex)

        colour_mapping[source_rgb] = target_rgb

    # Convert image to RGBA.
    image = image.convert("RGBA")

    recoloured_pixels = []

    for red, green, blue, alpha in image.getdata():

        original_rgb = (red, green, blue)

        if alpha > 0 and original_rgb in colour_mapping:

            new_rgb = colour_mapping[original_rgb]

            recoloured_pixels.append((
                new_rgb[0],
                new_rgb[1],
                new_rgb[2],
                alpha
            ))

        else:
            # Preserve all unmapped pixels.
            recoloured_pixels.append((
                red,
                green,
                blue,
                alpha
            ))

    result = Image.new("RGBA", image.size)

    result.putdata(recoloured_pixels)

    return result
