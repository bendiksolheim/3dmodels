from math import radians, tan

from build123d import (
    Align,
    Axis,
    BuildLine,
    BuildPart,
    BuildSketch,
    Cylinder,
    Helix,
    Mode,
    Part,
    RegularPolygon,
    Sketch,
    Transition,
    Trapezoid,
    add,
    edges,
    export_stl,
    extrude,
    fillet,
    sweep,
    vertices,
)
from ocp_vscode import show

# Hard Coded ACME-Like Specs:
flank_angle = 75.0  # slope of thread walls; steep like mountains (M‑series) or gentler like ramps (Trapezoid)
stub_factor = 0.25  # how tall ridges are compared to spacing; full mountains (0.50) vs. stubby hills (0.30)
crest_flat_factor = (
    0.5  # width of ridge tops; mesas if wide, sharp ridge lines if narrow
)
fillet_r = 0.1  # smoothing radius at corners; like sanding edges so they’re rounded

# Common derivatives:
H = lambda pitch: stub_factor * pitch
TOL = lambda static_tolerance, major_d: 1 + (
    static_tolerance / major_d
)  # static tolerance for inserts


def trapezoidal_profile(
    major_d: float, pitch: float, length: float, lefthand: bool = False
) -> Sketch:
    beta = 90.0 - flank_angle / 2.0  # bottom interior angle of trapezoid (each side)
    crest_w = crest_flat_factor * pitch
    bottom_w = crest_w + 2.0 * H(pitch) / tan(radians(beta))

    prof = Sketch()
    with BuildSketch() as s:
        Trapezoid(
            width=bottom_w,
            height=2 * H(pitch),
            left_side_angle=beta,
            right_side_angle=beta,
        )
        if fillet_r > 0:
            fillet(vertices(), fillet_r)
        prof = s.sketch
    return prof


def core_segment(major_d: float, pitch: float, length: float) -> Part:
    r_core = major_d / 2 - H(pitch)
    with BuildPart() as core:
        Cylinder(
            radius=r_core, height=length, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
    return core.part


def threaded_segment(
    major_d: float, pitch: float, length: float, lefthand: bool = False
) -> Part:
    r_helix = major_d / 2 - H(pitch)
    with BuildPart() as screw:
        add(core_segment(major_d, pitch, length))
        with BuildLine() as path:
            Helix(pitch=pitch, height=length, radius=r_helix, lefthand=lefthand)

        profile = trapezoidal_profile(major_d, pitch, length, lefthand)
        profile = profile.rotate(Axis.Z, 90)
        with BuildSketch(path.line ^ 0):
            add(profile)

        sweep(path=path.line, is_frenet=True, transition=Transition.ROUND)

        # trim the start and end of the thread to be flush with the core
        eps = 1e-3
        Cylinder(
            radius=major_d / 2 + eps,
            height=length,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
            mode=Mode.INTERSECT,
        )
    return screw.part


def threaded_insert(
    major_d: float,
    pitch: float,
    length: float,
    thickness: float,
    lefthand: bool = False,
    tolerance_scale: float = 1,
) -> Part:
    r_helix = major_d / 2 - H(pitch)

    with BuildPart() as nut:
        Cylinder(
            radius=(major_d + thickness) / 2,
            height=length,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
            mode=Mode.ADD,
        )

        with BuildLine() as path:
            Helix(pitch=pitch, height=length, radius=r_helix, lefthand=lefthand)

        profile = trapezoidal_profile(major_d, pitch, length, lefthand)
        profile = profile.rotate(Axis.Z, 90)
        with BuildSketch(path.line ^ 0):
            add(profile)

        sweep(
            path=path.line,
            is_frenet=True,
            transition=Transition.ROUND,
            mode=Mode.SUBTRACT,
        )

        Cylinder(
            radius=major_d / 2 - H(pitch),  # minor diameter
            height=length,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
            mode=Mode.SUBTRACT,
        )
    return nut.part.scale(tolerance_scale)


def hex_screw(thread: Part, hex_diameter, hex_thickness, hex_fillet) -> Part:
    with BuildPart() as hex_handle:
        with BuildSketch() as hex_sketch:
            RegularPolygon(radius=hex_diameter / 2, side_count=6)
        extrude(amount=-hex_thickness)

        if hex_fillet > 0:
            fillet(edges(), hex_fillet)

        add(thread)

    return hex_handle.part
