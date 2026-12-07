
from PIL import Image
from statistics import median


# --------------------------------------------------
# GENERAL IMAGE MEASUREMENTS
# --------------------------------------------------

def find_left_edge(image, rows, center_x=64):
    """
    Detect the left edge of an image across selected rows.

    Uses the alpha channel to identify visible pixels.

    image:
        RGBA image to examine.

    rows:
        Range of vertical coordinates to examine.

    center_x:
        Vertical centre line of the image.

    Returns:
        Median horizontal position of the detected edges.
    """

    edges = []

    for y in rows:
        for x in range(center_x):
            alpha = image.getpixel((x, y))[3]

            if alpha > 0:
                edges.append(x)
                break

    if not edges:
        raise ValueError(
            "Could not detect the left edge in the specified region."
        )

    return median(edges)


def find_right_edge(image, rows, center_x=64):
    """
    Detect the right edge of an image across selected rows.

    Assumes the image is centred at center_x.

    Returns:
        Median horizontal position of the detected edges.
    """

    edges = []

    for y in rows:
        for x in range(image.width - 1, center_x - 1, -1):
            alpha = image.getpixel((x, y))[3]

            if alpha > 0:
                edges.append(x)
                break

    if not edges:
        raise ValueError(
            "Could not detect the right edge in the specified region."
        )

    return median(edges)


# --------------------------------------------------
# POSITION CALCULATIONS
# --------------------------------------------------

def calculate_offset(reference_position, target_position):
    """
    Calculate the difference between two positions.

    Returns the integer offset needed to move an asset
    from its reference position to its target position.
    """

    return round(target_position - reference_position)


# --------------------------------------------------
# IMAGE POSITIONING
# --------------------------------------------------

def shift_image(image, dx=0, dy=0, canvas_size=None):
    """
    Shift an image horizontally and/or vertically.

    The image is placed on a new transparent canvas.

    image:
        RGBA image to position.

    dx:
        Horizontal movement in pixels.

    dy:
        Vertical movement in pixels.

    canvas_size:
        Optional output canvas size.
        Defaults to the original image size.
    """

    if canvas_size is None:
        canvas_size = image.size

    result = Image.new("RGBA", canvas_size, (0, 0, 0, 0))

    result.alpha_composite(image, dest=(dx, dy))

    return result


# --------------------------------------------------
# SYMMETRICAL POSITIONING
# --------------------------------------------------

def shift_pair_symmetrically(image, dx, center_x=64):
    """
    Shift a paired image symmetrically around its centre.

    The image must contain:
        Left component in the left half.
        Right component in the right half.

    dx:
        Horizontal movement of the left component.
        The right component moves in the opposite direction.

    Assumes a 128x128 canvas and symmetrical placement.
    """

    left_component = image.crop(
        (0, 0, center_x, image.height)
    )

    right_component = image.crop(
        (center_x, 0, image.width, image.height)
    )

    result = Image.new("RGBA", image.size, (0, 0, 0, 0))

    result.alpha_composite(
        left_component,
        dest=(dx, 0)
    )

    result.alpha_composite(
        right_component,
        dest=(center_x - dx, 0)
    )

    return result
