"""
Gridfinity box generator - Learning build123d
"""

from build123d import (
    Part,
    Pos,
    Rectangle,
    export_step,
    extrude,
)
from ocp_vscode import show


def create_model() -> Part:
    sketch = Rectangle(10, 10)
    return extrude(Pos(0, 0, 0) * sketch, amount=10)


if __name__ == "__main__":
    my_box = create_model()
    show(my_box)
    export_step(my_box, "out/template.step")
