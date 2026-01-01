"""
Creates a cable holder suitable for sturdy cables
"""

from typing import Union, cast

from build123d import (
    Axis,
    Circle,
    Face,
    Part,
    Pos,
    Rectangle,
    Sketch,
    export_step,
    extrude,
    fillet,
    offset,
)
from ocp_vscode import show

Model = Union[Part, Sketch]


def create_body(width: float, length: float, height: float) -> Part:
    return extrude(
        Pos(width / 2, 0) * Circle(radius=width / 2)
        + Pos(width / 2, length / 2) * Rectangle(width, length)
        + Pos(width / 2, length) * Circle(radius=width / 2),
        amount=height,
    )


def create_brim(thickness: float, size: float, face: Face) -> Part:
    brim = extrude(cast(Sketch, offset(face, size)), thickness)
    return cast(Part, fillet(brim.edges(), radius=thickness / 2 - 0.01))


def create_connector(part: Part, direction: int) -> Part:
    face = part.faces().filter_by(Axis.Z)[-1]
    sketch = cast(Sketch, offset(face, amount=-10.0))
    if direction < 0:
        return part - extrude(sketch, amount=-6.0)
    else:
        return part + extrude(sketch, amount=5.0)


def create_model() -> Model:
    cable_diameter = 6.0
    rotations = 3.0
    height = cable_diameter * rotations
    width = 40.0  # x-axis
    length = 140.0 - width  # y-axis
    brim_thickness = 2.0
    brim_size = 18.0
    body = create_body(width, length, height / 2)
    bottom_face = body.faces().filter_by(Axis.Z)[0]
    bottom_brim = create_brim(
        thickness=brim_thickness, size=brim_size, face=bottom_face
    )
    bottom = bottom_brim + body
    top = bottom.moved(Pos(width + (brim_size * 2) + 10.0, 0))

    bottom = create_connector(bottom, 1)
    top = create_connector(top, -1)

    return bottom + top


if __name__ == "__main__":
    model = create_model()
    show(model)
    export_step(model, "out/cable_holder.step")
