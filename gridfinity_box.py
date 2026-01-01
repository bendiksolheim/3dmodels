"""
Gridfinity box generator - Learning build123d
"""

from typing import cast

from build123d import (
    Axis,
    Part,
    Pos,
    Rectangle,
    Sketch,
    export_step,
    extrude,
    fillet,
    loft,
    offset,
)
from ocp_vscode import show

# Gridfinity constants (in mm)
GRID_SIZE = 42.0  # Standard gridfinity grid
TOLERANCE = 0.5  # Clearance for stacking
BASE_HEIGHT = 7.0
CORNER_RADIUS = 3.75
WALL_THICKNESS = 2.85


def gridfinity_bin_base(perimeter: Sketch, width: int, length: int) -> Part:
    base_sketch = Rectangle(GRID_SIZE - TOLERANCE, GRID_SIZE - TOLERANCE)
    base_sketch = cast(Sketch, fillet(base_sketch.vertices(), radius=CORNER_RADIUS))
    bin_base_heights = [0.8, 1.8, 2.15, 2.25]
    base_top_sketch = base_sketch
    base_mid_sketch = cast(Sketch, offset(base_sketch, -2.15))
    base_bottom_sketch = cast(Sketch, offset(base_mid_sketch, -0.8))

    # Step 1: create repeatable base
    base_bottom_section = loft(
        [
            Pos(0, 0, 0) * base_bottom_sketch,
            Pos(0, 0, bin_base_heights[0]) * base_mid_sketch,
        ]
    )

    base_mid_section = extrude(
        Pos(0, 0, bin_base_heights[0]) * base_mid_sketch, amount=bin_base_heights[1]
    )

    base_top_section = loft(
        [
            Pos(0, 0, bin_base_heights[0] + bin_base_heights[1]) * base_mid_sketch,
            Pos(0, 0, bin_base_heights[0] + bin_base_heights[1] + bin_base_heights[2])
            * base_top_sketch,
        ]
    )

    repeatable_base = base_bottom_section + base_mid_section + base_top_section
    base = Part()  # pyright: ignore[reportCallIssue]

    for x in range(0, width):
        for y in range(0, length):
            base += repeatable_base.located(Pos(x * GRID_SIZE, y * GRID_SIZE, 0))

    base.move(
        Pos(
            (GRID_SIZE / 2) - (GRID_SIZE * width / 2),
            (GRID_SIZE / 2) - (GRID_SIZE * length / 2),
            0,
        )
    )

    base_bin_section = extrude(
        Pos(
            0,
            0,
            bin_base_heights[0] + bin_base_heights[1] + bin_base_heights[2],
        )
        * perimeter,
        amount=bin_base_heights[3],
    )

    return base + base_bin_section


def gridfinity_bin_main(bin_base: Part, perimeter: Sketch, height_units: int) -> Part:
    if height_units <= 1:
        return Part()  # pyright: ignore[reportCallIssue]
    else:
        bin_top = bin_base.faces().sort_by(Axis.Z)[-1].location.position.Z
        return extrude(
            Pos(0, 0, bin_top) * perimeter, amount=(height_units - 1) * BASE_HEIGHT
        )


def hollow_bin(bin: Part, perimeter: Sketch, height_units: int) -> Part:
    bin_top = bin.faces().sort_by(Axis.Z)[-1].location.position.Z
    inside_sketch = cast(
        Sketch, offset(Pos(0, 0, bin_top) * perimeter, -WALL_THICKNESS)
    )
    return bin - extrude(
        inside_sketch, amount=-((height_units - 1) * BASE_HEIGHT + 1.25)
    )


def gridfinity_box(x_units: int = 1, y_units: int = 1, height_units: int = 3) -> Part:
    """
    Create a basic gridfinity box.

    Args:
        x_units: Number of grid units in X direction
        y_units: Number of grid units in Y direction
        height_units: Height in 7mm units (not including base)
    """
    # Calculate dimensions
    outer_width = x_units * GRID_SIZE - TOLERANCE
    outer_length = y_units * GRID_SIZE - TOLERANCE
    total_height = height_units * BASE_HEIGHT

    print(f"Creating box: {outer_width}mm x {outer_length}mm x {total_height}mm")

    perimeter = Rectangle(outer_width, outer_length)
    perimeter = cast(Sketch, fillet(perimeter.vertices(), radius=CORNER_RADIUS))
    bin_base = gridfinity_bin_base(perimeter, x_units, y_units)
    bin_main = gridfinity_bin_main(bin_base, perimeter, height_units)
    bin = hollow_bin(bin_main + bin_base, perimeter, height_units)

    return bin


if __name__ == "__main__":
    x_units = 1
    y_units = 2
    height_units = 5
    my_box = gridfinity_box(x_units, y_units, height_units)
    show(my_box)
    export_step(my_box, f"out/bin_{x_units}_{y_units}_{height_units}.step")
