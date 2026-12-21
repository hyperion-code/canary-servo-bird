"""Build and render the provisional Canary direct-servo bird concept.

The archived bird body, hidden drive web, and short plain hollow drive peg are
one continuous printable driven solid.  The wing remains a separate free
shoulder part.  The enclosure top supplies the stationary radial support while
the integral body shaft fits directly over the SG90 output spline and is
retained by the included short servo screw.  The former long front stem, toe
arcs, decorative nub, and separate button cap are intentionally absent.  All
new fit, stop, fastener, and load dimensions remain provisional pending
hardware measurement and a physical print test.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from pathlib import Path

import cadquery as cq
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np
import trimesh as tm

from larger_wing_concept import make_larger_wing
from round_wing_pivot import (
    BODY_BORE_DIAMETER,
    H,
    WING_PILOT_BACK_Z,
    WING_PILOT_DIAMETER,
    WING_PILOT_FRONT_Z,
    WING_SHAFT_DIAMETER,
    make_round_bearing_body,
)


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs" / "concepts"
OUT.mkdir(parents=True, exist_ok=True)


@dataclass(frozen=True)
class Dims:
    # Archived / measured geometry.
    bird_foot_axis_local_x: float = -1.0
    previous_bird_foot_axis_local_y: float = -42.9
    # True perched-foot location: just below the archived body ymin≈-40.05,
    # rather than the earlier arbitrary -28.5 point inside the wing silhouette.
    # The active point moves another 0.30 mm toward the lower body from the
    # prior -42.9 checkpoint while preserving the >=0.50 mm free-wing clearance.
    bird_foot_axis_local_y: float = -42.6
    archived_wing_axis_local_x: float = -1.27411675
    archived_wing_axis_local_y: float = 4.68323994
    # The entire bird is translated so the foot axis lands exactly at the
    # geometric center of the circular base and SG90 output axis.
    foot_axis_x: float = 0.0
    foot_axis_y: float = 0.0
    shaft_diameter: float = 7.0
    bearing_bore_diameter: float = 7.6
    free_wing_axial_gap: float = 0.55
    free_wing_retainer_diameter: float = 14.0
    free_wing_retainer_thickness: float = 2.4
    free_wing_countersink_diameter: float = 6.4
    free_wing_countersink_depth: float = 1.5
    free_wing_screw_head_diameter: float = 6.2
    free_wing_screw_shank_diameter: float = 3.0

    # User-directed fastener convention for the unchanged free-wing retainer.
    screw_clearance_diameter: float = 3.4

    # Superseded toe/nub dimensions are retained below only for historical
    # render helpers that are no longer called by main().  The active geometry
    # is the short plain hollow peg defined by short_peg_*.
    foot_stick_axial_length: float = 1.0
    foot_stick_diameter: float = 5.0
    foot_stick_front_z: float = 18.15
    foot_stem_diameter: float = 5.0
    foot_stem_back_z: float = 0.6
    foot_stem_front_setback: float = 0.8
    minimum_free_wing_clearance: float = 0.5
    # Still axially short, but wide enough for the supplied screw head to enter
    # from the visible/front side with a printable annular wall.
    short_peg_diameter: float = 6.0
    short_peg_back_z: float = 0.6
    short_peg_front_z: float = 1.8
    foot_collar_outer_diameter: float = 7.6
    foot_collar_inner_diameter: float = 4.8
    foot_collar_axial_width: float = 1.0
    foot_toe_back_z: float = 17.15
    right_toe_start_degrees: float = 25.0
    right_toe_end_degrees: float = 80.0
    left_toe_start_degrees: float = 100.0
    left_toe_end_degrees: float = 155.0
    hidden_hub_diameter: float = 10.5
    # At the true foot axis the archived body's lowest point is offset from
    # center.  A thin hidden diagonal web creates a continuous material path
    # from the centered drive core into the lower body behind the free wing.
    integral_web_anchor_x: float = 5.5
    integral_web_anchor_y: float = 7.5
    integral_web_axis_width: float = 5.0
    integral_web_body_width: float = 6.4
    integral_web_edge_radius: float = 0.55
    integral_web_z: float = 0.0
    integral_web_thickness: float = 1.8
    root_flange_diameter: float = 10.5
    root_flange_thickness: float = 1.0
    root_flange_deck_gap: float = 0.20

    # Simplified direct SG90/body interface.  The top enclosure itself supplies
    # the Ø7.6 radial support bore; there is no cup, adapter, or horn stack.
    direct_shaft_back_z: float = -6.05
    direct_spline_base_z: float = -6.00
    direct_spline_tip_z: float = -3.50
    direct_spline_teeth: int = 20
    direct_spline_major_diameter: float = 4.80
    direct_spline_minor_diameter: float = 4.20
    direct_spline_socket_clearance: float = 0.12
    # The socket has 0.10 mm provisional axial relief beyond the spline tip.
    # A finite 0.80 mm printed land then separates that socket from the local
    # screw-head bearing plane.  The head is front-loaded and extends toward
    # +z; only its shank continues rearward into the servo.
    direct_spline_socket_front_z: float = -3.40
    direct_screw_seat_z: float = -2.60
    direct_servo_screw_head_diameter: float = 4.00
    direct_servo_screw_head_thickness: float = 1.05
    direct_servo_screw_shank_diameter: float = 2.00
    direct_servo_screw_pass_diameter: float = 2.20
    # Straight head-clearance / driver tunnel from the visible face to the
    # deep local bearing seat.  It must pass the head; the seat, not the front
    # peg face, carries axial clamp load.
    direct_screw_access_diameter: float = 4.30
    direct_servo_screw_back_z: float = -7.15
    direct_servo_pilot_back_z: float = -7.45
    direct_support_bore_length: float = 4.00

    # Superseded button dimensions are retained only for historical render
    # helpers; the active short peg is intentionally open at the front.
    button_cap_face_diameter: float = 3.35
    button_cap_face_thickness: float = 0.25
    button_cap_face_recess: float = 1.00
    button_cap_counterbore_diameter: float = 3.50
    button_cap_plug_diameter: float = 3.30
    button_cap_plug_length: float = 0.75
    button_cap_edge_fillet: float = 0.12

    # Motion visualization only.
    render_motion_degrees: float = 12.0
    internal_stop_degrees: float = 15.0

    # Existing enclosure envelope used only for context.
    enclosure_diameter: float = 105.0
    enclosure_deck_thickness: float = 3.0


D = Dims()
AXIS = np.asarray((D.foot_axis_x, D.foot_axis_y, 0.0), dtype=float)
BIRD_SHIFT = np.asarray(
    (-D.bird_foot_axis_local_x, -D.bird_foot_axis_local_y, 0.0),
    dtype=float,
)
SHOULDER_NEUTRAL = np.asarray(
    (
        D.archived_wing_axis_local_x + BIRD_SHIFT[0],
        D.archived_wing_axis_local_y + BIRD_SHIFT[1],
        0.0,
    ),
    dtype=float,
)


COLORS = {
    "body": "#FFD21F",
    "wing": "#EFB41A",
    "foot_highlight": "#E69325",
    "deck": "#D7D8D1",
    "servo": "#267EA5",
    "metal": "#AEB4BC",
    "cap": "#FAFAF7",
    "spline": "#174F78",
    "axis": "#B82457",
}


def at_axis(z: float) -> cq.Workplane:
    return cq.Workplane("XY", origin=(D.foot_axis_x, D.foot_axis_y, z))


def at_point(x: float, y: float, z: float) -> cq.Workplane:
    return cq.Workplane("XY", origin=(x, y, z))


def rounded_box_xy(
    sx: float,
    sy: float,
    sz: float,
    *,
    center: tuple[float, float],
    z: float,
    radius: float,
) -> cq.Workplane:
    part = cq.Workplane("XY", origin=(0, 0, z)).center(*center).rect(sx, sy).extrude(sz)
    if radius > 0:
        part = part.edges("|Z").fillet(radius)
    return part


def spline_points(
    major_diameter: float,
    minor_diameter: float,
    teeth: int,
) -> list[tuple[float, float]]:
    """Return a provisional alternating-radius micro-servo spline profile."""

    if not 0 < minor_diameter < major_diameter or teeth < 3:
        raise ValueError((major_diameter, minor_diameter, teeth))
    points: list[tuple[float, float]] = []
    for index in range(teeth * 2):
        angle = 2 * math.pi * index / (teeth * 2)
        radius = (major_diameter if index % 2 == 0 else minor_diameter) / 2
        points.append((radius * math.cos(angle), radius * math.sin(angle)))
    return points


def spline_prism(
    major_diameter: float,
    minor_diameter: float,
    teeth: int,
    z: float,
    height: float,
) -> cq.Workplane:
    return (
        at_axis(z)
        .polyline(spline_points(major_diameter, minor_diameter, teeth))
        .close()
        .extrude(height)
    )


def annular_sector(
    outer_diameter: float,
    inner_diameter: float,
    start_degrees: float,
    end_degrees: float,
    z: float,
    height: float,
) -> cq.Workplane:
    """Create a printable annular-sector toe in the bird-facing XY plane."""

    if not 0 < inner_diameter < outer_diameter:
        raise ValueError((inner_diameter, outer_diameter))
    if end_degrees <= start_degrees:
        raise ValueError((start_degrees, end_degrees))
    outer_radius = outer_diameter / 2
    inner_radius = inner_diameter / 2
    sample_count = max(12, int(math.ceil(end_degrees - start_degrees)) + 1)
    outer_angles = np.linspace(start_degrees, end_degrees, sample_count)
    inner_angles = np.linspace(end_degrees, start_degrees, sample_count)
    points = [
        (
            outer_radius * math.cos(math.radians(float(angle))),
            outer_radius * math.sin(math.radians(float(angle))),
        )
        for angle in outer_angles
    ]
    points.extend(
        (
            inner_radius * math.cos(math.radians(float(angle))),
            inner_radius * math.sin(math.radians(float(angle))),
        )
        for angle in inner_angles
    )
    sector = at_axis(z).polyline(points).close().extrude(height)
    # Round each claw tip with a true circular cap instead of leaving a square
    # radial cut at the sampled sector ends.
    mid_radius = (outer_radius + inner_radius) / 2
    cap_radius = (outer_radius - inner_radius) / 2
    for angle in (start_degrees, end_degrees):
        radians = math.radians(angle)
        cap = (
            at_point(
                D.foot_axis_x + mid_radius * math.cos(radians),
                D.foot_axis_y + mid_radius * math.sin(radians),
                z,
            )
            .circle(cap_radius)
            .extrude(height)
        )
        sector = sector.union(cap)
    return sector


def make_direct_drive_cuts() -> cq.Workplane:
    """Spline socket, shank pass-through, and front head-insertion tunnel."""

    socket = spline_prism(
        D.direct_spline_major_diameter + 2 * D.direct_spline_socket_clearance,
        D.direct_spline_minor_diameter + 2 * D.direct_spline_socket_clearance,
        D.direct_spline_teeth,
        D.direct_spline_base_z - 0.10,
        D.direct_spline_socket_front_z - (D.direct_spline_base_z - 0.10),
    )
    screw_pass = (
        at_axis(D.direct_servo_screw_back_z - 0.10)
        .circle(D.direct_servo_screw_pass_diameter / 2)
        .extrude(D.direct_screw_seat_z - D.direct_servo_screw_back_z + 0.20)
    )
    access = (
        at_axis(D.direct_screw_seat_z)
        .circle(D.direct_screw_access_diameter / 2)
        .extrude(D.short_peg_front_z - D.direct_screw_seat_z + 0.20)
    )
    return socket.union(screw_pass).union(access)


def make_integral_drive_core(deck_face=-1.20) -> cq.Workplane:
    """Construction core fused into the bird body; never a separate print."""

    # The shaft runs directly in the enclosure's Ø7.6 support bore.  Its rear
    # socket engages the actual SG90 spline; the included servo screw only
    # retains it axially.  No horn, adapter, or drive cup is interposed.
    shaft_back = D.direct_shaft_back_z
    shaft_front = -0.75
    shaft = at_axis(shaft_back).circle(D.shaft_diameter / 2).extrude(shaft_front - shaft_back)

    # The context deck runs from z=-4.2 to -1.2.  Put the flange rear face at
    # z=-1.0 for the authored 0.20 mm running gap, and overlap it with both the
    # shaft and hub so the complete body drive remains one solid.
    flange_back = deck_face + D.root_flange_deck_gap
    flange_front = flange_back + D.root_flange_thickness
    flange = at_axis(flange_back).circle(D.root_flange_diameter / 2).extrude(D.root_flange_thickness)
    hub = (
        at_axis(-0.75)
        .circle(D.hidden_hub_diameter / 2)
        .extrude(1.8)
        .edges("%CIRCLE")
        .chamfer(0.22)
    )
    bridge_length = math.hypot(D.integral_web_anchor_x, D.integral_web_anchor_y)
    if bridge_length <= 0:
        raise AssertionError("integral web anchor must be away from the axis")
    ux = D.integral_web_anchor_x / bridge_length
    uy = D.integral_web_anchor_y / bridge_length
    nx, ny = -uy, ux
    axis_half_width = D.integral_web_axis_width / 2
    body_half_width = D.integral_web_body_width / 2
    web_points = [
        (-nx * axis_half_width, -ny * axis_half_width),
        (
            D.integral_web_anchor_x - nx * body_half_width,
            D.integral_web_anchor_y - ny * body_half_width,
        ),
        (
            D.integral_web_anchor_x + nx * body_half_width,
            D.integral_web_anchor_y + ny * body_half_width,
        ),
        (nx * axis_half_width, ny * axis_half_width),
    ]
    bridge_bar = (
        cq.Workplane("XY", origin=(0, 0, D.integral_web_z))
        .polyline(web_points)
        .close()
        .extrude(D.integral_web_thickness)
        .edges("|Z")
        .fillet(D.integral_web_edge_radius)
    )
    axis_end = (
        at_axis(D.integral_web_z)
        .circle(D.integral_web_axis_width / 2)
        .extrude(D.integral_web_thickness)
    )
    body_end = (
        at_point(
            D.integral_web_anchor_x,
            D.integral_web_anchor_y,
            D.integral_web_z,
        )
        .circle(D.integral_web_body_width / 2)
        .extrude(D.integral_web_thickness)
    )
    integral_web = bridge_bar.union(axis_end).union(body_end)

    # A short, plain hollow peg replaces the former 16.75 mm stem, toe arcs,
    # decorative front nub, and button seat.  Its straight tunnel admits the
    # supplied screw head from the front; the head bears on the deep seat just
    # above the spline, never on this visible peg face.
    short_peg = (
        at_axis(D.short_peg_back_z)
        .circle(D.short_peg_diameter / 2)
        .extrude(D.short_peg_front_z - D.short_peg_back_z)
    )

    drive_core = (
        shaft
        .union(flange)
        .union(hub)
        .union(integral_web)
        .union(short_peg)
    )
    return drive_core.cut(make_direct_drive_cuts())


def make_visible_foot_feature_components() -> dict[str, cq.Workplane]:
    """Return the active short plain peg used for inspection and clearance."""

    peg = (
        at_axis(D.short_peg_back_z)
        .circle(D.short_peg_diameter / 2)
        .extrude(D.short_peg_front_z - D.short_peg_back_z)
        .cut(
            at_axis(D.short_peg_back_z - 0.1)
            .circle(D.direct_screw_access_diameter / 2)
            .extrude(D.short_peg_front_z - D.short_peg_back_z + 0.2)
        )
    )
    return {"fused": peg, "short-peg": peg}


def make_servo_proxy() -> cq.Workplane:
    """Sourced SG90 envelope with a provisional direct spline representation."""

    body_front = D.direct_spline_base_z - 0.20
    body_back = body_front - 27.0
    cx = D.foot_axis_x + 5.5
    body = rounded_box_xy(22.7, 12.2, 27.0, center=(cx, D.foot_axis_y), z=body_back, radius=1.2)
    ears = rounded_box_xy(32.3, 12.8, 2.2, center=(cx, D.foot_axis_y), z=body_front - 5.2, radius=1.0)
    output = spline_prism(
        D.direct_spline_major_diameter,
        D.direct_spline_minor_diameter,
        D.direct_spline_teeth,
        D.direct_spline_base_z,
        D.direct_spline_tip_z - D.direct_spline_base_z,
    )
    screw_pilot = (
        at_axis(D.direct_servo_pilot_back_z)
        .circle(1.70 / 2)
        .extrude(D.direct_spline_tip_z - D.direct_servo_pilot_back_z + 0.20)
    )
    return body.union(ears).union(output).cut(screw_pilot)


def make_deck_proxy() -> cq.Workplane:
    # Render/STEP context only.  The Ø7.6 opening in the reinforced enclosure
    # top is now the stationary radial support; no separate bearing block exists.
    return (
        at_axis(-4.2)
        .center(-D.foot_axis_x, -D.foot_axis_y)
        .circle(D.enclosure_diameter / 2)
        .center(D.foot_axis_x, D.foot_axis_y)
        .circle(D.bearing_bore_diameter / 2)
        .extrude(D.enclosure_deck_thickness)
    )


def make_included_servo_screw_head() -> cq.Workplane:
    """Front-oriented head with its underside on the local bearing plane."""

    return (
        at_axis(D.direct_screw_seat_z)
        .circle(D.direct_servo_screw_head_diameter / 2)
        .extrude(D.direct_servo_screw_head_thickness)
        .edges("%CIRCLE")
        .chamfer(0.10)
    )


def make_included_servo_screw_shank() -> cq.Workplane:
    """Rear-pointing shank envelope; only this portion enters the servo."""

    return (
        at_axis(D.direct_servo_screw_back_z)
        .circle(D.direct_servo_screw_shank_diameter / 2)
        .extrude(D.direct_screw_seat_z - D.direct_servo_screw_back_z + 0.05)
    )


def make_included_servo_screw() -> cq.Workplane:
    """Provisional front-loaded short screw supplied with the SG90."""

    return make_included_servo_screw_head().union(make_included_servo_screw_shank())


def make_button_cap() -> cq.Workplane:
    """Separate white button recessed inside the front access bore."""

    face_front = D.foot_stick_front_z - D.button_cap_face_recess
    face_back = face_front - D.button_cap_face_thickness
    face = (
        at_axis(face_back)
        .circle(D.button_cap_face_diameter / 2)
        .extrude(D.button_cap_face_thickness)
        .edges("%CIRCLE")
        .fillet(D.button_cap_edge_fillet)
    )
    plug = (
        at_axis(face_back - D.button_cap_plug_length)
        .circle(D.button_cap_plug_diameter / 2)
        .extrude(D.button_cap_plug_length + 0.10)
        .faces("<Z")
        .edges()
        .chamfer(0.12)
    )
    # A tiny edge notch gives a fine pick a removal point despite the recess.
    pry_notch = (
        at_point(D.button_cap_face_diameter / 2 - 0.12, 0.0, face_front - 0.18)
        .rect(0.46, 0.80)
        .extrude(0.30)
    )
    return face.union(plug).cut(pry_notch)


def make_free_wing_retainer() -> cq.Workplane:
    """Enlarged round retainer with a flush countersink; never a torque key."""

    x, y = SHOULDER_NEUTRAL[:2]
    front = -D.free_wing_axial_gap
    back = front - D.free_wing_retainer_thickness
    retainer = (
        at_point(x, y, back)
        .circle(D.free_wing_retainer_diameter / 2)
        .extrude(D.free_wing_retainer_thickness)
        .edges("%CIRCLE")
        .chamfer(0.18)
    )
    pass_through = (
        at_point(x, y, back - 0.1)
        .circle(D.screw_clearance_diameter / 2)
        .extrude(D.free_wing_retainer_thickness + 0.2)
    )
    countersink = (
        at_point(x, y, back - 0.05)
        .circle(D.free_wing_countersink_diameter / 2)
        .workplane(offset=D.free_wing_countersink_depth + 0.05)
        .circle(D.screw_clearance_diameter / 2)
        .loft(combine=True)
    )
    return retainer.cut(pass_through.union(countersink))


def make_free_wing_screw() -> cq.Workplane:
    """Provisional flat-head screw, flush in the round retainer countersink."""

    x, y = SHOULDER_NEUTRAL[:2]
    retainer_back = -D.free_wing_axial_gap - D.free_wing_retainer_thickness
    head = (
        at_point(x, y, retainer_back)
        .circle(D.free_wing_screw_head_diameter / 2)
        .workplane(offset=D.free_wing_countersink_depth)
        .circle(D.free_wing_screw_shank_diameter / 2)
        .loft(combine=True)
    )
    shaft_back = retainer_back + D.free_wing_countersink_depth - 0.05
    shaft_front = WING_PILOT_FRONT_Z - 0.5
    shaft = (
        at_point(x, y, shaft_back)
        .circle(D.free_wing_screw_shank_diameter / 2)
        .extrude(shaft_front - shaft_back)
    )
    return head.union(shaft)


def solid(part: cq.Workplane | cq.Shape) -> cq.Shape:
    if isinstance(part, cq.Shape):
        return part
    value = part.val()
    if not isinstance(value, cq.Shape):
        raise TypeError(type(value))
    return value


def cq_mesh(part: cq.Workplane | cq.Shape, tolerance: float = 0.18) -> tm.Trimesh:
    shape = solid(part)
    vertices, triangles = shape.tessellate(tolerance)
    points = np.asarray([(value.x, value.y, value.z) for value in vertices], dtype=float)
    faces = np.asarray(triangles, dtype=np.int64)
    return tm.Trimesh(vertices=points, faces=faces, process=False)


def load_mesh(path: Path) -> tm.Trimesh:
    loaded = tm.load_mesh(path, process=True)
    if isinstance(loaded, tm.Scene):
        loaded = tm.util.concatenate(tuple(loaded.geometry.values()))
    if not isinstance(loaded, tm.Trimesh):
        raise TypeError(path)
    return loaded


def load_archived_components() -> dict[str, object]:
    """Load the archived reference wing and the active circular-bore body."""

    from pivot import model as archived_model

    archived_body_shape_local, wing_shape_local = archived_model()
    body_shape_local = make_round_bearing_body(archived_body_shape_local)
    body_mesh = cq_mesh(body_shape_local, tolerance=0.04)
    body_mesh.process(validate=True)
    if not body_mesh.is_watertight or not body_mesh.is_volume or body_mesh.body_count != 1:
        raise AssertionError(
            ("active round-bore body mesh", body_mesh.is_watertight, body_mesh.is_volume, body_mesh.body_count)
        )
    wing_mesh = load_mesh(ROOT / "work" / "wing.stl")

    body_box = body_shape_local.BoundingBox()
    body_layout_translation = np.asarray(
        (
            -17.7 - (body_box.xmin + body_box.xmax) / 2,
            -(body_box.ymin + body_box.ymax) / 2,
            -body_box.zmin,
        ),
        dtype=float,
    )
    wing_rotated_shape = wing_shape_local.rotate((0, 0, 0), (0, 1, 0), 180)
    wing_rotated_box = wing_rotated_shape.BoundingBox()
    wing_layout_translation = np.asarray(
        (
            30.6 - (wing_rotated_box.xmin + wing_rotated_box.xmax) / 2,
            -(wing_rotated_box.ymin + wing_rotated_box.ymax) / 2,
            -wing_rotated_box.zmin,
        ),
        dtype=float,
    )
    wing_mesh.apply_translation(-wing_layout_translation)
    wing_mesh.apply_transform(tm.transformations.rotation_matrix(math.pi, (0.0, 1.0, 0.0)))

    body_mesh.apply_translation(BIRD_SHIFT)
    wing_mesh.apply_translation(BIRD_SHIFT)
    body_shape = body_shape_local.translate(tuple(BIRD_SHIFT))
    wing_shape = wing_shape_local.translate(tuple(BIRD_SHIFT))
    historical_body_shape = archived_body_shape_local.translate(tuple(BIRD_SHIFT))
    historical_wing_shape = wing_shape_local.translate(tuple(BIRD_SHIFT))

    # Confirm that inverse-layout meshes match the aligned source envelopes.
    for name, mesh, shape in (
        ("body", body_mesh, body_shape),
        ("wing", wing_mesh, wing_shape),
    ):
        box = shape.BoundingBox()
        expected = np.asarray(
            ((box.xmin, box.ymin, box.zmin), (box.xmax, box.ymax, box.zmax)),
            dtype=float,
        )
        if not np.allclose(mesh.bounds, expected, atol=0.02):
            raise AssertionError((name, mesh.bounds, expected))

    return {
        "body_mesh": body_mesh,
        "wing_mesh": wing_mesh,
        "body_shape": body_shape,
        "wing_shape": wing_shape,
        # These untouched BReps are retained only for the explicit
        # superseded-versus-active shoulder comparison render.
        "historical_body_shape": historical_body_shape,
        "historical_wing_shape": historical_wing_shape,
        "wing_source_label": "archived free wing",
        "body_layout_translation": body_layout_translation,
        "wing_layout_translation": wing_layout_translation,
    }


def with_active_free_wing(
    archived: dict[str, object],
    active_wing_local: cq.Shape,
    *,
    source_label: str,
) -> dict[str, object]:
    """Replace the archived reference wing with an approved aligned concept wing."""

    active_wing = active_wing_local.translate(tuple(BIRD_SHIFT))
    if not active_wing.isValid() or len(active_wing.Solids()) != 1:
        raise AssertionError(("active free wing", active_wing.isValid(), len(active_wing.Solids())))
    active_mesh = cq_mesh(active_wing, tolerance=0.04)
    # CadQuery tessellation duplicates seam vertices.  Trimesh's validated
    # processing merges those coincident vertices before mesh integrity is
    # assessed; the authoritative interference sweep still uses the BRep.
    active_mesh.process(validate=True)
    if (
        not active_mesh.is_watertight
        or not active_mesh.is_volume
        or active_mesh.body_count != 1
    ):
        raise AssertionError(
            (
                "active free-wing mesh",
                active_mesh.is_watertight,
                active_mesh.is_volume,
                active_mesh.body_count,
            )
        )
    result = dict(archived)
    result["wing_shape"] = active_wing
    result["wing_mesh"] = active_mesh
    result["wing_source_label"] = source_label
    return result


def with_integral_body_drive(
    archived: dict[str, object],
    drive_core: cq.Workplane | cq.Shape,
) -> dict[str, object]:
    """Fuse the archived body and foot-pivot core into one printable solid."""

    body_shape = archived.get("body_shape")
    if not isinstance(body_shape, cq.Shape):
        raise TypeError("archived body shape")
    drive_core_shape = solid(drive_core)
    joining_overlap = float(body_shape.intersect(drive_core_shape).Volume())
    if joining_overlap <= 1.0:
        raise AssertionError(("integral body/web overlap", joining_overlap))
    raw_union = body_shape.fuse(drive_core_shape).clean()
    direct_cuts = solid(make_direct_drive_cuts())
    cut_refill_volume = float(raw_union.intersect(direct_cuts).Volume())
    integral_body = raw_union.cut(direct_cuts).clean()
    if not integral_body.isValid() or len(integral_body.Solids()) != 1:
        raise AssertionError(
            ("integral body drive", integral_body.isValid(), len(integral_body.Solids()))
        )
    expected_volume = raw_union.Volume() - cut_refill_volume
    if abs(integral_body.Volume() - expected_volume) > 0.001:
        raise AssertionError(
            ("integral body union volume", integral_body.Volume(), expected_volume)
        )
    integral_mesh = cq_mesh(integral_body, tolerance=0.04)
    integral_mesh.process(validate=True)
    if (
        not integral_mesh.is_watertight
        or not integral_mesh.is_volume
        or integral_mesh.body_count != 1
    ):
        raise AssertionError(
            (
                "integral body mesh",
                integral_mesh.is_watertight,
                integral_mesh.is_volume,
                integral_mesh.body_count,
            )
        )
    result = dict(archived)
    result["integral_body_shape"] = integral_body
    result["integral_body_mesh"] = integral_mesh
    result["integral_joining_overlap"] = joining_overlap
    return result


def rotate_about_foot(mesh: tm.Trimesh, degrees: float) -> tm.Trimesh:
    result = mesh.copy()
    matrix = tm.transformations.rotation_matrix(
        math.radians(degrees),
        (0.0, 0.0, 1.0),
        point=(D.foot_axis_x, D.foot_axis_y, 0.0),
    )
    result.apply_transform(matrix)
    return result


def shoulder_position(degrees: float) -> np.ndarray:
    angle = math.radians(degrees)
    rotation = np.asarray(
        ((math.cos(angle), -math.sin(angle)), (math.sin(angle), math.cos(angle))),
        dtype=float,
    )
    xy = rotation @ SHOULDER_NEUTRAL[:2]
    return np.asarray((xy[0], xy[1], 0.0), dtype=float)


def translated(mesh: tm.Trimesh, offset: np.ndarray | tuple[float, float, float]) -> tm.Trimesh:
    result = mesh.copy()
    result.apply_translation(np.asarray(offset, dtype=float))
    return result


def free_wing_pose(mesh: tm.Trimesh, body_degrees: float) -> tm.Trimesh:
    # Gravity-referenced wing: the shoulder center follows the body, but wing
    # absolute angle remains constant.  No body rotation is applied here.
    return translated(mesh, shoulder_position(body_degrees) - SHOULDER_NEUTRAL)


def sample_drive_core_to_wing_clearance(
    parts: dict[str, cq.Workplane | cq.Shape],
    wing_shape: cq.Shape,
) -> dict[str, float | int]:
    """Dense fail-closed clearance sweep across the provisional ±15° stop range."""

    sample_count = 61
    angles = np.linspace(-D.internal_stop_degrees, D.internal_stop_degrees, sample_count)
    drive_core = solid(parts["drive_core"])
    integral_body = solid(parts["integral_body"])
    # Check the complete drive core and the active short peg independently.
    visible_features = solid(parts["front_features"])
    drive_core_static_box = drive_core.BoundingBox()
    feature_static_box = visible_features.BoundingBox()
    wing_static_box = wing_shape.BoundingBox()
    drive_core_clearances: list[tuple[float, float]] = []
    feature_clearances: list[tuple[float, float]] = []
    feature_aabb_clearances: list[tuple[float, float]] = []
    feature_exact_clearances: list[tuple[float, float]] = []
    drive_core_overlaps: list[tuple[float, float]] = []
    integral_body_overlaps: list[tuple[float, float]] = []
    feature_overlaps: list[tuple[float, float]] = []

    for sample_index, raw_angle in enumerate(angles, start=1):
        angle = float(raw_angle)
        shoulder = shoulder_position(angle)
        delta = shoulder - SHOULDER_NEUTRAL
        wing_pose = wing_shape.translate(tuple(delta))
        drive_core_pose = drive_core.rotate((0, 0, 0), (0, 0, 1), angle)
        integral_body_pose = integral_body.rotate((0, 0, 0), (0, 0, 1), angle)
        feature_pose = visible_features.rotate((0, 0, 0), (0, 0, 1), angle)
        drive_core_box = drive_core_pose.BoundingBox()
        feature_box = feature_pose.BoundingBox()
        wing_box = wing_pose.BoundingBox()

        def box_separation(first: cq.BoundBox, second: cq.BoundBox) -> float:
            dx = max(first.xmin - second.xmax, second.xmin - first.xmax, 0.0)
            dy = max(first.ymin - second.ymax, second.ymin - first.ymax, 0.0)
            dz = max(first.zmin - second.zmax, second.zmin - first.zmax, 0.0)
            return float(math.sqrt(dx * dx + dy * dy + dz * dz))

        drive_core_lower_bound = box_separation(drive_core_box, wing_box)
        feature_lower_bound = box_separation(feature_box, wing_box)
        if drive_core_lower_bound > 0:
            drive_core_distance = drive_core_lower_bound
            drive_core_overlap = 0.0
        else:
            drive_core_distance = float(drive_core_pose.distance(wing_pose))
            drive_core_overlap = (
                0.0
                if drive_core_distance > 1e-6
                else float(drive_core_pose.intersect(wing_pose).Volume())
            )
        # AABB separation is only a screening bound: zero means the boxes
        # overlap, not that the solids touch.  Use exact BRep distance for the
        # actual pass/fail and retain the AABB result as an audit diagnostic.
        feature_exact_distance = float(feature_pose.distance(wing_pose))
        feature_distance = feature_exact_distance
        feature_overlap = (
            0.0
            if feature_exact_distance > 1e-6
            else float(feature_pose.intersect(wing_pose).Volume())
        )
        drive_core_clearances.append((drive_core_distance, angle))
        feature_clearances.append((feature_distance, angle))
        feature_aabb_clearances.append((feature_lower_bound, angle))
        feature_exact_clearances.append((feature_exact_distance, angle))
        drive_core_overlaps.append((drive_core_overlap, angle))
        integral_body_overlaps.append(
            (float(integral_body_pose.intersect(wing_pose).Volume()), angle)
        )
        feature_overlaps.append((feature_overlap, angle))
        if sample_index == 1 or sample_index % 10 == 0 or sample_index == sample_count:
            print(
                f"clearance sweep {sample_index:02d}/{sample_count}: body={angle:+.1f}° "
                f"integral-core={drive_core_distance:.3f} mm "
                f"short-peg-aabb/exact={feature_lower_bound:.3f}/{feature_exact_distance:.3f} mm",
                flush=True,
            )

    drive_core_minimum, drive_core_minimum_angle = min(drive_core_clearances)
    feature_minimum, feature_minimum_angle = min(feature_clearances)
    feature_aabb_minimum, feature_aabb_minimum_angle = min(feature_aabb_clearances)
    feature_exact_minimum, feature_exact_minimum_angle = min(feature_exact_clearances)
    drive_core_maximum_overlap, drive_core_overlap_angle = max(drive_core_overlaps)
    integral_body_maximum_overlap, integral_body_overlap_angle = max(
        integral_body_overlaps
    )
    feature_maximum_overlap, feature_overlap_angle = max(feature_overlaps)
    tolerance = 1e-6
    if (
        drive_core_maximum_overlap > tolerance
        or integral_body_maximum_overlap > tolerance
        or feature_maximum_overlap > tolerance
    ):
        raise AssertionError(
            (
                "free-wing interference",
                drive_core_maximum_overlap,
                drive_core_overlap_angle,
                integral_body_maximum_overlap,
                integral_body_overlap_angle,
                feature_maximum_overlap,
                feature_overlap_angle,
            )
        )
    if drive_core_minimum <= tolerance or feature_minimum <= tolerance:
        raise AssertionError(
            (
                "non-positive free-wing clearance",
                drive_core_minimum,
                drive_core_minimum_angle,
                feature_minimum,
                feature_minimum_angle,
            )
        )
    return {
        "samples": sample_count,
        "start-angle": float(angles[0]),
        "end-angle": float(angles[-1]),
        "step": float(angles[1] - angles[0]),
        "drive-core-minimum": drive_core_minimum,
        "drive-core-minimum-angle": drive_core_minimum_angle,
        "features-minimum": feature_minimum,
        "features-minimum-angle": feature_minimum_angle,
        "features-aabb-minimum": feature_aabb_minimum,
        "features-aabb-minimum-angle": feature_aabb_minimum_angle,
        "features-exact-minimum": feature_exact_minimum,
        "features-exact-minimum-angle": feature_exact_minimum_angle,
        "drive-core-maximum-overlap": drive_core_maximum_overlap,
        "integral-body-maximum-overlap": integral_body_maximum_overlap,
        "integral-body-overlap-angle": integral_body_overlap_angle,
        "features-maximum-overlap": feature_maximum_overlap,
        "drive-core-zmin": float(drive_core_static_box.zmin),
        "drive-core-zmax": float(drive_core_static_box.zmax),
        "features-zmin": float(feature_static_box.zmin),
        "features-zmax": float(feature_static_box.zmax),
        "wing-zmin": float(wing_static_box.zmin),
        "wing-zmax": float(wing_static_box.zmax),
    }


def moved_z(mesh: tm.Trimesh, offset: float) -> tm.Trimesh:
    result = mesh.copy()
    result.apply_translation((0.0, 0.0, offset))
    return result


def face_colors(triangles: np.ndarray, color: str, opacity: float) -> np.ndarray:
    a = triangles[:, 1] - triangles[:, 0]
    b = triangles[:, 2] - triangles[:, 0]
    normals = np.cross(a, b)
    lengths = np.linalg.norm(normals, axis=1)
    lengths[lengths == 0] = 1
    normals /= lengths[:, None]
    key = np.asarray((-0.42, -0.58, 1.0), dtype=float)
    key /= np.linalg.norm(key)
    fill = np.asarray((0.72, 0.24, 0.30), dtype=float)
    fill /= np.linalg.norm(fill)
    light = 0.48 + 0.40 * np.abs(normals @ key) + 0.12 * np.abs(normals @ fill)
    rgb = np.clip(np.asarray(to_rgb(color))[None, :] * light[:, None], 0, 1)
    return np.column_stack((rgb, np.full(len(rgb), opacity)))


def add_mesh(
    ax,
    mesh: tm.Trimesh,
    color: str,
    opacity: float = 1.0,
    *,
    centroid_filter=None,
) -> None:
    triangles = np.asarray(mesh.triangles, dtype=float)
    if centroid_filter is not None:
        triangles = triangles[centroid_filter(triangles.mean(axis=1))]
    collection = Poly3DCollection(
        triangles,
        facecolors=face_colors(triangles, color, opacity),
        edgecolors="none",
        linewidths=0,
        zsort="average",
    )
    ax.add_collection3d(collection)


def half_section(shape: cq.Shape, axis_y: float = 0.0) -> cq.Shape:
    # Keep the +Y half, creating a true axial section through the chosen axis.
    cutter = cq.Workplane("XY").box(180, 90, 100, centered=(True, False, True)).translate(
        (0, axis_y, -14)
    )
    return shape.intersect(solid(cutter))


def common_axes(ax, *, front: bool = False) -> None:
    ax.set_proj_type("ortho")
    ax.set_axis_off()
    if front:
        ax.set_xlim(-68, 68)
        ax.set_ylim(-65, 96)
        ax.set_zlim(-9, 22)
        ax.set_box_aspect((136, 161, 31))
        ax.view_init(elev=90, azim=-90)
    else:
        ax.set_xlim(-68, 68)
        ax.set_ylim(-65, 96)
        ax.set_zlim(-50, 24)
        ax.set_box_aspect((136, 161, 74))
        ax.view_init(elev=68, azim=-90)


def render_assembled(
    parts: dict[str, cq.Workplane | cq.Shape],
    body: tm.Trimesh,
    wing: tm.Trimesh,
    path: Path,
) -> None:
    fig = plt.figure(figsize=(12, 8), dpi=150, facecolor="#F5F3EE")
    ax = fig.add_axes([0.30, 0.03, 0.68, 0.91], projection="3d", facecolor="#F5F3EE")
    common_axes(ax)
    add_mesh(ax, cq_mesh(parts["deck"]), COLORS["deck"], 0.16)
    add_mesh(ax, cq_mesh(parts["servo"]), COLORS["servo"], 0.74)
    add_mesh(ax, cq_mesh(parts["direct_servo_screw"]), COLORS["metal"])
    # The supplied body mesh already includes the foot pivot, hidden web, and
    # drive shaft as one fused CAD solid.
    add_mesh(ax, body, COLORS["body"], 0.95)
    add_mesh(ax, wing, COLORS["wing"], 0.98)
    add_mesh(ax, cq_mesh(parts["free_wing_retainer"]), COLORS["metal"])
    add_mesh(ax, cq_mesh(parts["free_wing_screw"]), COLORS["metal"])
    add_mesh(ax, cq_mesh(parts["button_cap"]), COLORS["cap"])
    ax.plot(
        [D.foot_axis_x, D.foot_axis_x],
        [D.foot_axis_y, D.foot_axis_y],
        [-48, 22],
        color=COLORS["axis"],
        linewidth=1.6,
        linestyle="--",
    )
    ax.scatter(
        [D.foot_axis_x],
        [D.foot_axis_y],
        [D.foot_stick_front_z + 0.05],
        s=72,
        c=COLORS["axis"],
        marker="+",
        linewidths=1.8,
        depthshade=False,
    )

    fig.text(0.026, 0.95, "BODY DRIVEN / WING FREE — FOOT-AXIS CONCEPT", fontsize=19, weight="bold", color="#17333B")
    fig.text(
        0.026,
        0.914,
        "Archived body scale retained; approved +8% free wing remains independent on its shoulder bearing.",
        fontsize=10.5,
        color="#52646A",
    )
    notes = [
        (
            f"1  true local foot ({D.bird_foot_axis_local_x:.1f}, {D.bird_foot_axis_local_y:.1f}) "
            "translated exactly to base center (0, 0)"
        ),
        (
            f"2  compact Ø{D.foot_stick_diameter:g} × {D.foot_stick_axial_length:g} mm circular nub "
            f"+ two Ø{D.foot_collar_outer_diameter:g} same-plane toe arcs are coaxial*"
        ),
        "3  BODY + pivot rod + feet are ONE continuous printed SG90-driven solid",
        "4  SG90 spline engages the body directly; included short screw retains it*",
        f"5  white button sits {D.button_cap_face_recess:.1f} mm below the yellow foot/body face*",
        "6  WING stays separate/free; enclosure top supplies the Ø7 / Ø7.6 radial support",
    ]
    for index, note in enumerate(notes):
        fig.text(
            0.026,
            0.82 - index * 0.066,
            note,
            fontsize=9.7,
            color="#243A42",
            bbox={"boxstyle": "round,pad=0.30", "facecolor": "white", "alpha": 0.90, "edgecolor": "#C9D0D0"},
        )
    fig.text(0.026, 0.10, "* PROVISIONAL — geometry-derived visualization, not print- or torque-validated", fontsize=10, color="#A13C32")
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def render_feet_closeup(
    parts: dict[str, cq.Workplane | cq.Shape],
    clearance: dict[str, float | int],
    path: Path,
) -> None:
    """Prove the corrected perch reads as a short circle with two tiny feet."""

    roles = make_visible_foot_feature_components()
    direct_cuts = make_direct_drive_cuts()
    cap_mesh = cq_mesh(parts["button_cap"])
    fig = plt.figure(figsize=(12, 7), dpi=150, facecolor="#F5F3EE")
    views = [
        ("BIRD-FACING VIEW\nBASICALLY A CIRCLE", 90, -90),
        ("OBLIQUE VIEW\nTWO LITTLE TOES HUG THE NUB", 24, -58),
    ]
    for index, (title, elev, azim) in enumerate(views, start=1):
        ax = fig.add_subplot(1, 2, index, projection="3d", facecolor="#F5F3EE")
        ax.set_proj_type("ortho")
        ax.set_xlim(-5.2, 5.2)
        ax.set_ylim(-5.2, 5.2)
        ax.set_zlim(14.4, 20.2)
        ax.set_box_aspect((10.4, 10.4, 5.8))
        ax.view_init(elev=elev, azim=azim)
        ax.set_axis_off()
        add_mesh(ax, cq_mesh(roles["stem"].cut(direct_cuts)), "#C97520", 0.72)
        add_mesh(ax, cq_mesh(roles["rod"].cut(direct_cuts)), "#82552D", 1.0)
        add_mesh(ax, cq_mesh(roles["right-foot"].cut(direct_cuts)), "#E69B22", 1.0)
        add_mesh(ax, cq_mesh(roles["left-foot"].cut(direct_cuts)), "#F4C43B", 1.0)
        add_mesh(ax, cap_mesh, COLORS["cap"], 0.97)
        ax.set_title(title, fontsize=10.5, weight="bold", color="#17333B", pad=3)

    wing_front_z = float(clearance["wing-zmax"])
    projection = D.foot_stick_front_z - wing_front_z
    axial_gap = D.foot_toe_back_z - wing_front_z
    toe_angle_gap = D.left_toe_start_degrees - D.right_toe_end_degrees
    fig.text(
        0.03,
        0.95,
        "COMPACT CIRCULAR FEET — COAXIAL FOOT/DRIVE DETAIL",
        fontsize=19,
        weight="bold",
        color="#17333B",
    )
    fig.text(
        0.03,
        0.905,
        "Colors identify roles only; these feet, the pivot rod, and the bird body are one continuous printed solid.",
        fontsize=10.2,
        color="#52646A",
    )
    notes = [
        f"circular nub: Ø{D.foot_stick_diameter:.1f} × {D.foot_stick_axial_length:.1f} mm",
        (
            f"two same-plane toe arcs: Ø{D.foot_collar_outer_diameter:.1f} / "
            f"Ø{D.foot_collar_inner_diameter:.1f} × {D.foot_collar_axial_width:.1f} mm"
        ),
        f"toe separation at top: {toe_angle_gap:.0f}°; each toe spans 55°",
        f"whole visible feature: z{D.foot_toe_back_z:.2f}–{D.foot_stick_front_z:.2f}; wing front z{wing_front_z:.2f}",
        f"axial wing gap: {axial_gap:.1f} mm; total projection beyond wing front: {projection:.1f} mm",
        (
            f"white access button face: Ø{D.button_cap_face_diameter:.1f} × "
            f"{D.button_cap_face_thickness:.2f} mm, recessed {D.button_cap_face_recess:.1f} mm*"
        ),
        (
            f"free-wing sweep: {int(clearance['samples'])} samples over ±{D.internal_stop_degrees:.0f}°; "
            f"minimum visible-feature clearance {float(clearance['features-minimum']):.2f} mm"
        ),
        f"recessed white button minimum sweep clearance: {float(clearance['cap-minimum']):.2f} mm",
        "front projection: one small concentric circle, not a bar or stalk",
    ]
    for index, note in enumerate(notes):
        fig.text(
            0.03,
            0.80 - index * 0.052,
            note,
            fontsize=9.5,
            color="#243A42",
            bbox={
                "boxstyle": "round,pad=0.28",
                "facecolor": "white",
                "alpha": 0.91,
                "edgecolor": "#C9D0D0",
            },
        )
    fig.text(
        0.03,
        0.07,
        "* PROVISIONAL — visual proportions require Ian review and a physical print-fit check",
        fontsize=10,
        color="#A13C32",
    )
    fig.subplots_adjust(left=0.34, right=0.99, top=0.86, bottom=0.08, wspace=0.02)
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def render_feet_on_bird(
    body: tm.Trimesh,
    wing: tm.Trimesh,
    clearance: dict[str, float | int],
    path: Path,
) -> None:
    """Show the fused circular nub/toe geometry against the actual lower body."""

    roles = make_visible_foot_feature_components()
    direct_cuts = make_direct_drive_cuts()
    role_meshes = {
        name: cq_mesh(shape.cut(direct_cuts))
        for name, shape in roles.items()
        if name != "fused"
    }
    cap_mesh = cq_mesh(make_button_cap())
    previous_shift_y = -D.previous_bird_foot_axis_local_y
    active_shift_y = float(BIRD_SHIFT[1])
    body_move = previous_shift_y - active_shift_y
    closer_move = D.bird_foot_axis_local_y - D.previous_bird_foot_axis_local_y
    before_body = translated(body, (0.0, body_move, 0.0))
    before_wing = translated(wing, (0.0, body_move, 0.0))
    nub_top = D.foot_stick_diameter / 2
    previous_body_low = float(before_body.bounds[0, 1])
    active_body_low = float(body.bounds[0, 1])
    previous_gap = previous_body_low - nub_top
    active_gap = active_body_low - nub_top

    def lower_body_crop(centers: np.ndarray) -> np.ndarray:
        return (
            (centers[:, 0] >= -12.0)
            & (centers[:, 0] <= 12.0)
            & (centers[:, 1] >= -6.0)
            & (centers[:, 1] <= 16.0)
        )

    fig = plt.figure(figsize=(15, 7), dpi=150, facecolor="#F5F3EE")
    panels = [
        (
            f"BEFORE\nlocal foot y={D.previous_bird_foot_axis_local_y:.1f} mm",
            before_body,
            before_wing,
            90,
            -90,
            previous_gap,
        ),
        (
            f"{closer_move:.2f} mm CLOSER\nlocal foot y={D.bird_foot_axis_local_y:.1f} mm",
            body,
            wing,
            90,
            -90,
            active_gap,
        ),
        (
            "REVISED FEET\nvisible-cap oblique",
            body,
            wing,
            45,
            -60,
            active_gap,
        ),
    ]
    for index, (title, panel_body, panel_wing, elev, azim, central_gap) in enumerate(
        panels,
        start=1,
    ):
        ax = fig.add_subplot(1, 3, index, projection="3d", facecolor="#F5F3EE")
        ax.set_proj_type("ortho")
        ax.set_xlim(-10.0, 10.0)
        ax.set_ylim(-6.0, 14.0)
        ax.set_zlim(-1.0, 19.0)
        ax.set_box_aspect((20.0, 20.0, 7.0 if elev == 90 else 20.0))
        ax.view_init(elev=elev, azim=azim)
        ax.set_axis_off()
        add_mesh(
            ax,
            panel_body,
            COLORS["body"],
            0.62,
            centroid_filter=lower_body_crop,
        )
        add_mesh(
            ax,
            panel_wing,
            COLORS["wing"],
            0.14,
            centroid_filter=lower_body_crop,
        )
        add_mesh(ax, role_meshes["stem"], "#C97520", 0.28)
        add_mesh(ax, role_meshes["rod"], "#82552D", 1.0)
        add_mesh(ax, role_meshes["right-foot"], "#E69B22", 1.0)
        add_mesh(ax, role_meshes["left-foot"], "#F4C43B", 1.0)
        if index > 1:
            add_mesh(ax, cap_mesh, COLORS["cap"], 0.97)
        ax.scatter(
            [D.foot_axis_x],
            [D.foot_axis_y],
            [D.foot_stick_front_z + 0.02],
            s=48,
            c=COLORS["axis"],
            marker="+",
            linewidths=1.5,
            depthshade=False,
        )
        ax.set_title(title, fontsize=11.5, weight="bold", color="#17333B", pad=2)
        if index < 3:
            ax.text2D(
                0.5,
                0.04,
                f"central nub-to-body projection gap {central_gap:.2f} mm",
                transform=ax.transAxes,
                ha="center",
                fontsize=8.5,
                color="#7A4031",
            )
        else:
            ax.text2D(
                0.5,
                0.04,
                f"white button = {D.button_cap_face_recess:.1f} mm recessed access cover · gold arcs = feet",
                transform=ax.transAxes,
                ha="center",
                fontsize=8.5,
                color="#7A4031",
            )

    fig.text(
        0.026,
        0.955,
        f"FEET IN BODY CONTEXT — PIVOT MOVED {closer_move:.2f} mm CLOSER",
        fontsize=20,
        weight="bold",
        color="#17333B",
    )
    fig.text(
        0.026,
        0.918,
        "True-scale comparison. Slimmer rounded toe arcs and a tapered hidden web keep the Ø5 nub concentric with the base/servo axis.",
        fontsize=10.5,
        color="#52646A",
    )
    fig.text(
        0.5,
        0.035,
        (
            f"Historical axis comparison uses a role overlay; the dedicated integral-body view renders the true union · 61-pose clearances: "
            f"integral drive core {float(clearance['drive-core-minimum']):.2f} mm, visible feet "
            f"{float(clearance['features-minimum']):.2f} mm"
        ),
        ha="center",
        fontsize=10,
        color="#A13C32",
    )
    fig.subplots_adjust(left=0.015, right=0.985, top=0.86, bottom=0.09, wspace=0.02)
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def render_motion(
    parts: dict[str, cq.Workplane | cq.Shape],
    body: tm.Trimesh,
    wing: tm.Trimesh,
    path: Path,
) -> None:
    deck = cq_mesh(parts["deck"])
    wing_retainer = cq_mesh(parts["free_wing_retainer"])
    wing_screw = cq_mesh(parts["free_wing_screw"])
    button_cap = cq_mesh(parts["button_cap"])
    angles = (-D.render_motion_degrees, 0.0, D.render_motion_degrees)
    fig = plt.figure(figsize=(15, 6.8), dpi=150, facecolor="#F5F3EE")
    for index, angle in enumerate(angles, start=1):
        ax = fig.add_subplot(1, 3, index, projection="3d", facecolor="#F5F3EE")
        common_axes(ax, front=True)
        add_mesh(ax, deck, COLORS["deck"], 0.10)
        add_mesh(ax, rotate_about_foot(body, angle), COLORS["body"], 0.95)
        add_mesh(ax, free_wing_pose(wing, angle), COLORS["wing"], 0.98)
        add_mesh(ax, free_wing_pose(wing_retainer, angle), COLORS["metal"])
        add_mesh(ax, free_wing_pose(wing_screw, angle), COLORS["metal"])
        add_mesh(ax, rotate_about_foot(button_cap, angle), COLORS["cap"])
        ax.scatter(
            [D.foot_axis_x],
            [D.foot_axis_y],
            [D.foot_stick_front_z + 0.05],
            s=86,
            c=COLORS["axis"],
            marker="+",
            linewidths=2.0,
            depthshade=False,
        )
        # The annotation arrow terminates on the exact base/servo/foot center.
        ax.annotate(
            "BASE / SERVO / FOOT AXIS\n(0.000, 0.000) mm",
            xy=(0.5, 65 / 161),
            xycoords=ax.transAxes,
            xytext=(0.5, 0.06),
            textcoords=ax.transAxes,
            ha="center",
            va="bottom",
            fontsize=7.8,
            weight="bold",
            color=COLORS["axis"],
            arrowprops={"arrowstyle": "-|>", "color": COLORS["axis"], "lw": 1.4},
        )
        ax.text2D(0.03, 0.91, "BODY DRIVEN", transform=ax.transAxes, fontsize=8.5, weight="bold", color="#9B6A00")
        ax.text2D(0.03, 0.86, "WING FREE", transform=ax.transAxes, fontsize=8.5, weight="bold", color="#A84B00")
        ax.set_title(f"{angle:+.0f}°" if angle else "0°", fontsize=17, weight="bold", color="#17333B", pad=1)
    fig.text(0.025, 0.955, "BODY ROTATES ABOUT BASE CENTER — WING REMAINS FREE", fontsize=20, weight="bold", color="#17333B")
    fig.text(
        0.025,
        0.918,
        "Body travel ±12°. Wing shoulder center follows the body, but wing absolute angle remains gravity-referenced at 0°.",
        fontsize=10.5,
        color="#52646A",
    )
    fig.text(
        0.5,
        0.035,
        "Relative wing angle is −body angle. Circular shoulder bearing and round retainer transmit no servo torque.",
        ha="center",
        fontsize=10,
        color="#A13C32",
    )
    fig.subplots_adjust(left=0.01, right=0.99, top=0.88, bottom=0.08, wspace=0.01)
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def render_short_drive_peg(
    parts: dict[str, cq.Workplane | cq.Shape],
    body: tm.Trimesh,
    wing: tm.Trimesh,
    path: Path,
) -> None:
    """Neutral geometry-derived inspection sheet for the short plain peg."""

    fig = plt.figure(figsize=(16, 7.8), dpi=150, facecolor="#F5F3EE")
    body_color = "#B8B8B3"
    wing_color = "#8E908F"
    peg_color = "#5F6365"
    hardware_color = "#777C80"
    deck_color = "#D8D8D3"
    servo_color = "#6E7477"

    section = fig.add_subplot(1, 3, 1, projection="3d", facecolor="#F5F3EE")
    section.set_proj_type("ortho")
    section.set_xlim(-12, 12)
    section.set_ylim(0, 15)
    section.set_zlim(-35, 13)
    section.set_box_aspect((24, 15, 48))
    section.view_init(elev=0, azim=-90)
    section.set_axis_off()
    for name, color, opacity in (
        ("deck", deck_color, 0.28),
        ("integral_body", body_color, 1.0),
        ("servo", servo_color, 0.82),
        ("direct_servo_screw", hardware_color, 1.0),
    ):
        clipped = half_section(solid(parts[name]))
        if clipped.Volume() > 1e-6:
            add_mesh(section, cq_mesh(clipped), color, opacity)
    section.plot([0, 0], [0, 0], [-34, 12], color="#55595C", linestyle="--", linewidth=1.2)
    section.set_title("TRUE AXIAL SECTION", fontsize=12, weight="bold", color="#17333B")
    section.text2D(
        0.5,
        0.02,
        (
            f"deep head seat {D.direct_screw_seat_z:.2f} mm · front-loaded short screw\n"
            f"open Ø{D.direct_screw_access_diameter:.1f} head tunnel flush with leg"
        ),
        transform=section.transAxes,
        ha="center",
        fontsize=8.8,
        color="#6A4037",
    )

    exploded = fig.add_subplot(1, 3, 2, projection="3d", facecolor="#F5F3EE")
    exploded.set_proj_type("ortho")
    exploded.set_xlim(-18, 20)
    exploded.set_ylim(-14, 22)
    exploded.set_zlim(-60, 38)
    exploded.set_box_aspect((38, 36, 98))
    exploded.view_init(elev=24, azim=-58)
    exploded.set_axis_off()
    add_mesh(exploded, moved_z(body, 15), body_color, 0.96)
    add_mesh(exploded, moved_z(cq_mesh(parts["short_peg"]), 15), peg_color, 1.0)
    add_mesh(exploded, cq_mesh(parts["deck"]), deck_color, 0.24)
    add_mesh(exploded, moved_z(cq_mesh(parts["direct_servo_screw"]), 22), hardware_color)
    add_mesh(exploded, moved_z(cq_mesh(parts["servo"]), -28), servo_color, 0.82)
    exploded.plot([0, 0], [0, 0], [-55, 35], color="#55595C", linestyle="--", linewidth=1.2)
    exploded.set_title("SIMPLIFIED EXPLODED PATH", fontsize=12, weight="bold", color="#17333B")
    exploded.text2D(
        0.5,
        0.02,
        "screw loads from the bird/front side\nhead bears locally above spline · SG90",
        transform=exploded.transAxes,
        ha="center",
        fontsize=8.8,
        color="#6A4037",
    )

    front = fig.add_subplot(1, 3, 3, projection="3d", facecolor="#F5F3EE")
    front.set_proj_type("ortho")
    front.set_xlim(-35, 35)
    front.set_ylim(-8, 92)
    front.set_zlim(-5, 21)
    front.set_box_aspect((70, 100, 26))
    front.view_init(elev=90, azim=-90)
    front.set_axis_off()
    add_mesh(front, body, body_color, 0.97)
    add_mesh(front, wing, wing_color, 0.98)
    add_mesh(front, cq_mesh(parts["short_peg"]), peg_color)
    add_mesh(front, cq_mesh(parts["free_wing_retainer"]), hardware_color)
    add_mesh(front, cq_mesh(parts["free_wing_screw"]), hardware_color)
    front.set_title("BIRD-FACING RESULT", fontsize=12, weight="bold", color="#17333B")
    front.text2D(
        0.5,
        0.02,
        f"plain Ø{D.short_peg_diameter:.1f} × {D.short_peg_front_z - D.short_peg_back_z:.1f} mm hollow peg\nflat face; one Ø{D.direct_screw_access_diameter:.1f} screw-access opening",
        transform=front.transAxes,
        ha="center",
        fontsize=8.8,
        color="#6A4037",
    )

    fig.text(0.025, 0.955, "DIRECT SG90 BODY DRIVE — SHORT PLAIN PEG", fontsize=20, weight="bold", color="#17333B")
    fig.text(
        0.025,
        0.917,
        "Actual generated BReps. The screw now enters from the bird side and bears on a deep local seat immediately above the spline.",
        fontsize=10.5,
        color="#52646A",
    )
    fig.text(
        0.5,
        0.025,
        "PROVISIONAL — measure the real SG90 spline, screw head/length, tapped depth, and printed fits before fabrication",
        ha="center",
        fontsize=10,
        color="#A13C32",
    )
    fig.subplots_adjust(left=0.01, right=0.99, top=0.87, bottom=0.08, wspace=0.01)
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def render_section(
    parts: dict[str, cq.Workplane | cq.Shape],
    clearance: dict[str, float | int],
    path: Path,
) -> None:
    fig = plt.figure(figsize=(15, 8), dpi=150, facecolor="#F5F3EE")
    ax = fig.add_axes([0.61, 0.06, 0.37, 0.84], projection="3d", facecolor="#F5F3EE")
    ax.set_proj_type("ortho")
    ax.set_xlim(-18, 18)
    ax.set_ylim(0, 22)
    ax.set_zlim(-51, 23)
    ax.set_box_aspect((36, 22, 74))
    ax.view_init(elev=0, azim=-90)
    ax.set_axis_off()

    for name, color, opacity in [
        ("deck", "#D8D8D3", 0.22),
        ("integral_body", "#B8B8B3", 1.0),
        ("servo", "#6E7477", 0.82),
        ("direct_servo_screw", "#777C80", 1.0),
    ]:
        clipped = half_section(solid(parts[name]))
        if clipped.Volume() > 1e-6:
            add_mesh(ax, cq_mesh(clipped), color, opacity)
    ax.plot(
        [D.foot_axis_x, D.foot_axis_x],
        [D.foot_axis_y, D.foot_axis_y],
        [-49, 21],
        color=COLORS["axis"],
        linestyle="--",
        linewidth=1.4,
    )
    ax.text2D(0.5, 0.98, "DIRECT SG90 → BODY", transform=ax.transAxes, ha="center", va="top", fontsize=12, weight="bold", color="#17333B")

    shoulder = fig.add_axes([0.33, 0.19, 0.27, 0.58], projection="3d", facecolor="#F5F3EE")
    shoulder.set_proj_type("ortho")
    shoulder.set_xlim(SHOULDER_NEUTRAL[0] - 12, SHOULDER_NEUTRAL[0] + 12)
    shoulder.set_ylim(SHOULDER_NEUTRAL[1], SHOULDER_NEUTRAL[1] + 18)
    shoulder.set_zlim(-5, 15)
    shoulder.set_box_aspect((24, 18, 20))
    shoulder.view_init(elev=0, azim=-90)
    shoulder.set_axis_off()
    for name, color, opacity in [
        # Use the actual active exported BReps here.  The earlier concept used
        # clean proxies that could conceal the archived lug/keyway.
        ("shoulder_body_actual", "#B8B8B3", 0.82),
        ("shoulder_wing_actual", "#8E908F", 1.0),
        ("free_wing_retainer", "#777C80", 1.0),
        ("free_wing_screw", "#777C80", 1.0),
    ]:
        clipped = half_section(solid(parts[name]), SHOULDER_NEUTRAL[1])
        if clipped.Volume() > 1e-6:
            add_mesh(shoulder, cq_mesh(clipped), color, opacity)
    shoulder.plot(
        [SHOULDER_NEUTRAL[0], SHOULDER_NEUTRAL[0]],
        [SHOULDER_NEUTRAL[1], SHOULDER_NEUTRAL[1]],
        [-4, 14],
        color=COLORS["axis"],
        linestyle="--",
        linewidth=1.2,
    )
    shoulder.text2D(0.5, 0.98, "WING BEARING — FREE", transform=shoulder.transAxes, ha="center", va="top", fontsize=12, weight="bold", color="#17333B")

    fig.text(0.026, 0.95, "BODY DRIVEN / WING FREE — DUAL AXIAL SECTIONS", fontsize=20, weight="bold", color="#17333B")
    fig.text(0.026, 0.914, "Right: base-center body drive. Middle: independent round shoulder bearing and no-clamp retainer.", fontsize=10.5, color="#52646A")
    notes = [
        "BODY DRIVEN — LOCAL SERVO-SCREW SEAT",
        "Base center / Ø7 body shaft / enclosure support bore / SG90 spline: 0.000 mm offset",
        (
            f"Integral foot-drive core clears wing by ≥{float(clearance['drive-core-minimum']):.2f} mm; "
            f"short-peg exact clearance ≥{float(clearance['features-exact-minimum']):.2f} mm "
            f"(AABB screen bottoms at {float(clearance['features-aabb-minimum']):.2f} mm; "
            f"{int(clearance['samples'])} poses over ±{D.internal_stop_degrees:.0f}°)"
        ),
        (
            f"Plain hollow peg z{D.short_peg_back_z:.1f}–{D.short_peg_front_z:.1f}; "
            f"Ø{D.short_peg_diameter:.1f} flush with leg"
        ),
        "Provisional SG90 spline socket carries torque directly in the integral body*",
        (
            f"Front-loaded Ø{D.direct_servo_screw_head_diameter:.1f} head bears at z={D.direct_screw_seat_z:.1f}; "
            f"Ø{D.direct_servo_screw_shank_diameter:.1f} shank threads only into servo output*"
        ),
        (
            f"Ø{D.direct_screw_access_diameter:.1f} head-insertion tunnel; 0.80 mm load land above spline; "
            "front face carries no clamp load"
        ),
        "WING FREE",
        "ACTUAL round Ø7 shaft / Ø7.6 body bore; NO KEY AT WING",
        "Ø14 countersunk retainer + flat-head screw leave 0.55 mm body gap*",
        "Wing bearing is not clamped and receives no servo torque",
    ]
    for index, note in enumerate(notes):
        fig.text(
            0.026,
            0.82 - index * 0.064,
            note,
            fontsize=9.1 if index not in (0, 7) else 10.3,
            weight="bold" if index in (0, 7) else "normal",
            color="#243A42",
            bbox={"boxstyle": "round,pad=0.28", "facecolor": "white", "alpha": 0.91, "edgecolor": "#C9D0D0"},
        )
    fig.text(0.026, 0.075, "* PROVISIONAL — measure the actual SG90 spline/screw and print fit coupons before fabrication", fontsize=10, color="#A13C32")
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def render_servo_screw_load_path(
    parts: dict[str, cq.Workplane | cq.Shape],
    path: Path,
) -> None:
    """Magnified geometry-derived proof of screw orientation and load path."""

    background = "#F5F3EE"
    body_color = "#B8B8B3"
    servo_color = "#687176"
    screw_color = "#3F464A"
    deck_color = "#D7D7D1"
    seat_color = "#B3264C"
    spline_color = "#2E6F82"
    fig = plt.figure(figsize=(16, 8.6), dpi=150, facecolor=background)

    def close_axis(position, title: str, zmax: float):
        axis = fig.add_axes(position, projection="3d", facecolor=background)
        axis.set_proj_type("ortho")
        axis.set_xlim(-5.8, 5.8)
        axis.set_ylim(0, 6.0)
        axis.set_zlim(-8.2, zmax)
        axis.set_box_aspect((11.6, 6.0, zmax + 8.2))
        axis.view_init(elev=0, azim=-90)
        axis.set_axis_off()
        axis.set_title(title, fontsize=12.5, weight="bold", color="#17333B", pad=2)
        return axis

    installed = close_axis([0.035, 0.205, 0.44, 0.64], "INSTALLED — TRUE AXIAL HALF-SECTION", 4.3)
    for name, color, opacity in (
        ("deck", deck_color, 0.18),
        ("integral_body", body_color, 0.98),
        ("servo", servo_color, 0.88),
    ):
        clipped = half_section(solid(parts[name]))
        if clipped.Volume() > 1e-6:
            add_mesh(installed, cq_mesh(clipped, tolerance=0.06), color, opacity)
    spline_proxy = spline_prism(
        D.direct_spline_major_diameter,
        D.direct_spline_minor_diameter,
        D.direct_spline_teeth,
        D.direct_spline_base_z,
        D.direct_spline_tip_z - D.direct_spline_base_z,
    ).cut(
        at_axis(D.direct_servo_pilot_back_z)
        .circle(1.70 / 2)
        .extrude(D.direct_spline_tip_z - D.direct_servo_pilot_back_z + 0.20)
    )
    add_mesh(installed, cq_mesh(half_section(solid(spline_proxy)), tolerance=0.04), spline_color, 0.88)
    add_mesh(installed, cq_mesh(half_section(solid(parts["direct_servo_screw"])), tolerance=0.04), screw_color, 1.0)
    installed.plot(
        [-5.2, 5.2], [0.02, 0.02],
        [D.direct_screw_seat_z, D.direct_screw_seat_z],
        color=seat_color, linewidth=2.0,
    )
    installed.plot(
        [-5.2, 5.2], [0.03, 0.03],
        [D.direct_spline_tip_z, D.direct_spline_tip_z],
        color=spline_color, linewidth=1.5, linestyle="--",
    )

    insertion = close_axis([0.525, 0.205, 0.44, 0.64], "FRONT INSERTION — ACTUAL PARTS", 11.5)
    for name, color, opacity in (
        ("deck", deck_color, 0.14),
        ("integral_body", body_color, 0.94),
        ("servo", servo_color, 0.76),
    ):
        clipped = half_section(solid(parts[name]))
        if clipped.Volume() > 1e-6:
            add_mesh(insertion, cq_mesh(clipped, tolerance=0.06), color, opacity)
    approach_offset = 12.0
    screw_section = half_section(solid(parts["direct_servo_screw"]))
    add_mesh(
        insertion,
        moved_z(cq_mesh(screw_section, tolerance=0.04), approach_offset),
        screw_color,
        1.0,
    )
    insertion.plot(
        [0, 0], [0.15, 0.15],
        [D.direct_screw_seat_z + approach_offset - 0.7, D.direct_screw_seat_z + 0.4],
        color=seat_color, linewidth=2.2,
    )
    insertion.scatter(
        [0], [0.15], [D.direct_screw_seat_z + 0.4],
        marker="v", s=48, c=seat_color, depthshade=False,
    )

    fig.text(0.03, 0.95, "SG90 RETENTION — HEAD SEATED AT THE MOTOR OUTPUT", fontsize=20, weight="bold", color="#17333B")
    fig.text(
        0.03, 0.91,
        "The visible circular boss is only an insertion/driver tunnel. Clamp load closes locally between the screw head and splined output.",
        fontsize=10.5, color="#52646A",
    )
    fig.text(
        0.05, 0.165,
        f"HEAD BEARS HERE: z={D.direct_screw_seat_z:.2f} mm  ·  {D.direct_screw_seat_z - D.direct_spline_tip_z:.2f} mm ahead of spline tip",
        fontsize=9.4, weight="bold", color=seat_color,
    )
    fig.text(
        0.05, 0.135,
        f"Finite printed load land: {D.direct_screw_seat_z - D.direct_spline_socket_front_z:.2f} mm  ·  screw head faces front",
        fontsize=9.1, color="#364B52",
    )
    fig.text(
        0.54, 0.165,
        f"FRONT LOAD: Ø{D.direct_servo_screw_head_diameter:.1f} head passes Ø{D.direct_screw_access_diameter:.1f} straight tunnel",
        fontsize=9.4, weight="bold", color="#364B52",
    )
    fig.text(
        0.54, 0.135,
        f"{(D.direct_screw_access_diameter - D.direct_servo_screw_head_diameter) / 2:.2f} mm radial insertion clearance*  ·  only the shank enters the SG90",
        fontsize=9.1, color="#52646A",
    )
    fig.text(
        0.5, 0.085,
        (
            f"Ø{D.short_peg_diameter:.1f} × {D.short_peg_front_z - D.short_peg_back_z:.1f} mm short boss  ·  "
            f"{(D.short_peg_diameter - D.direct_screw_access_diameter) / 2:.2f} mm radial wall  ·  "
            f"{D.direct_servo_screw_back_z - D.direct_servo_pilot_back_z:.2f} mm modeled tip-to-pilot-floor clearance*"
        ),
        ha="center", fontsize=10, color="#243A42",
    )
    fig.text(
        0.5, 0.045,
        "* PROVISIONAL — measure the supplied SG90 spline, screw, driver, under-head length, and tapped depth before fabrication",
        ha="center", fontsize=9.7, color="#A13C32",
    )
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def render_wing_pivot_countersunk_retainer(
    parts: dict[str, cq.Workplane | cq.Shape],
    archived: dict[str, object],
    path: Path,
) -> None:
    """Compare the actual archived key with the actual round active joint."""

    historical_body = archived.get("historical_body_shape")
    historical_wing = archived.get("historical_wing_shape")
    active_body = archived.get("body_shape")
    active_wing = archived.get("wing_shape")
    if not all(
        isinstance(shape, cq.Shape)
        for shape in (historical_body, historical_wing, active_body, active_wing)
    ):
        raise TypeError("shoulder comparison requires actual archived and active BReps")
    assert isinstance(historical_body, cq.Shape)
    assert isinstance(historical_wing, cq.Shape)
    assert isinstance(active_body, cq.Shape)
    assert isinstance(active_wing, cq.Shape)

    x, y = SHOULDER_NEUTRAL[:2]
    crop = at_point(x, y, -3.4).circle(12.0).extrude(H + 7.0).val()
    old_body_crop = historical_body.intersect(crop)
    old_wing_crop = historical_wing.intersect(crop)
    active_body_crop = active_body.intersect(crop)
    active_wing_crop = active_wing.intersect(crop)

    # Isolate the actual old lug material outside a Ø7 round shaft, before the
    # boss begins. This comes directly from the archived wing BRep.
    old_lug_zone = at_point(x, y, 0.40).circle(8.0).extrude(3.25).val()
    round_core = (
        at_point(x, y, 0.35)
        .circle(WING_SHAFT_DIAMETER / 2)
        .extrude(3.40)
        .val()
    )
    removed_lug = historical_wing.intersect(old_lug_zone).cut(round_core).clean()
    if removed_lug.Volume() <= 1.0:
        raise AssertionError(("archived lug highlight", removed_lug.Volume()))

    retainer = solid(parts["free_wing_retainer"])
    screw = solid(parts["free_wing_screw"])
    fig = plt.figure(figsize=(16, 8.6), dpi=150, facecolor="#F5F3EE")

    def setup(ax, *, section: bool) -> None:
        ax.set_proj_type("ortho")
        ax.set_xlim(x - 11.5, x + 11.5)
        ax.set_ylim(y - (0.1 if section else 10.0), y + 10.0)
        ax.set_zlim(-10.0, 15.5)
        ax.set_box_aspect((23, 10 if section else 20, 25.5))
        ax.view_init(elev=0 if section else 19, azim=-90 if section else -55)
        ax.set_axis_off()

    # Superseded actual archived geometry, exploded rearward to expose its lug.
    old_ax = fig.add_axes([0.015, 0.17, 0.31, 0.69], projection="3d", facecolor="#F5F3EE")
    setup(old_ax, section=False)
    old_shift = (0.0, 0.0, -4.8)
    add_mesh(old_ax, cq_mesh(half_section(old_body_crop, y)), "#D5C9AA", 0.72)
    add_mesh(old_ax, cq_mesh(old_wing_crop.translate(old_shift)), "#CF9E19", 0.82)
    add_mesh(old_ax, cq_mesh(removed_lug.translate(old_shift)), "#C83D37", 1.0)
    old_ax.plot([x, x], [y, y], [-9, 15], color=COLORS["axis"], linestyle="--", linewidth=1.1)
    old_ax.text2D(0.5, 0.98, "SUPERSEDED — KEYED BAYONET", transform=old_ax.transAxes, ha="center", va="top", fontsize=12.5, weight="bold", color="#8C2F2A")
    old_ax.text2D(0.5, 0.03, "actual archived lug shown red\nwing pulled rearward for inspection", transform=old_ax.transAxes, ha="center", fontsize=9.0, color="#6E4038")

    # Active actual geometry, exploded only along its common axis.
    new_ax = fig.add_axes([0.335, 0.17, 0.31, 0.69], projection="3d", facecolor="#F5F3EE")
    setup(new_ax, section=False)
    add_mesh(new_ax, cq_mesh(half_section(active_body_crop, y)), COLORS["body"], 0.76)
    add_mesh(new_ax, cq_mesh(active_wing_crop), COLORS["wing"], 0.96)
    add_mesh(new_ax, cq_mesh(retainer.translate((0, 0, -4.0))), COLORS["metal"], 1.0)
    add_mesh(new_ax, cq_mesh(screw.translate((0, 0, -7.4))), "#747B83", 1.0)
    new_ax.plot([x, x], [y, y], [-9, 15], color=COLORS["axis"], linestyle="--", linewidth=1.1)
    new_ax.text2D(0.5, 0.98, "ACTIVE — ROUND / SCREW RETAINED", transform=new_ax.transAxes, ha="center", va="top", fontsize=12.5, weight="bold", color="#17333B")
    new_ax.text2D(0.5, 0.03, "actual round shaft + circular retainer\nretainer and screw exploded rearward", transform=new_ax.transAxes, ha="center", fontsize=9.0, color="#40545A")

    # True assembled axial section through the active exported parts.
    section_ax = fig.add_axes([0.655, 0.17, 0.33, 0.69], projection="3d", facecolor="#F5F3EE")
    setup(section_ax, section=True)
    for shape, color, opacity in (
        (active_body_crop, COLORS["body"], 0.80),
        (active_wing_crop, COLORS["wing"], 1.0),
        (retainer, COLORS["metal"], 1.0),
        (screw, "#747B83", 1.0),
    ):
        clipped = half_section(shape, y)
        if clipped.Volume() > 1e-6:
            add_mesh(section_ax, cq_mesh(clipped), color, opacity)
    section_ax.plot([x, x], [y, y], [-9, 15], color=COLORS["axis"], linestyle="--", linewidth=1.1)
    section_ax.text2D(0.5, 0.98, "ACTIVE ASSEMBLED SECTION", transform=section_ax.transAxes, ha="center", va="top", fontsize=12.5, weight="bold", color="#17333B")
    section_ax.text2D(
        0.5,
        0.025,
        "Ø7 shaft / Ø7.6 bore · Ø2.9 pilot\nØ14 retainer · Ø3.4 pass · Ø6.4 countersink*",
        transform=section_ax.transAxes,
        ha="center",
        fontsize=8.8,
        color="#40545A",
    )

    fig.text(0.025, 0.955, "WING PIVOT — KEY REMOVED, COUNTERSUNK RETENTION ADDED", fontsize=20, weight="bold", color="#17333B")
    fig.text(
        0.025,
        0.918,
        "Geometry-derived comparison of the actual archived joint and active exports. The wing remains a separate free bearing part.",
        fontsize=10.5,
        color="#52646A",
    )
    fig.text(
        0.5,
        0.075,
        "NO KEY AT WING · flat-head screw Ø6.2 head / Ø3.0 shank* · retainer bottoms on shaft · 0.55 mm body gap",
        ha="center",
        fontsize=10.5,
        weight="bold",
        color="#A13C32",
    )
    fig.text(
        0.5,
        0.035,
        "* PROVISIONAL — final countersink angle, screw standard, thread formation, and printed fit require measured hardware + coupon",
        ha="center",
        fontsize=9.3,
        color="#6B5550",
    )
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def render_exploded(
    parts: dict[str, cq.Workplane | cq.Shape],
    body: tm.Trimesh,
    wing: tm.Trimesh,
    path: Path,
) -> None:
    fig = plt.figure(figsize=(12, 8), dpi=150, facecolor="#F5F3EE")
    ax = fig.add_axes([0.31, 0.03, 0.67, 0.91], projection="3d", facecolor="#F5F3EE")
    ax.set_proj_type("ortho")
    ax.set_xlim(-66, 66)
    ax.set_ylim(-65, 96)
    ax.set_zlim(-82, 58)
    ax.set_box_aspect((132, 161, 140))
    ax.view_init(elev=32, azim=-62)
    ax.set_axis_off()
    add_mesh(ax, moved_z(wing, 45.0), COLORS["wing"], 0.98)
    add_mesh(ax, moved_z(cq_mesh(parts["free_wing_retainer"]), 45.0), COLORS["metal"])
    add_mesh(ax, moved_z(cq_mesh(parts["free_wing_screw"]), 45.0), COLORS["metal"])
    add_mesh(ax, moved_z(cq_mesh(parts["button_cap"]), 28.0), COLORS["cap"])
    add_mesh(ax, moved_z(body, 15.0), COLORS["body"], 0.95)
    add_mesh(ax, cq_mesh(parts["deck"]), COLORS["deck"], 0.16)
    add_mesh(ax, moved_z(cq_mesh(parts["direct_servo_screw"]), -10.0), COLORS["metal"])
    add_mesh(ax, moved_z(cq_mesh(parts["servo"]), -25.0), COLORS["servo"], 0.82)

    fig.text(0.026, 0.95, "BODY DRIVE + FREE WING — EXPLODED", fontsize=20, weight="bold", color="#17333B")
    fig.text(0.026, 0.914, "The body/pivot stays whole; the old cup/adapter/horn stack is gone.", fontsize=10.5, color="#52646A")
    notes = [
        "1  WING FREE: separate approved +8% wing + round retainer/screw",
        "2  BODY DRIVEN: body + web + pivot rod + feet are ONE printed solid",
        f"3  white button face sits {D.button_cap_face_recess:.1f} mm below the surrounding yellow plane",
        "4  integral Ø7 shaft runs directly in the reinforced enclosure-top bore",
        "5  included short SG90 screw retains the body without a long through-fastener*",
        "6  SG90 spline engages the body socket directly; no printed mount stack",
        "7  SG90 output / support bore / foot features remain exactly at base center",
    ]
    for index, note in enumerate(notes):
        fig.text(
            0.026,
            0.82 - index * 0.067,
            note,
            fontsize=9.5,
            color="#243A42",
            bbox={"boxstyle": "round,pad=0.30", "facecolor": "white", "alpha": 0.90, "edgecolor": "#C9D0D0"},
        )
    fig.text(0.026, 0.10, "PROVISIONAL — measure SG90 spline/screw; verify web, access-bore wall, support fit, stops, and print orientation", fontsize=9.8, color="#A13C32")
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def render_integral_body_proof(
    parts: dict[str, cq.Workplane | cq.Shape],
    wing: tm.Trimesh,
    clearance: dict[str, float | int],
    path: Path,
) -> None:
    """Show that body, pivot rod, drive shaft, and feet are one CAD solid."""

    integral_shape = solid(parts["integral_body"])
    integral_mesh = cq_mesh(integral_shape, tolerance=0.08)
    integral_mesh.process(validate=True)
    wing_retainer = cq_mesh(parts["free_wing_retainer"])
    wing_screw = cq_mesh(parts["free_wing_screw"])
    fig = plt.figure(figsize=(16, 7.5), dpi=150, facecolor="#F5F3EE")

    isolated = fig.add_subplot(1, 3, 1, projection="3d", facecolor="#F5F3EE")
    isolated.set_proj_type("ortho")
    isolated.set_xlim(-30, 30)
    isolated.set_ylim(-8, 98)
    isolated.set_zlim(-14, 22)
    isolated.set_box_aspect((60, 106, 36))
    isolated.view_init(elev=31, azim=-66)
    isolated.set_axis_off()
    add_mesh(isolated, integral_mesh, COLORS["body"], 0.98)
    isolated.set_title("ONE PRINTED SOLID", fontsize=12, weight="bold", color="#17333B")
    isolated.text2D(
        0.5,
        0.03,
        "body + hidden web + pivot rod + feet\nvalid BRep · exactly 1 solid",
        transform=isolated.transAxes,
        ha="center",
        fontsize=9,
        color="#7A4031",
    )

    section = fig.add_subplot(1, 3, 2, projection="3d", facecolor="#F5F3EE")
    section.set_proj_type("ortho")
    section.set_xlim(-18, 18)
    section.set_ylim(0, 24)
    section.set_zlim(-51, 23)
    section.set_box_aspect((36, 24, 74))
    section.view_init(elev=0, azim=-90)
    section.set_axis_off()
    for name, color, opacity in [
        ("deck", COLORS["deck"], 0.22),
        ("integral_body", COLORS["body"], 1.0),
        ("servo", COLORS["servo"], 0.80),
        ("direct_servo_screw", COLORS["metal"], 1.0),
        ("button_cap", COLORS["cap"], 1.0),
    ]:
        clipped = half_section(solid(parts[name]))
        if clipped.Volume() > 1e-6:
            add_mesh(section, cq_mesh(clipped), color, opacity)
    section.plot(
        [D.foot_axis_x, D.foot_axis_x],
        [D.foot_axis_y, D.foot_axis_y],
        [-49, 21],
        color=COLORS["axis"],
        linestyle="--",
        linewidth=1.4,
    )
    section.set_title("CONTINUOUS DRIVE PATH", fontsize=12, weight="bold", color="#17333B")
    section.text2D(
        0.5,
        0.03,
        "yellow body/web/Ø7 shaft = one solid\ndirect spline socket + short SG90 screw; no mount stack",
        transform=section.transAxes,
        ha="center",
        fontsize=9,
        color="#7A4031",
    )

    separated = fig.add_subplot(1, 3, 3, projection="3d", facecolor="#F5F3EE")
    separated.set_proj_type("ortho")
    separated.set_xlim(-32, 32)
    separated.set_ylim(-8, 98)
    separated.set_zlim(-14, 54)
    separated.set_box_aspect((64, 106, 68))
    separated.view_init(elev=31, azim=-66)
    separated.set_axis_off()
    add_mesh(separated, integral_mesh, COLORS["body"], 0.98)
    add_mesh(separated, moved_z(wing, 30.0), COLORS["wing"], 0.98)
    add_mesh(separated, moved_z(wing_retainer, 30.0), COLORS["metal"])
    add_mesh(separated, moved_z(wing_screw, 30.0), COLORS["metal"])
    add_mesh(separated, cq_mesh(parts["button_cap"]), COLORS["cap"])
    separated.set_title("ONLY THE WING SEPARATES", fontsize=12, weight="bold", color="#17333B")
    separated.text2D(
        0.5,
        0.03,
        "free wing + retainer lift away\nwhite access button is the only other printed loose part",
        transform=separated.transAxes,
        ha="center",
        fontsize=9,
        color="#7A4031",
    )

    fig.text(
        0.025,
        0.955,
        "BIRD BODY + PIVOT ROD = ONE CONTINUOUS DRIVEN PART",
        fontsize=20,
        weight="bold",
        color="#17333B",
    )
    fig.text(
        0.025,
        0.918,
        "Yellow is one fused CAD solid. The wing remains a separate gravity-referenced part.",
        fontsize=10.5,
        color="#52646A",
    )
    fig.text(
        0.5,
        0.022,
        (
            f"watertight STL · 1 mesh body · 61-pose body/wing maximum overlap "
            f"{float(clearance['integral-body-maximum-overlap']):.6f} mm³ · "
            f"visible-foot clearance {float(clearance['features-minimum']):.3f} mm"
        ),
        ha="center",
        fontsize=10,
        color="#A13C32",
    )
    fig.subplots_adjust(left=0.01, right=0.99, top=0.87, bottom=0.08, wspace=0.01)
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def validate_and_export(
    parts: dict[str, cq.Workplane | cq.Shape],
    archived: dict[str, object],
    clearance: dict[str, float | int],
) -> None:
    """Fail closed on the active direct-SG90 body and unchanged free wing."""

    archived_body_mesh = archived["body_mesh"]
    integral_body_mesh = archived["integral_body_mesh"]
    wing_mesh = archived["wing_mesh"]
    archived_body_shape = archived["body_shape"]
    integral_body_shape = archived["integral_body_shape"]
    wing_shape = archived["wing_shape"]
    if not all(isinstance(mesh, tm.Trimesh) for mesh in (archived_body_mesh, integral_body_mesh, wing_mesh)):
        raise TypeError("component mesh type")
    if not all(isinstance(shape, cq.Shape) for shape in (archived_body_shape, integral_body_shape, wing_shape)):
        raise TypeError("component shape type")
    assert isinstance(archived_body_mesh, tm.Trimesh)
    assert isinstance(integral_body_mesh, tm.Trimesh)
    assert isinstance(wing_mesh, tm.Trimesh)
    assert isinstance(archived_body_shape, cq.Shape)
    assert isinstance(integral_body_shape, cq.Shape)
    assert isinstance(wing_shape, cq.Shape)
    joining_overlap = float(archived["integral_joining_overlap"])
    wing_source_label = str(archived.get("wing_source_label", "active free wing"))

    report = [
        "CANARY DIRECT-SERVO FOOT-PIVOT VALIDATION",
        "==========================================",
        "",
        "Status: geometry-derived provisional concept; not approved for print.",
        "Generator: work/foot_pivot_concept.py",
        "",
        "PRINTED SOLID / MESH EXPORT CHECKS",
    ]
    printed = {
        "integral-body-drive": integral_body_shape,
        "free-wing": wing_shape,
        "wing-retainer": parts["free_wing_retainer"],
    }
    for name, part in printed.items():
        shape = solid(part)
        if not shape.isValid() or len(shape.Solids()) != 1:
            raise AssertionError((name, shape.isValid(), len(shape.Solids())))
        stl_path = OUT / f"foot-pivot-{name}.stl"
        cq.exporters.export(shape, str(stl_path), tolerance=0.02, angularTolerance=0.10)
        if name in {"integral-body-drive", "free-wing"}:
            cq.exporters.export(shape, str(OUT / f"foot-pivot-{name}.step"))
        mesh = load_mesh(stl_path)
        if not mesh.is_watertight or not mesh.is_volume or mesh.body_count != 1:
            raise AssertionError((name, mesh.is_watertight, mesh.is_volume, mesh.body_count))
        box = shape.BoundingBox()
        report.append(
            f"- {name}: valid single solid; STL watertight={mesh.is_watertight}, "
            f"volume={mesh.is_volume}, bodies={mesh.body_count}; "
            f"bbox={box.xlen:.3f} × {box.ylen:.3f} × {box.zlen:.3f} mm"
        )

    drive_core = solid(parts["drive_core"])
    deck = solid(parts["deck"])
    servo = solid(parts["servo"])
    direct_screw = solid(parts["direct_servo_screw"])
    direct_screw_head = solid(make_included_servo_screw_head())
    direct_screw_shank = solid(make_included_servo_screw_shank())
    drive_core_box = drive_core.BoundingBox()
    wing_box = wing_shape.BoundingBox()

    body_deck_overlap = float(integral_body_shape.intersect(deck).Volume())
    body_deck_distance = float(integral_body_shape.distance(deck))
    body_servo_overlap = float(integral_body_shape.intersect(servo).Volume())
    body_servo_distance = float(integral_body_shape.distance(servo))
    screw_body_overlap = float(direct_screw.intersect(integral_body_shape).Volume())
    screw_body_distance = float(direct_screw_head.distance(integral_body_shape))
    screw_head_servo_overlap = float(direct_screw_head.intersect(servo).Volume())
    screw_shank_servo_engagement = float(direct_screw_shank.intersect(servo).Volume())
    direct_cut_refill = float(integral_body_shape.intersect(solid(make_direct_drive_cuts())).Volume())
    unintended = {
        "integral body/stationary deck": body_deck_overlap,
        "integral body/servo envelope": body_servo_overlap,
        "included screw/body pass and access bores": screw_body_overlap,
        "direct socket/access cuts refilled": direct_cut_refill,
    }
    if any(value > 1e-6 for value in unintended.values()):
        raise AssertionError(unintended)
    if screw_body_distance > 1e-6:
        raise AssertionError(("screw-head bearing contact", screw_body_distance))
    if screw_head_servo_overlap > 1e-6:
        raise AssertionError(("screw head must clear servo", screw_head_servo_overlap))
    if screw_shank_servo_engagement <= 0:
        raise AssertionError(("intended shank/thread engagement", screw_shank_servo_engagement))
    if joining_overlap <= 1.0 or len(integral_body_shape.Solids()) != 1:
        raise AssertionError(("integral body continuity", joining_overlap, len(integral_body_shape.Solids())))

    radial_clearance = (D.bearing_bore_diameter - D.shaft_diameter) / 2
    socket_major = D.direct_spline_major_diameter + 2 * D.direct_spline_socket_clearance
    socket_minor = D.direct_spline_minor_diameter + 2 * D.direct_spline_socket_clearance
    socket_wall = (D.shaft_diameter - socket_major) / 2
    access_wall = (D.short_peg_diameter - D.direct_screw_access_diameter) / 2
    head_insertion_radial_clearance = (
        D.direct_screw_access_diameter - D.direct_servo_screw_head_diameter
    ) / 2
    load_land_thickness = D.direct_screw_seat_z - D.direct_spline_socket_front_z
    spline_tip_to_bearing_plane = D.direct_screw_seat_z - D.direct_spline_tip_z
    screw_tip_bottom_clearance = D.direct_servo_screw_back_z - D.direct_servo_pilot_back_z
    bearing_probe_thickness = 0.02
    bearing_probe = solid(
        at_axis(D.direct_screw_seat_z - bearing_probe_thickness)
        .circle(D.direct_servo_screw_head_diameter / 2)
        .extrude(bearing_probe_thickness)
    )
    bearing_annulus_area = float(
        integral_body_shape.intersect(bearing_probe).Volume() / bearing_probe_thickness
    )
    if abs(radial_clearance - 0.30) > 1e-9:
        raise AssertionError(radial_clearance)
    if body_deck_distance + 1e-6 < D.root_flange_deck_gap:
        raise AssertionError(("root/deck running gap", body_deck_distance))
    if not (
        D.direct_servo_screw_shank_diameter < D.direct_servo_screw_pass_diameter
        < D.direct_servo_screw_head_diameter < D.direct_screw_access_diameter
        < socket_minor
    ):
        raise AssertionError("direct screw insertion/retention diameters are not ordered")
    if socket_wall <= 0.8 or access_wall < 0.75:
        raise AssertionError(("direct-interface wall", socket_wall, access_wall))
    if head_insertion_radial_clearance < 0.10:
        raise AssertionError(("screw-head insertion clearance", head_insertion_radial_clearance))
    if load_land_thickness < 0.60 or spline_tip_to_bearing_plane > 1.00:
        raise AssertionError(("local screw load land", load_land_thickness, spline_tip_to_bearing_plane))
    if screw_tip_bottom_clearance < 0.20:
        raise AssertionError(("screw-tip bottom clearance", screw_tip_bottom_clearance))
    if bearing_annulus_area < 5.0:
        raise AssertionError(("screw-head bearing annulus", bearing_annulus_area))
    if D.screw_clearance_diameter <= WING_PILOT_DIAMETER:
        raise AssertionError("wing pass-through must exceed receiving pilot")
    if D.render_motion_degrees > D.internal_stop_degrees:
        raise AssertionError("rendered motion exceeds stop envelope")

    if float(clearance["drive-core-minimum"]) + 1e-6 < D.minimum_free_wing_clearance:
        raise AssertionError(("drive-core/free-wing clearance", clearance["drive-core-minimum"]))
    if float(clearance["features-minimum"]) + 1e-6 < D.minimum_free_wing_clearance:
        raise AssertionError(("front feature/free-wing clearance", clearance["features-minimum"]))
    if float(clearance["integral-body-maximum-overlap"]) > 1e-6:
        raise AssertionError(("integral body/free-wing overlap", clearance["integral-body-maximum-overlap"]))

    short_peg = solid(parts["short_peg"])
    short_peg_box = short_peg.BoundingBox()
    short_peg_length = D.short_peg_front_z - D.short_peg_back_z
    projection = short_peg_box.zmax - (D.integral_web_z + D.integral_web_thickness)
    if abs(projection) > 1e-6:
        raise AssertionError(("peg projection beyond leg", projection))
    report.append(f"- Perch projection beyond leg={projection:.3f} mm")
    if access_wall < 0.65:
        raise AssertionError(("short peg access wall", access_wall))
    if abs(short_peg_box.zmin - D.short_peg_back_z) > 1e-6 or abs(short_peg_box.zmax - D.short_peg_front_z) > 1e-6:
        raise AssertionError(("short peg z extent", short_peg_box.zmin, short_peg_box.zmax))

    coaxial_points = {
        "circular-base center": np.asarray((0.0, 0.0)),
        "reinforced enclosure support bore": np.asarray((D.foot_axis_x, D.foot_axis_y)),
        "integral body shaft": np.asarray((D.foot_axis_x, D.foot_axis_y)),
        "short plain hollow peg": np.asarray((D.foot_axis_x, D.foot_axis_y)),
        "direct SG90 output": np.asarray((D.foot_axis_x, D.foot_axis_y)),
        "translated bird foot": np.asarray((D.bird_foot_axis_local_x + BIRD_SHIFT[0], D.bird_foot_axis_local_y + BIRD_SHIFT[1])),
    }
    coaxial_offsets = {name: float(np.linalg.norm(point)) for name, point in coaxial_points.items()}
    if any(value > 1e-9 for value in coaxial_offsets.values()):
        raise AssertionError(coaxial_offsets)

    pose_checks: list[tuple[float, np.ndarray, float, float, float]] = []
    for angle in (-D.render_motion_degrees, 0.0, D.render_motion_degrees):
        body_pose = integral_body_shape.rotate((0, 0, 0), (0, 0, 1), angle)
        shoulder = shoulder_position(angle)
        delta = shoulder - SHOULDER_NEUTRAL
        wing_pose = wing_shape.translate(tuple(delta))
        theta = math.radians(angle)
        body_shoulder = np.asarray((
            math.cos(theta) * SHOULDER_NEUTRAL[0] - math.sin(theta) * SHOULDER_NEUTRAL[1],
            math.sin(theta) * SHOULDER_NEUTRAL[0] + math.cos(theta) * SHOULDER_NEUTRAL[1],
            0.0,
        ))
        alignment_error = float(np.linalg.norm(body_shoulder - (SHOULDER_NEUTRAL + delta)))
        intersection = float(body_pose.intersect(wing_pose).Volume())
        if alignment_error > 1e-9 or intersection > 1e-6:
            raise AssertionError((angle, alignment_error, intersection))
        pose_checks.append((angle, shoulder, alignment_error, intersection, -angle))

    body_back_z = float(archived_body_mesh.bounds[0, 2])
    measured_no_clamp_gap = body_back_z - (-D.free_wing_axial_gap)
    free_retainer = solid(parts["free_wing_retainer"])
    free_screw = solid(parts["free_wing_screw"])
    retainer_body_overlap = float(free_retainer.intersect(archived_body_shape).Volume())
    retainer_body_distance = float(free_retainer.distance(archived_body_shape))
    retainer_wing_distance = float(free_retainer.distance(wing_shape))
    retainer_screw_overlap = float(free_retainer.intersect(free_screw).Volume())
    screw_wing_thread_interference = float(free_screw.intersect(wing_shape).Volume())
    retainer_back_datum = -D.free_wing_axial_gap - D.free_wing_retainer_thickness
    screw_head_flush_error = abs(retainer_back_datum - free_screw.BoundingBox().zmin)
    if abs(measured_no_clamp_gap - D.free_wing_axial_gap) > 1e-5:
        raise AssertionError(measured_no_clamp_gap)
    if retainer_body_overlap > 1e-6 or abs(retainer_body_distance - D.free_wing_axial_gap) > 1e-5:
        raise AssertionError(("free-wing retainer/body", retainer_body_overlap, retainer_body_distance))
    if retainer_wing_distance > 1e-6 or retainer_screw_overlap > 1e-6:
        raise AssertionError(("free-wing retainer bottoming", retainer_wing_distance, retainer_screw_overlap))
    if screw_head_flush_error > 1e-5 or screw_wing_thread_interference <= 0:
        raise AssertionError(("free-wing screw", screw_head_flush_error, screw_wing_thread_interference))

    shoulder_x, shoulder_y = SHOULDER_NEUTRAL[:2]
    wing_pilot_probe = at_point(shoulder_x, shoulder_y, WING_PILOT_BACK_Z).circle(WING_PILOT_DIAMETER / 2).extrude(WING_PILOT_FRONT_Z - WING_PILOT_BACK_Z).val()
    body_bore_probe = at_point(shoulder_x, shoulder_y, -0.5).circle(BODY_BORE_DIAMETER / 2).extrude(H + 1.0).val()
    wing_pilot_refill = float(wing_shape.intersect(wing_pilot_probe).Volume())
    body_bore_refill = float(archived_body_shape.intersect(body_bore_probe).Volume())
    if wing_pilot_refill > 1e-6 or body_bore_refill > 1e-6:
        raise AssertionError(("round shoulder openings", wing_pilot_refill, body_bore_refill))
    historical_body_shape = archived.get("historical_body_shape")
    if not isinstance(historical_body_shape, cq.Shape):
        raise TypeError("historical body shape")
    restored_keyway_volume = float(archived_body_shape.cut(historical_body_shape).Volume())
    if restored_keyway_volume <= 1.0:
        raise AssertionError(("former body keyway not restored", restored_keyway_volume))

    total_volume = float(integral_body_mesh.volume + wing_mesh.volume)
    bird_com = (
        np.asarray(integral_body_mesh.center_mass) * integral_body_mesh.volume
        + np.asarray(wing_mesh.center_mass) * wing_mesh.volume
    ) / total_volume
    com_lever = float(np.linalg.norm(bird_com[:2] - AXIS[:2]))
    estimated_solid_pla_mass_kg = float(total_volume * 1.24e-6)
    estimated_wall_moment_nm = estimated_solid_pla_mass_kg * 9.80665 * com_lever / 1000

    assembly_items = [
        (integral_body_shape, "BODY + PIVOT DRIVEN - one continuous print", cq.Color(1.0, 0.80, 0.03)),
        (wing_shape, f"WING FREE - {wing_source_label}", cq.Color(0.93, 0.60, 0.03)),
        (free_retainer, "Circular free-wing retainer", cq.Color(0.66, 0.68, 0.72)),
        (free_screw, "Free-wing flat-head screw envelope", cq.Color(0.58, 0.60, 0.64)),
        (deck, "Reinforced enclosure-top support proxy", cq.Color(0.80, 0.81, 0.78, 0.25)),
        (servo, "SG90 envelope and provisional spline", cq.Color(0.08, 0.43, 0.65)),
        (direct_screw, "Included short SG90 screw envelope", cq.Color(0.66, 0.68, 0.72)),
    ]
    assembly = cq.Assembly(name="Canary direct-SG90 circular-foot concept")
    for shape, name, color in assembly_items:
        assembly.add(shape, name=name, color=color)
    expected_step_solids = sum(len(shape.Solids()) for shape, _, _ in assembly_items)
    step_path = OUT / "foot-pivot-concept.step"
    assembly.export(str(step_path))
    imported = cq.importers.importStep(str(step_path)).val()
    if not imported.isValid() or len(imported.Solids()) != expected_step_solids:
        raise AssertionError((imported.isValid(), len(imported.Solids()), expected_step_solids))

    report.extend([
        f"- STEP re-import: valid={imported.isValid()}, solids={len(imported.Solids())}",
        f"- Integral body/pivot: watertight={integral_body_mesh.is_watertight}, bodies={integral_body_mesh.body_count}; pre-union seam overlap={joining_overlap:.6f} mm³",
        f"- {wing_source_label}: watertight={wing_mesh.is_watertight}, bodies={wing_mesh.body_count}",
        "- Old cup, printed adapter, separate horn proxy, and separate bearing block are absent.",
        "",
        "DIRECT SG90 / ENCLOSURE SUPPORT",
        f"- Moving shaft / stationary top bore: Ø{D.shaft_diameter:.2f} / Ø{D.bearing_bore_diameter:.2f} mm; radial clearance={radial_clearance:.2f} mm/side",
        f"- Body/deck overlap={body_deck_overlap:.6f} mm³; distance={body_deck_distance:.3f} mm; authored flange gap={D.root_flange_deck_gap:.2f} mm",
        f"- Provisional spline {D.direct_spline_teeth}T Ø{D.direct_spline_major_diameter:.2f}/Ø{D.direct_spline_minor_diameter:.2f}; socket Ø{socket_major:.2f}/Ø{socket_minor:.2f}; minimum wall={socket_wall:.2f} mm",
        f"- Body/SG90 overlap={body_servo_overlap:.6f} mm³; distance={body_servo_distance:.3f} mm",
        f"- Included screw proxy Ø{D.direct_servo_screw_head_diameter:.2f} head / Ø{D.direct_servo_screw_shank_diameter:.2f} shank; body pass Ø{D.direct_servo_screw_pass_diameter:.2f}; front head tunnel Ø{D.direct_screw_access_diameter:.2f}",
        f"- Plain hollow peg Ø{D.short_peg_diameter:.2f} × {short_peg_length:.2f} mm at z={D.short_peg_back_z:.2f}..{D.short_peg_front_z:.2f}; head-tunnel radial wall={access_wall:.2f} mm",
        f"- Front-loaded head radial insertion clearance={head_insertion_radial_clearance:.2f} mm; head/body distance={screw_body_distance:.6f} mm; screw/body overlap={screw_body_overlap:.6f} mm³",
        f"- Local bearing plane z={D.direct_screw_seat_z:.2f}; printed load land={load_land_thickness:.2f} mm; spline-tip-to-seat={spline_tip_to_bearing_plane:.2f} mm; bearing annulus≈{bearing_annulus_area:.2f} mm²",
        f"- Head/servo overlap={screw_head_servo_overlap:.6f} mm³; shank/thread engagement envelope={screw_shank_servo_engagement:.6f} mm³; screw-tip bottom clearance={screw_tip_bottom_clearance:.2f} mm",
        "- The screw inserts from the bird/front side. Its underside bears on the deep local seat immediately above the spline; the visible tunnel carries no clamp load.",
        "- No front cap, toe arcs, decorative nub, counterbore, or pick notch is present.",
        "",
        "COAXIALITY — BASE CENTER (0, 0)",
        *[f"- {name}: offset={value:.3f} mm" for name, value in coaxial_offsets.items()],
        "",
        "BODY DRIVEN / WING FREE",
        f"- Local foot ({D.bird_foot_axis_local_x:.3f}, {D.bird_foot_axis_local_y:.3f}) translates by ({BIRD_SHIFT[0]:.3f}, {BIRD_SHIFT[1]:.3f}) mm to base center.",
        *[
            f"- body={angle:+.1f}°: shoulder=({point[0]:.6f}, {point[1]:.6f}); alignment error={error:.9f} mm; body/wing intersection={intersection:.6f} mm³; relative wing={relative:+.1f}°"
            for angle, point, error, intersection, relative in pose_checks
        ],
        "- Body, hidden web, rear shaft, and short hollow peg are one driven solid. The separate wing receives translation only and stays gravity referenced.",
        "",
        "61-POSE FREE-WING CLEARANCE",
        f"- Required minimum={D.minimum_free_wing_clearance:.3f} mm; drive core={float(clearance['drive-core-minimum']):.3f} mm at {float(clearance['drive-core-minimum-angle']):+.1f}°; overlap={float(clearance['drive-core-maximum-overlap']):.6f} mm³",
        f"- Short-peg exact BRep minimum={float(clearance['features-exact-minimum']):.3f} mm at {float(clearance['features-exact-minimum-angle']):+.1f}°; AABB screening minimum={float(clearance['features-aabb-minimum']):.3f} mm at {float(clearance['features-aabb-minimum-angle']):+.1f}° (zero is inconclusive, not contact)",
        f"- Short-peg overlap={float(clearance['features-maximum-overlap']):.6f} mm³; complete body overlap={float(clearance['integral-body-maximum-overlap']):.6f} mm³",
        f"- Core z={drive_core_box.zmin:.3f}..{drive_core_box.zmax:.3f}; wing z={wing_box.zmin:.3f}..{wing_box.zmax:.3f}",
        "",
        "FREE WING JOINT — UNCHANGED",
        f"- Round shaft/body bore Ø{WING_SHAFT_DIAMETER:.2f}/Ø{BODY_BORE_DIAMETER:.2f}; no key, lug, flat, or torque feature.",
        f"- Retainer Ø{D.free_wing_retainer_diameter:.2f} × {D.free_wing_retainer_thickness:.2f}; pass/pilot Ø{D.screw_clearance_diameter:.2f}/Ø{WING_PILOT_DIAMETER:.2f}; no-clamp gap={measured_no_clamp_gap:.2f} mm",
        f"- Retainer/body overlap/distance={retainer_body_overlap:.6f} mm³/{retainer_body_distance:.3f} mm; wing bottoming={retainer_wing_distance:.6f} mm; screw overlap={retainer_screw_overlap:.6f} mm³; flush error={screw_head_flush_error:.6f} mm",
        f"- Pilot/bore refill={wing_pilot_refill:.6f}/{body_bore_refill:.6f} mm³; former keyway restoration={restored_keyway_volume:.6f} mm³; screw/pilot engagement={screw_wing_thread_interference:.6f} mm³",
        "",
        "PRESENTATION / LOAD CONTEXT",
        f"- Short plain peg Ø{D.short_peg_diameter:.2f} × {short_peg_length:.2f} mm; flat front face and open driver bore",
        f"- Bird COM=({bird_com[0]:.3f}, {bird_com[1]:.3f}, {bird_com[2]:.3f}) mm; in-plane lever={com_lever:.2f} mm; solid-PLA illustration={estimated_solid_pla_mass_kg * 1000:.1f} g / {estimated_wall_moment_nm:.4f} N·m wall-plane moment",
        "",
        "UNVALIDATED / MEASUREMENT GATES",
        "- Actual SG90 spline form/diameters/output height and included screw head/shank/under-head length/driver size/tapped depth.",
        "- Socket fit/strength, access-bore wall, top support wear, print orientation, stops, balance, servo power, and all physical fits.",
        "- Free-wing screw standard/countersink/thread formation remain provisional and require a coupon.",
    ])
    (OUT / "foot-pivot-validation.txt").write_text("\n".join(report) + "\n", encoding="utf-8", newline="\n")


def main() -> None:
    foot_roles = make_visible_foot_feature_components()
    drive_core = make_integral_drive_core()
    front_features = solid(foot_roles["fused"])
    parts = {
        "drive_core": drive_core,
        "foot_features": foot_roles["fused"],
        "front_features": front_features,
        "short_peg": foot_roles["short-peg"],
        "servo": make_servo_proxy(),
        "deck": make_deck_proxy(),
        "direct_servo_screw": make_included_servo_screw(),
        "free_wing_retainer": make_free_wing_retainer(),
        "free_wing_screw": make_free_wing_screw(),
    }
    archived = with_active_free_wing(
        load_archived_components(),
        make_larger_wing(include_foot_sweep_relief=False),
        source_label="approved +8% full-profile free-wing concept (no relief)",
    )
    archived = with_integral_body_drive(archived, drive_core)
    integral_body_shape = archived["integral_body_shape"]
    integral_body = archived["integral_body_mesh"]
    archived_body = archived["body_mesh"]
    wing = archived["wing_mesh"]
    assert isinstance(integral_body_shape, cq.Shape)
    assert isinstance(integral_body, tm.Trimesh)
    assert isinstance(archived_body, tm.Trimesh)
    assert isinstance(wing, tm.Trimesh)
    parts["integral_body"] = integral_body_shape
    body_shape = archived["body_shape"]
    wing_shape = archived["wing_shape"]
    assert isinstance(body_shape, cq.Shape)
    assert isinstance(wing_shape, cq.Shape)
    parts["shoulder_body_actual"] = body_shape
    parts["shoulder_wing_actual"] = wing_shape
    clearance = sample_drive_core_to_wing_clearance(parts, wing_shape)
    validate_and_export(parts, archived, clearance)
    render_short_drive_peg(
        parts,
        integral_body,
        wing,
        OUT / "direct-servo-short-peg.png",
    )
    render_section(parts, clearance, OUT / "direct-servo-short-peg-section.png")
    render_servo_screw_load_path(parts, OUT / "direct-servo-screw-load-path.png")
    render_wing_pivot_countersunk_retainer(
        parts,
        archived,
        OUT / "wing-pivot-countersunk-retainer.png",
    )
    print("wrote foot-pivot concept outputs to", OUT)


if __name__ == "__main__":
    main()
