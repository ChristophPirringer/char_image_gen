
from fitting import (
    find_left_edge,
    calculate_offset,
    shift_pair_symmetrically,
)


# --------------------------------------------------
# EAR FITTING SETTINGS
# --------------------------------------------------

# Vertical rows used to measure the head outline.
# These can be adjusted after visual testing.
EAR_ROWS = range(41, 58)

# Centre line of our 128x128 portrait.
CENTER_X = 64


# --------------------------------------------------
# EAR FITTING
# --------------------------------------------------

def fit_ears(ears, head, reference_head):
    """
    Position a paired ear asset to fit a particular head.

    Assumptions:
        - All head bases are symmetrical.
        - The ear asset was created for reference_head.
        - The ear asset uses a 128x128 canvas.
        - The ears are positioned in the left and right halves.

    ears:
        Paired ear image (RGBA).

    head:
        Target head base (RGBA).

    reference_head:
        Head base used when creating the ear asset.

    Returns:
        A transparent image containing the fitted ears.
    """

    # Check that all images have the same dimensions.
    if ears.size != head.size or head.size != reference_head.size:
        raise ValueError(
            "Ears, target head and reference head "
            "must have identical dimensions."
        )

    if ears.size != (128, 128):
        raise ValueError(
            "Ear fitting currently requires 128x128 images."
        )

    # Find the left edge of the reference head.
    reference_edge = find_left_edge(
        reference_head,
        EAR_ROWS,
        CENTER_X
    )

    # Find the left edge of the target head.
    target_edge = find_left_edge(
        head,
        EAR_ROWS,
        CENTER_X
    )

    # Calculate the required horizontal movement.
    dx = calculate_offset(
        reference_edge,
        target_edge
    )

    # Move both ears symmetrically.
    fitted_ears = shift_pair_symmetrically(
        ears,
        dx,
        CENTER_X
    )

    return fitted_ears
