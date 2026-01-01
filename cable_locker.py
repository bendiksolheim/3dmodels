"""
Creates a small locking mechanism for cables
"""

from typing import Union, cast

from build123d import (
    Circle,
    Part,
    Pos,
    Sketch,
    export_step,
    extrude,
    offset,
)
from ocp_vscode import show

Model = Union[Part, Sketch]


def create_cable_locker(cable_diameter: float, locker_length: float) -> Part:
    cable_radius = (cable_diameter - 1.0) / 2
    cable_lock_inner = cast(Sketch, Circle(radius=cable_radius))
    cable_lock_outer = cast(Sketch, offset(cable_lock_inner, amount=1.0))
    cable_lock_opening = cast(Sketch, offset(cable_lock_outer, amount=1.0))
    cable_lock = cable_lock_outer - cable_lock_inner
    cable_lock = (
        cable_lock
        + cable_lock.moved(Pos(cable_diameter + 1.0, 0.0))
        - cable_lock_opening.moved(Pos(cable_radius + 1.0, cable_radius + 2.0))
    )

    return extrude(cable_lock, amount=locker_length)


def create_model() -> Model:
    cable_diameter = 6.0
    locker_length = 30.0
    cable_locker = create_cable_locker(cable_diameter, locker_length)

    return cable_locker


if __name__ == "__main__":
    model = create_model()
    show(model)
    export_step(model, "out/cable_lock.step")
