"""Build and render a provisional circular enclosure concept for Canary.

This file deliberately leaves the archived bird and pivot sources untouched.
Every enclosure and electronics dimension below is a visualization assumption,
not a released manufacturing dimension.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import math

import cadquery as cq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Patch, Polygon
from matplotlib.colors import to_rgb
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import trimesh as tm


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs" / "concepts"
OUT.mkdir(parents=True, exist_ok=True)


@dataclass(frozen=True)
class Dims:
    # All dimensions in this class are provisional unless explicitly inherited.
    # Ø105 is the compact repacked study size.  The board envelopes and bosses
    # are shifted inward rather than clipped; the unchanged 80 mm bird is
    # allowed to overhang the disk.
    enclosure_od: float = 105.0
    # 40 mm provides useful vertical assembly margin around the 30.3 mm SG90
    # and the full 20 mm Dupont/wire-bend volume.
    enclosure_height: float = 40.0
    wall: float = 3.3
    deck: float = 3.0
    bottom_thickness: float = 2.2
    bottom_radial_clearance: float = 0.25
    bottom_insert_depth: float = 2.4
    bottom_bolt_circle: float = 42.5
    diagonal_posts: bool = False
    bottom_through_hole: float = 3.4
    bottom_counterbore: float = 6.4
    bottom_counterbore_depth: float = 1.0
    # Provisional wall-mount features.  The keyhole's large entry passes a
    # drywall-screw head; the narrow neck captures the shank after the plate is
    # lowered.  Final values require the actual screw and wall stand-off.
    wall_keyhole_spacing: float = 36.0
    wall_keyhole_entry_y: float = 22.0
    wall_keyhole_entry_diameter: float = 8.0
    wall_keyhole_neck_width: float = 4.2
    wall_keyhole_travel: float = 10.0
    # These are shallow placement marks, not adhesive pockets.  The wide flat
    # land inside each outline remains coplanar with the wall-facing plate.
    command_strip_guide_x: float = 13.0
    command_strip_guide_y: float = -12.0
    command_strip_guide_width: float = 18.0
    command_strip_guide_height: float = 46.0
    command_strip_guide_line: float = 0.8
    command_strip_guide_depth: float = 0.2
    command_strip_guide_radius: float = 3.0
    boss_od: float = 7.4
    boss_pilot: float = 2.8
    boss_web_width: float = 2.8
    # Body coordinate origin is 1.2 mm above the finished deck; the integral
    # root flange then sits 0.20 mm above the flat exterior face.
    body_origin_offset: float = 1.2
    # The enclosure top itself is the stationary radial support for the
    # integral Ø7 bird shaft.  The former Ø26 flange/stem/coupler stack is
    # intentionally absent: the SG90 spline engages the body directly.
    pivot_clearance_hole: float = 7.6
    direct_support_od: float = 14.0
    direct_support_bottom_z: float = 34.5
    direct_support_top_z: float = 38.2
    sg90_direct_output_shift: float = 3.15
    sensor_side_vent_width: float = 2.2
    sensor_side_vent_height: float = 8.0
    sensor_side_vent_spacing: float = 4.8
    sensor_side_vent_radial_depth: float = 5.5
    # The foot drive, SG90 output, bearing, and base geometric center are one
    # exact coaxial line in base coordinates.
    pivot_x: float = 0.0
    pivot_y: float = 0.0
    # Archived bird translation only (never scale): the active true-foot point
    # is 0.30 mm closer to the lower body than the prior -42.9 checkpoint and
    # lands at the base origin.
    bird_foot_local_x: float = -1.0
    bird_foot_local_y: float = -42.6
    bird_shift_x: float = 1.0
    bird_shift_y: float = 42.6
    # Generic component envelopes used only for layout communication.
    sg90_x: float = 22.7
    sg90_y: float = 12.2
    sg90_z: float = 27.0
    sg90_ears_x: float = 32.3
    sg90_overall_z: float = 30.3
    teensy_x: float = 35.56
    teensy_y: float = 17.78
    teensy_z: float = 1.57
    wire_clearance_z: float = 20.0
    # Official DFRobot SEN0678 PCB outline/thickness. Populated height and cable
    # exit remain unmeasured, so the component volume above it is a keepout.
    sensor_x: float = 32.0
    sensor_y: float = 22.0
    sensor_board_z: float = 1.6
    sensor_component_keepout_z: float = 6.0
    usb_board_x: float = 20.0
    usb_board_y: float = 10.0
    usb_board_z: float = 3.0
    usb_port_x: float = 8.8
    usb_port_y: float = 12.0
    usb_port_z: float = 6.6
    power_keepout_x: float = 20.0
    power_keepout_y: float = 14.0
    power_keepout_z: float = 10.0
    comfortable_inner_wall_margin: float = 3.0
    comfortable_vertical_margin: float = 2.0


D = Dims()
R = D.enclosure_od / 2
INNER_R = R - D.wall
DECK_Z = D.enclosure_height - D.deck
BOTTOM_R = INNER_R - D.bottom_radial_clearance
TEENSY_CENTER = (-24.16498531, 16.92050487)
TEENSY_ANGLE = 55.0
SENSOR_CENTER = (26.21, 18.35)
SENSOR_ANGLE = 125.0
SENSOR_VENT_ANGLE = math.degrees(math.atan2(SENSOR_CENTER[1], SENSOR_CENTER[0]))
USB_ANGLE = -25.0
USB_BOARD_RADIUS = 40.0
USB_PORT_RADIUS = 50.5
POWER_CENTER = (0.0, -28.0)


def at_z(z: float) -> cq.Workplane:
    return cq.Workplane("XY").workplane(offset=z)


def annulus(ro: float, ri: float, h: float, z: float = 0) -> cq.Workplane:
    return at_z(z).circle(ro).circle(ri).extrude(h)


def rounded_box(
    sx: float,
    sy: float,
    sz: float,
    *,
    center: tuple[float, float],
    z: float,
    radius: float = 0,
) -> cq.Workplane:
    box = at_z(z).center(*center).rect(sx, sy).extrude(sz)
    if radius:
        box = box.edges("|Z").fillet(radius)
    return box


def rotated_rounded_box(
    sx: float,
    sy: float,
    sz: float,
    *,
    center: tuple[float, float],
    z: float,
    angle: float,
    radius: float = 0,
) -> cq.Workplane:
    box = rounded_box(sx, sy, sz, center=center, z=z, radius=radius)
    return box.rotate((center[0], center[1], z), (center[0], center[1], z + 1), angle)


def polar(radius: float, angle_deg: float) -> tuple[float, float]:
    angle = math.radians(angle_deg)
    return radius * math.cos(angle), radius * math.sin(angle)


def offset_point(
    center: tuple[float, float], distance: float, angle_deg: float
) -> tuple[float, float]:
    dx, dy = polar(distance, angle_deg)
    return center[0] + dx, center[1] + dy


def rectangle_radial_extent(
    center: tuple[float, float], sx: float, sy: float, angle_deg: float
) -> float:
    angle = math.radians(angle_deg)
    ux = np.asarray((math.cos(angle), math.sin(angle)))
    uy = np.asarray((-math.sin(angle), math.cos(angle)))
    c = np.asarray(center)
    return max(
        float(np.linalg.norm(c + sign_x * sx / 2 * ux + sign_y * sy / 2 * uy))
        for sign_x in (-1, 1)
        for sign_y in (-1, 1)
    )


def bolt_points() -> list[tuple[float, float]]:
    r = D.bottom_bolt_circle
    if D.diagonal_posts:
        d = r / 2**.5
        return [(d,d),(-d,d),(-d,-d),(d,-d)]
    return [(r, 0.0), (0.0, r), (-r, 0.0), (0.0, -r)]


def make_direct_support_role() -> cq.Workplane:
    """Exact annular reinforcement fused into the enclosure top."""

    return (
        at_z(D.direct_support_bottom_z)
        .center(D.pivot_x, D.pivot_y)
        .circle(D.direct_support_od / 2)
        .circle(D.pivot_clearance_hole / 2)
        .extrude(D.direct_support_top_z - D.direct_support_bottom_z)
    )


def make_sensor_side_vent_cuts() -> cq.Workplane:
    """Three concealed perimeter slots; the visible circular face stays clean."""

    cuts = None
    wall_center = polar(R - D.wall / 2, SENSOR_VENT_ANGLE)
    for offset in (-D.sensor_side_vent_spacing, 0.0, D.sensor_side_vent_spacing):
        center = offset_point(wall_center, offset, SENSOR_VENT_ANGLE + 90.0)
        cut = rotated_rounded_box(
            D.sensor_side_vent_radial_depth,
            D.sensor_side_vent_width,
            D.sensor_side_vent_height,
            center=center,
            z=DECK_Z - 1.0 - D.sensor_side_vent_height,
            angle=SENSOR_VENT_ANGLE,
            radius=0.75,
        )
        cuts = cut if cuts is None else cuts.union(cut)
    assert cuts is not None
    return cuts


def air_paths():
    """Check a straight passage from outside each slot over the sensor proxy."""
    radius = math.hypot(*SENSOR_CENTER)
    outer = R + 1
    for offset in (-D.sensor_side_vent_spacing, 0, D.sensor_side_vent_spacing):
        yield rotated_rounded_box(
            outer - radius, 1.5, 0.7,
            center=offset_point(polar((outer + radius)/2, SENSOR_VENT_ANGLE),
                                offset, SENSOR_VENT_ANGLE + 90),
            z=DECK_Z - D.comfortable_vertical_margin + 0.15, angle=SENSOR_VENT_ANGLE)


def make_top() -> tuple[cq.Workplane, cq.Workplane]:
    deck = at_z(DECK_Z).circle(R).extrude(D.deck)
    wall = annulus(R, INNER_R, DECK_Z)
    ledge = annulus(INNER_R, INNER_R - 3.2, 2.0, D.bottom_insert_depth)
    top = deck.union(wall).union(ledge).union(make_direct_support_role())

    # Bosses grow from the bottom ledge through the underside of the top deck.
    for x, y in bolt_points():
        boss = (
            at_z(D.bottom_insert_depth)
            .center(x, y)
            .circle(D.boss_od / 2)
            .extrude(DECK_Z - D.bottom_insert_depth + 0.4)
        )
        top = top.union(boss)
        angle = math.degrees(math.atan2(y, x))
        web_start_radius = D.bottom_bolt_circle - D.boss_od / 2
        web_end_radius = R - 0.5
        web_length = web_end_radius - web_start_radius
        web_mid_radius = (web_start_radius + web_end_radius) / 2
        web = (
            at_z(D.bottom_insert_depth)
            .center(web_mid_radius, 0)
            .rect(web_length, D.boss_web_width)
            .extrude(DECK_Z - D.bottom_insert_depth + 0.4)
            .rotate((0, 0, 0), (0, 0, 1), angle)
        )
        top = top.union(web)

    # The exterior face is a flat disc with one centered Ø7.6 opening.  The
    # Ø14 support annulus remains buried below it; no pads or rear recess break
    # the face.
    pivot_hole = (
        at_z(D.direct_support_bottom_z - 0.5)
        .center(D.pivot_x, D.pivot_y)
        .circle(D.pivot_clearance_hole / 2)
        .extrude(D.enclosure_height + D.body_origin_offset + 1.0 - D.direct_support_bottom_z)
    )
    top = top.cut(pivot_hole).cut(make_sensor_side_vent_cuts())

    # A side opening shows the intended flush USB-C end. The exact adapter is
    # still unknown, so the opening is intentionally labeled provisional.
    usb_opening = rotated_rounded_box(
        10.8,
        15.0,
        8.0,
        center=polar(54.0, USB_ANGLE),
        z=12.0,
        angle=USB_ANGLE,
        radius=1.4,
    )
    top = top.cut(usb_opening)
    usb_cradle = make_usb_cradle()
    top = top.union(usb_cradle)

    for x, y in bolt_points():
        pilot = (
            at_z(D.bottom_insert_depth - 0.2)
            .center(x, y)
            .circle(D.boss_pilot / 2)
            .extrude(DECK_Z - D.bottom_insert_depth + 1.0)
        )
        top = top.cut(pilot)

    return top, usb_cradle


def make_bottom_fastener_cuts() -> cq.Workplane:
    cuts = None
    for x, y in bolt_points():
        through = (
            at_z(-0.1)
            .center(x, y)
            .circle(D.bottom_through_hole / 2)
            .extrude(D.bottom_thickness + 0.2)
        )
        counterbore = (
            at_z(-0.1)
            .center(x, y)
            .circle(D.bottom_counterbore / 2)
            .extrude(D.bottom_counterbore_depth + 0.1)
        )
        pair = through.union(counterbore)
        cuts = pair if cuts is None else cuts.union(pair)
    assert cuts is not None
    return cuts


def make_wall_keyhole_cuts() -> cq.Workplane:
    cuts = None
    half_spacing = D.wall_keyhole_spacing / 2
    for x in (-half_spacing, half_spacing):
        entry = (
            at_z(-0.1)
            .center(x, D.wall_keyhole_entry_y)
            .circle(D.wall_keyhole_entry_diameter / 2)
            .extrude(D.bottom_thickness + 0.2)
        )
        neck_center_y = D.wall_keyhole_entry_y + D.wall_keyhole_travel / 2
        neck = rounded_box(
            D.wall_keyhole_neck_width,
            D.wall_keyhole_travel,
            D.bottom_thickness + 0.2,
            center=(x, neck_center_y),
            z=-0.1,
            radius=D.wall_keyhole_neck_width / 2 - 0.02,
        )
        terminal = (
            at_z(-0.1)
            .center(x, D.wall_keyhole_entry_y + D.wall_keyhole_travel)
            .circle(D.wall_keyhole_neck_width / 2)
            .extrude(D.bottom_thickness + 0.2)
        )
        keyhole = entry.union(neck).union(terminal)
        cuts = keyhole if cuts is None else cuts.union(keyhole)
    assert cuts is not None
    return cuts


def make_command_strip_guide_cuts() -> cq.Workplane:
    cuts = None
    for x in (-D.command_strip_guide_x, D.command_strip_guide_x):
        outer = rounded_box(
            D.command_strip_guide_width,
            D.command_strip_guide_height,
            D.command_strip_guide_depth + 0.02,
            center=(x, D.command_strip_guide_y),
            z=-0.01,
            radius=D.command_strip_guide_radius,
        )
        inner = rounded_box(
            D.command_strip_guide_width - 2 * D.command_strip_guide_line,
            D.command_strip_guide_height - 2 * D.command_strip_guide_line,
            D.command_strip_guide_depth + 0.04,
            center=(x, D.command_strip_guide_y),
            z=-0.02,
            radius=D.command_strip_guide_radius - D.command_strip_guide_line,
        )
        outline = outer.cut(inner)
        cuts = outline if cuts is None else cuts.union(outline)
    assert cuts is not None
    return cuts


def make_bottom() -> cq.Workplane:
    bottom = (
        at_z(0)
        .circle(BOTTOM_R)
        .extrude(D.bottom_thickness)
        .faces("<Z")
        .edges()
        .chamfer(0.35)
    )
    bottom = bottom.cut(make_bottom_fastener_cuts())
    bottom = bottom.cut(make_wall_keyhole_cuts())
    bottom = bottom.cut(make_command_strip_guide_cuts())
    return bottom


def make_sg90() -> cq.Workplane:
    axis = (D.pivot_x, D.pivot_y)
    center = (axis[0] + 5.5, axis[1])
    # Raise the sourced envelope so its output enters the integral support bore
    # directly.  The body remains behind the annulus; only the Ø6 output proxy
    # occupies the Ø7.6 bore.  Exact spline and mounting geometry remain
    # provisional until the physical SG90 is measured.
    overall_bottom = (
        D.bottom_thickness
        + D.comfortable_vertical_margin
        + D.sg90_direct_output_shift
    )
    overall_top = overall_bottom + D.sg90_overall_z
    body_top = overall_bottom + D.sg90_z
    assert D.direct_support_bottom_z - body_top > 0
    body = rounded_box(
        D.sg90_x,
        D.sg90_y,
        D.sg90_z,
        center=center,
        z=overall_bottom,
        radius=1.4,
    )
    tabs = rounded_box(
        D.sg90_ears_x,
        D.sg90_y,
        2.2,
        center=center,
        z=body_top - 5.2,
        radius=1.2,
    )
    output = at_z(body_top).center(*axis).circle(3.0).extrude(overall_top - body_top)
    return body.union(tabs).union(output)


def make_teensy_and_rails() -> tuple[cq.Workplane, cq.Workplane]:
    board_bottom = 24.8
    board = rotated_rounded_box(
        D.teensy_x,
        D.teensy_y,
        D.teensy_z,
        center=TEENSY_CENTER,
        z=board_bottom,
        angle=TEENSY_ANGLE,
        radius=1.0,
    )
    rails = None
    for side in (-1, 1):
        center = offset_point(
            TEENSY_CENTER,
            side * (D.teensy_y / 2 + 1.2),
            TEENSY_ANGLE + 90.0,
        )
        rail = rotated_rounded_box(
            D.teensy_x + 2.0,
            2.2,
            5.5,
            center=center,
            z=25.4,
            angle=TEENSY_ANGLE,
            radius=0.6,
        )
        rails = rail if rails is None else rails.union(rail)
    assert rails is not None
    return board, rails


def make_wire_volume() -> cq.Workplane:
    return rotated_rounded_box(
        D.teensy_x + 2.0,
        D.teensy_y + 7.0,
        D.wire_clearance_z,
        center=TEENSY_CENTER,
        z=D.bottom_thickness + D.comfortable_vertical_margin,
        angle=TEENSY_ANGLE,
        radius=2.0,
    )


def make_sensor() -> cq.Workplane:
    carrier_top = DECK_Z - D.comfortable_vertical_margin
    sensing_z = carrier_top - D.sensor_component_keepout_z
    board_z = sensing_z - D.sensor_board_z
    board = rotated_rounded_box(
        D.sensor_x,
        D.sensor_y,
        D.sensor_board_z,
        center=SENSOR_CENTER,
        z=board_z,
        angle=SENSOR_ANGLE,
        radius=1.5,
    )
    sensing_body = rotated_rounded_box(
        16.0,
        16.0,
        D.sensor_component_keepout_z,
        center=SENSOR_CENTER,
        z=sensing_z,
        angle=SENSOR_ANGLE,
        radius=2.5,
    )
    return board.union(sensing_body)


def make_usb_adapter() -> cq.Workplane:
    board_center = polar(USB_BOARD_RADIUS, USB_ANGLE)
    port_center = polar(USB_PORT_RADIUS, USB_ANGLE)
    board = rotated_rounded_box(
        D.usb_board_x,
        D.usb_board_y,
        D.usb_board_z,
        center=board_center,
        z=14.0,
        angle=USB_ANGLE,
        radius=1.2,
    )
    port = rotated_rounded_box(
        D.usb_port_x,
        D.usb_port_y,
        D.usb_port_z,
        center=port_center,
        z=12.2,
        angle=USB_ANGLE,
        radius=1.5,
    )
    return board.union(port)


def make_usb_cradle() -> cq.Workplane:
    rail_z = 13.3
    rail_center = polar(39.5, USB_ANGLE)
    rail_a_center = offset_point(rail_center, 7.3, USB_ANGLE + 90.0)
    rail_b_center = offset_point(rail_center, -7.3, USB_ANGLE + 90.0)
    # Leave 0.6 mm nominal radial clearance to the unmeasured adapter board.
    stop_center = polar(28.4, USB_ANGLE)
    rail_a = rotated_rounded_box(21.5, 2.0, 4.4, center=rail_a_center, z=rail_z, angle=USB_ANGLE, radius=0.6)
    rail_b = rotated_rounded_box(21.5, 2.0, 4.4, center=rail_b_center, z=rail_z, angle=USB_ANGLE, radius=0.6)
    stop = rotated_rounded_box(2.0, 16.6, 4.4, center=stop_center, z=rail_z, angle=USB_ANGLE, radius=0.5)
    hanger_height = DECK_Z - (rail_z + 4.4) + 0.3
    hanger_center = polar(31.0, USB_ANGLE)
    hanger_a_center = offset_point(hanger_center, 7.3, USB_ANGLE + 90.0)
    hanger_b_center = offset_point(hanger_center, -7.3, USB_ANGLE + 90.0)
    hanger_a = rotated_rounded_box(
        3.0,
        2.0,
        hanger_height,
        center=hanger_a_center,
        z=rail_z + 4.2,
        angle=USB_ANGLE,
        radius=0.45,
    )
    hanger_b = rotated_rounded_box(
        3.0,
        2.0,
        hanger_height,
        center=hanger_b_center,
        z=rail_z + 4.2,
        angle=USB_ANGLE,
        radius=0.45,
    )
    return rail_a.union(rail_b).union(stop).union(hanger_a).union(hanger_b)


def make_power_keepout() -> cq.Workplane:
    """Reserved volume for servo supply input/distribution and wire bends."""

    return rounded_box(
        D.power_keepout_x,
        D.power_keepout_y,
        D.power_keepout_z,
        center=POWER_CENTER,
        z=D.bottom_thickness + D.comfortable_vertical_margin,
        radius=2.0,
    )


def make_screws() -> cq.Workplane:
    pieces = []
    for x, y in bolt_points():
        head = at_z(-1.5).center(x, y).circle(D.bottom_counterbore / 2 - 0.25).extrude(1.5)
        shaft = at_z(0).center(x, y).circle(1.45).extrude(9.0)
        pieces.extend([head.val(), shaft.val()])
    return cq.Workplane(obj=cq.Compound.makeCompound(pieces))


def validate(name: str, part: cq.Workplane, expected_solids: int | None = None) -> None:
    shape = part.val()
    solids = shape.Solids()
    box = shape.BoundingBox()
    print(
        f"{name}: valid={shape.isValid()} solids={len(solids)} "
        f"box=({box.xlen:.2f}, {box.ylen:.2f}, {box.zlen:.2f}) mm"
    )
    assert shape.isValid(), f"{name} is invalid"
    if expected_solids is not None:
        assert len(solids) == expected_solids, f"{name} has {len(solids)} solids"


def cq_triangles(part: cq.Workplane, tolerance: float = 0.38) -> np.ndarray:
    vertices, triangles = part.val().tessellate(tolerance)
    points = np.asarray([[v.x, v.y, v.z] for v in vertices])
    faces = np.asarray(triangles, dtype=np.int64)
    return points[faces]


def mesh_triangles(path: Path, translation: tuple[float, float, float] = (0, 0, 0)) -> np.ndarray:
    loaded = tm.load_mesh(path)
    if isinstance(loaded, tm.Scene):
        loaded = tm.util.concatenate(tuple(loaded.geometry.values()))
    triangles = np.asarray(loaded.triangles, dtype=float)
    return triangles + np.asarray(translation, dtype=float)


def face_colors(triangles: np.ndarray, color: str, opacity: float) -> np.ndarray:
    edges_a = triangles[:, 1] - triangles[:, 0]
    edges_b = triangles[:, 2] - triangles[:, 0]
    normals = np.cross(edges_a, edges_b)
    lengths = np.linalg.norm(normals, axis=1)
    lengths[lengths == 0] = 1
    normals /= lengths[:, None]
    key = np.asarray((-0.45, -0.55, 1.0), dtype=float)
    key /= np.linalg.norm(key)
    fill = np.asarray((0.85, 0.15, 0.42), dtype=float)
    fill /= np.linalg.norm(fill)
    # CadQuery tessellation can contain opposite triangle winding on otherwise
    # coplanar faces. Absolute dot products keep those faces visually uniform.
    light = 0.48 + 0.40 * np.abs(normals @ key) + 0.12 * np.abs(normals @ fill)
    rgb = np.asarray(to_rgb(color))[None, :] * light[:, None]
    rgb = np.clip(rgb, 0, 1)
    return np.column_stack([rgb, np.full(len(rgb), opacity)])


def add_triangles(ax, triangles: np.ndarray, color: str, opacity: float = 1.0) -> None:
    collection = Poly3DCollection(
        triangles,
        facecolors=face_colors(triangles, color, opacity),
        linewidths=0,
        edgecolors="none",
        zsort="average",
    )
    ax.add_collection3d(collection)


def studio_axes(*, underside: bool = False):
    fig = plt.figure(figsize=(10, 6.133), dpi=150, facecolor="#F4F2EC")
    ax = fig.add_subplot(111, projection="3d", facecolor="#F4F2EC")
    ax.set_proj_type("ortho")
    if underside:
        ax.set_xlim(-145, 72)
        ax.set_ylim(-78, 78)
        ax.set_zlim(-24, 42)
        ax.set_box_aspect((217, 156, 66))
        ax.view_init(elev=-31, azim=-52)
    else:
        ax.set_xlim(-70, 70)
        ax.set_ylim(-60, 95)
        ax.set_zlim(-3, 83)
        ax.set_box_aspect((140, 155, 86))
        ax.view_init(elev=42, azim=-49)
    ax.set_axis_off()
    fig.subplots_adjust(left=0, right=1, top=0.93, bottom=0.02)
    return fig, ax


def add_number_markers(ax, points: list[tuple[float, float, float]]) -> None:
    for number, (x, y, z) in enumerate(points, start=1):
        ax.scatter([x], [y], [z], s=22, c="#17333B", depthshade=False)
        ax.text(
            x,
            y,
            z,
            str(number),
            fontsize=8.5,
            weight="bold",
            color="#17333B",
            ha="center",
            va="center",
            zorder=100,
            bbox={"boxstyle": "circle,pad=0.22", "facecolor": "white", "alpha": 0.92, "edgecolor": "#17333B"},
        )


def add_legend(fig, items: list[str], *, x: float, y: float, line_height: float = 0.047) -> None:
    for index, item in enumerate(items, start=1):
        fig.text(
            x,
            y - (index - 1) * line_height,
            f"{index}  {item}",
            fontsize=9.6,
            color="#17333B",
            ha="left",
            va="top",
            bbox={"boxstyle": "round,pad=0.28", "facecolor": "white", "alpha": 0.86, "edgecolor": "#C8D0CE"},
        )


def render_top(
    top: cq.Workplane,
    path: Path,
) -> None:
    """Bare-face and assembled proof using the active bird geometry."""

    fig = plt.figure(figsize=(14, 7.4), dpi=150, facecolor="#F4F2EC")
    face = fig.add_subplot(1, 2, 1, projection="3d", facecolor="#F4F2EC")
    face.set_proj_type("ortho")
    face.set_xlim(-56, 56)
    face.set_ylim(-56, 56)
    face.set_zlim(36, 41)
    face.set_box_aspect((112, 112, 5))
    face.view_init(elev=90, azim=-90)
    face.set_axis_off()
    add_triangles(face, cq_triangles(top), "#BFC0BC")
    face.set_title("BARE VISIBLE FACE", fontsize=12, weight="bold", color="#17333B")
    face.text2D(
        0.5,
        0.02,
        f"flat Ø{D.enclosure_od:.0f} face · one centered Ø{D.pivot_clearance_hole:.1f} opening",
        transform=face.transAxes,
        ha="center",
        fontsize=9,
        color="#52646A",
    )

    assembled = fig.add_subplot(1, 2, 2, projection="3d", facecolor="#F4F2EC")
    assembled.set_proj_type("ortho")
    assembled.set_xlim(-58, 58)
    assembled.set_ylim(-58, 89)
    assembled.set_zlim(30, 62)
    assembled.set_box_aspect((116, 147, 32))
    assembled.view_init(elev=90, azim=-90)
    assembled.set_axis_off()
    add_triangles(assembled, cq_triangles(top), "#BFC0BC")
    bird_offset = (0.0, 0.0, D.enclosure_height + D.body_origin_offset)
    body = mesh_triangles(OUT / "foot-pivot-integral-body-drive.stl", bird_offset)
    wing = mesh_triangles(OUT / "foot-pivot-free-wing.stl", bird_offset)
    add_triangles(assembled, body, "#A3A4A1")
    add_triangles(assembled, wing, "#777B7C")
    assembled.set_title("ASSEMBLED AT TRUE HEIGHT", fontsize=12, weight="bold", color="#17333B")
    assembled.text2D(
        0.5,
        0.02,
        "active one-piece body/peg + separate free wing · no lifted reference bird",
        transform=assembled.transAxes,
        ha="center",
        fontsize=9,
        color="#52646A",
    )

    fig.text(0.025, 0.955, "CLEAN CIRCULAR BASE FACE", fontsize=20, weight="bold", color="#17333B")
    fig.text(
        0.025,
        0.916,
        "The visible face is now uninterrupted except for the centered drive opening; reinforcement and airflow features stay concealed.",
        fontsize=10.5,
        color="#52646A",
    )
    fig.text(0.975, 0.955, "PROVISIONAL — NOT FOR PRINT", fontsize=11, color="#A13C32", ha="right")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.86, bottom=0.07, wspace=0.02)
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def render_top_section(
    top: cq.Workplane,
    sensor: cq.Workplane,
    path: Path,
) -> None:
    """Show the buried support/gap and the relocated perimeter airflow cuts."""

    body = cq.importers.importStep(str(OUT / "foot-pivot-integral-body-drive.step"))
    body = body.translate((0.0, 0.0, D.enclosure_height + D.body_origin_offset))
    clip = (
        cq.Workplane("XY")
        .box(130.0, 70.0, 110.0, centered=(True, False, True))
        .translate((0.0, 0.0, 20.0))
    )
    top_half = top.intersect(clip)
    body_half = body.intersect(clip)
    render_flush_and_air(top, body, sensor)

    fig = plt.figure(figsize=(14, 7.4), dpi=150, facecolor="#F4F2EC")
    axial = fig.add_subplot(1, 2, 1, projection="3d", facecolor="#F4F2EC")
    axial.set_proj_type("ortho")
    axial.set_xlim(-18, 18)
    axial.set_ylim(0, 32)
    axial.set_zlim(32, 48)
    axial.set_box_aspect((36, 32, 16))
    axial.view_init(elev=0, azim=-90)
    axial.set_axis_off()
    add_triangles(axial, cq_triangles(top_half), "#BFC0BC")
    add_triangles(axial, cq_triangles(body_half), "#858987")
    axial.plot([0, 0], [0, 0], [33, 47], color="#55595C", linestyle="--", linewidth=1.1)
    axial.set_title("CENTER AXIAL SECTION", fontsize=12, weight="bold", color="#17333B")
    axial.text2D(
        0.5,
        0.02,
        f"buried Ø{D.direct_support_od:.0f}/Ø{D.pivot_clearance_hole:.1f} support · 0.20 mm flange/deck gap",
        transform=axial.transAxes,
        ha="center",
        fontsize=9,
        color="#52646A",
    )

    airflow = fig.add_subplot(1, 2, 2, projection="3d", facecolor="#F4F2EC")
    airflow.set_proj_type("ortho")
    airflow.set_xlim(-58, 58)
    airflow.set_ylim(-58, 58)
    airflow.set_zlim(20, 42)
    airflow.set_box_aspect((116, 116, 22))
    airflow.view_init(elev=20, azim=SENSOR_VENT_ANGLE - 180.0)
    airflow.set_axis_off()
    add_triangles(airflow, cq_triangles(top), "#C7C8C4", 0.28)
    add_triangles(airflow, cq_triangles(sensor), "#777B7C", 0.85)
    add_triangles(airflow, cq_triangles(make_sensor_side_vent_cuts()), "#4F5355", 0.95)
    airflow.set_title("CONCEALED PERIMETER AIRFLOW", fontsize=12, weight="bold", color="#17333B")
    airflow.text2D(
        0.5,
        0.02,
        f"three {D.sensor_side_vent_width:.1f} × {D.sensor_side_vent_height:.0f} mm wall slots · top face remains uncut",
        transform=airflow.transAxes,
        ha="center",
        fontsize=9,
        color="#52646A",
    )

    fig.text(0.025, 0.955, "CLEAN FACE / HIDDEN FUNCTION", fontsize=20, weight="bold", color="#17333B")
    fig.text(
        0.025,
        0.916,
        "The bearing support and sensor airflow path remain functional without pads, a rear recess, or top-face vents.",
        fontsize=10.5,
        color="#52646A",
    )
    fig.text(0.975, 0.955, "PROVISIONAL — NOT FOR PRINT", fontsize=11, color="#A13C32", ha="right")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.86, bottom=0.07, wspace=0.02)
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def render_flush_and_air(top, body, sensor):
    """Plot only the planar cut faces, so the passage remains visible."""
    from matplotlib.collections import PolyCollection
    fig, (leg, air) = plt.subplots(1, 2, figsize=(13, 5), facecolor="#faf9f5")
    clip = cq.Workplane("XY").box(140, 80, 100, centered=(True, False, False))
    def section(ax, part, angle, color):
        half = part.rotate((0,0,0), (0,0,1), -angle).intersect(clip)
        tri = cq_triangles(half, 0.025)
        faces = tri[np.max(np.abs(tri[:,:,1]), axis=1) < 1e-6]
        assert len(faces)
        ax.add_collection(PolyCollection(faces[:,:,[0,2]], facecolor=color, edgecolor=color, linewidth=.15))
    for ax in (leg, air):
        ax.set_aspect("equal")
        ax.axis("off")
    section(leg, body, math.degrees(math.atan2(7.5,5.5)), "#bd832c")
    section(leg, top, 0, "#526876")
    leg.set(xlim=(-7,10), ylim=(34,45.5))
    leg.axhline(43, color="#20746c", ls="--")
    leg.text(-6.8,43.45,"Flush with leg", color="#175e58", weight="bold")
    leg.set_title("Perch   /   0 mm projection", loc="left", weight="bold")
    section(air, top, SENSOR_VENT_ANGLE, "#526876")
    section(air, sensor, SENSOR_VENT_ANGLE, "#bd832c")
    section(air, list(air_paths())[1], SENSOR_VENT_ANGLE, "#63c6bb")
    air.set(xlim=(20,59), ylim=(20,44))
    air.text(32,31,"Sensor envelope",ha="center",fontsize=9)
    air.text(55.5,30,"Room\nair",ha="center")
    air.annotate("", (32,35.5), (56,35.5), arrowprops=dict(arrowstyle="->",color="#125b55",lw=2))
    air.text(21,41,"2 mm above the modeled sensor face",color="#175e58")
    air.set_title("CO₂ access   /   middle side slot", loc="left", weight="bold")
    fig.text(.05,.045,"CAD sections  •  Three 2.2 × 8 mm slots  •  Sensor height and membrane location remain provisional")
    fig.tight_layout(rect=(.035,.1,.98,.96))
    fig.savefig(OUT / "flush-perch-sensor-air.png", dpi=115)
    plt.close(fig)


def render_underside(
    top: cq.Workplane,
    bottom: cq.Workplane,
    keyhole_cuts: cq.Workplane,
    strip_guide_cuts: cq.Workplane,
    sg90: cq.Workplane,
    teensy: cq.Workplane,
    rails: cq.Workplane,
    wire_volume: cq.Workplane,
    sensor: cq.Workplane,
    usb: cq.Workplane,
    usb_cradle: cq.Workplane,
    power_keepout: cq.Workplane,
    direct_support: cq.Workplane,
    screws: cq.Workplane,
    path: Path,
) -> None:
    fig, ax = studio_axes(underside=True)
    add_triangles(ax, cq_triangles(top), "#D6D6CC", 0.15)
    plate_offset = np.asarray((-76.0, -8.0, -13.0))
    add_triangles(ax, cq_triangles(bottom) + plate_offset, "#65747B", 0.92)
    add_triangles(ax, cq_triangles(screws) + plate_offset, "#62676B")
    # Overlay the exact subtraction volumes at the wall-facing surface so the
    # two alternative mounting systems remain legible in the exploded render.
    add_triangles(ax, cq_triangles(keyhole_cuts) + plate_offset, "#D95F42", 0.96)
    add_triangles(ax, cq_triangles(strip_guide_cuts) + plate_offset, "#F2B134", 0.96)
    add_triangles(ax, cq_triangles(sg90), "#267EA5")
    add_triangles(ax, cq_triangles(teensy), "#347D5B")
    add_triangles(ax, cq_triangles(rails), "#E98D37")
    add_triangles(ax, cq_triangles(wire_volume), "#59B8C4", 0.18)
    add_triangles(ax, cq_triangles(sensor), "#B45B9D")
    add_triangles(ax, cq_triangles(usb), "#7954A4")
    add_triangles(ax, cq_triangles(usb_cradle), "#E98D37")
    add_triangles(ax, cq_triangles(power_keepout), "#CE3F68", 0.28)
    # Role overlay; the colored annulus is part of the top, not a loose mount.
    add_triangles(ax, cq_triangles(direct_support), "#C85E49")

    add_number_markers(
        ax,
        [
            (D.pivot_x, D.pivot_y, 19.0),
            (*TEENSY_CENTER, 26.2),
            (*TEENSY_CENTER, 13.0),
            (*SENSOR_CENTER, 33.0),
            (*polar(USB_PORT_RADIUS, USB_ANGLE), 15.5),
            (*POWER_CENTER, 9.2),
            tuple(
                np.asarray(
                    (
                        -D.wall_keyhole_spacing / 2,
                        D.wall_keyhole_entry_y + D.wall_keyhole_travel / 2,
                        -0.05,
                    )
                )
                + plate_offset
            ),
            tuple(
                np.asarray((D.command_strip_guide_x, D.command_strip_guide_y, -0.05))
                + plate_offset
            ),
            tuple(np.asarray((*bolt_points()[3], -0.05)) + plate_offset),
            (D.pivot_x, D.pivot_y, DECK_Z - 0.8),
        ],
    )
    add_legend(
        fig,
        [
            "Sourced SG90 full envelope; output axis exactly at circular-base center*",
            "Rotated Teensy 4.0 board in provisional removable edge rails*",
            "20 mm Dupont/header connector + bend/routing keepout*",
            "SEN0678 32 × 22 mm PCB; populated height/cable keepout provisional*",
            "USB-C end flush to side opening with glue cradle*",
            "Separate 20 × 14 × 10 mm servo-power input/distribution keepout*",
            "Two drywall-screw keyholes: Ø8 entry / 4.2 mm neck, 36 mm apart*",
            "Two 18 × 46 mm command-strip placement outlines; 0.2 mm deep*",
            "Four Ø3.4 pass-throughs; mating thread-forming pilots are Ø2.8 mm*",
            (
                f"Integral Ø{D.direct_support_od:.0f}/Ø{D.pivot_clearance_hole:.1f} "
                "shaft support; direct SG90/body axis remains at (0, 0)*"
            ),
        ],
        x=0.025,
        y=0.87,
        line_height=0.043,
    )
    fig.text(0.025, 0.96, f"UNDERSIDE / COMPACT Ø{D.enclosure_od:.0f} × {D.enclosure_height:.0f} mm", fontsize=18, weight="bold", color="#17333B")
    fig.text(0.975, 0.912, "* PROVISIONAL ENVELOPES — VERIFY HARDWARE", fontsize=11, color="#A13C32", ha="right")
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def contact_sheet(top_path: Path, underside_path: Path, out_path: Path) -> None:
    a = Image.open(top_path).convert("RGB")
    b = Image.open(underside_path).convert("RGB")
    width = 1500
    if a.width != width:
        a = a.resize((width, round(a.height * width / a.width)), Image.Resampling.LANCZOS)
    if b.width != width:
        b = b.resize((width, round(b.height * width / b.width)), Image.Resampling.LANCZOS)
    margin = 22
    header = 92
    footer = 54
    sheet = Image.new("RGB", (width, a.height + b.height + header + footer + margin), "#FFFFFF")
    sheet.paste(a, (0, header))
    sheet.paste(b, (0, header + a.height + margin))
    draw = ImageDraw.Draw(sheet)
    font_path = Path("C:/Windows/Fonts/segoeui.ttf")
    bold_path = Path("C:/Windows/Fonts/segoeuib.ttf")
    title_font = ImageFont.truetype(str(bold_path), 34) if bold_path.exists() else ImageFont.load_default()
    note_font = ImageFont.truetype(str(font_path), 18) if font_path.exists() else ImageFont.load_default()
    draw.text((28, 18), "CANARY COMPACT CIRCULAR ENCLOSURE — QUICK CONCEPT", fill="#17333B", font=title_font)
    draw.text(
        (30, 60),
        f"Ø{D.enclosure_od:.0f} × {D.enclosure_height:.0f} mm study; exact center-foot drive, unscaled 80 mm bird, intentional overhang.",
        fill="#53666C",
        font=note_font,
    )
    draw.text(
        (30, sheet.height - 39),
        "Electronics, supply interface, fasteners, populated sensor envelope, tolerances, and clearances remain provisional.",
        fill="#53666C",
        font=note_font,
    )
    sheet.save(out_path)


def footprint_corners(
    center: tuple[float, float], sx: float, sy: float, angle_deg: float
) -> np.ndarray:
    """Return plan-view corners for a rotated rectangular keepout."""

    angle = math.radians(angle_deg)
    ux = np.asarray((math.cos(angle), math.sin(angle)))
    uy = np.asarray((-math.sin(angle), math.cos(angle)))
    origin = np.asarray(center, dtype=float)
    return np.asarray(
        [
            origin + sign_x * sx / 2 * ux + sign_y * sy / 2 * uy
            for sign_x, sign_y in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ]
    )


def render_diameter_comparison(path: Path) -> None:
    """Show the geometry-derived Ø110-to-Ø105 plan-view repack."""

    previous = {
        "diameter": 110.0,
        "teensy_center": (-26.21, 18.35),
        "sensor_center": (26.21, 18.35),
        "bolt_radius": 44.0,
        "boss_od": 9.0,
        "subtitle": "previous layout",
    }
    current = {
        "diameter": D.enclosure_od,
        "teensy_center": TEENSY_CENTER,
        "sensor_center": SENSOR_CENTER,
        "bolt_radius": D.bottom_bolt_circle,
        "boss_od": D.boss_od,
        "subtitle": "repacked layout",
    }
    colors = {
        "Teensy + wires": "#2A8C70",
        "SEN0678": "#B45B9D",
        "SG90": "#267EA5",
        "servo power": "#CE3F68",
        "USB board": "#7954A4",
        "bosses": "#E98D37",
    }

    fig, axes = plt.subplots(1, 2, figsize=(12, 6.4), dpi=150, facecolor="#F4F2EC")
    for ax, layout in zip(axes, (previous, current), strict=True):
        diameter = float(layout["diameter"])
        radius = diameter / 2
        inner_radius = radius - D.wall
        ax.set_facecolor("#F4F2EC")
        ax.add_patch(Circle((0, 0), radius, facecolor="#D6D6CC", edgecolor="#52646A", linewidth=1.8, alpha=0.55))
        ax.add_patch(Circle((0, 0), inner_radius, facecolor="#F4F2EC", edgecolor="#8B999C", linewidth=1.0, linestyle="--"))

        footprints = (
            ("Teensy + wires", layout["teensy_center"], D.teensy_x + 2.0, D.teensy_y + 7.0, TEENSY_ANGLE),
            ("SEN0678", layout["sensor_center"], D.sensor_x, D.sensor_y, SENSOR_ANGLE),
            ("SG90", (D.pivot_x + 5.5, D.pivot_y), D.sg90_ears_x, D.sg90_y, 0.0),
            ("servo power", POWER_CENTER, D.power_keepout_x, D.power_keepout_y, 0.0),
            ("USB board", polar(USB_BOARD_RADIUS, USB_ANGLE), D.usb_board_x, D.usb_board_y, USB_ANGLE),
        )
        for name, center, sx, sy, angle in footprints:
            ax.add_patch(
                Polygon(
                    footprint_corners(center, sx, sy, angle),
                    closed=True,
                    facecolor=colors[name],
                    edgecolor="none",
                    alpha=0.74,
                    label=name,
                )
            )
        for x, y in (
            (layout["bolt_radius"], 0.0),
            (0.0, layout["bolt_radius"]),
            (-layout["bolt_radius"], 0.0),
            (0.0, -layout["bolt_radius"]),
        ):
            ax.add_patch(
                Circle(
                    (x, y),
                    layout["boss_od"] / 2,
                    facecolor=colors["bosses"],
                    edgecolor="none",
                    alpha=0.80,
                )
            )
        ax.plot([0], [0], marker="+", markersize=10, markeredgewidth=2, color="#B82457")
        ax.set_xlim(-59, 59)
        ax.set_ylim(-59, 59)
        ax.set_aspect("equal", adjustable="box")
        ax.axis("off")
        ax.set_title(
            f"Ø{diameter:.0f} × {D.enclosure_height:.0f} mm\n{layout['subtitle']}",
            fontsize=17,
            weight="bold",
            color="#17333B",
        )

    fig.suptitle("ENCLOSURE DIAMETER REPACK — SAME COMPONENT ENVELOPES", fontsize=20, weight="bold", color="#17333B", y=0.98)
    fig.legend(
        handles=[Patch(facecolor=color, edgecolor="none", label=name) for name, color in colors.items()],
        loc="lower center",
        bbox_to_anchor=(0.5, 0.075),
        ncol=6,
        frameon=False,
        fontsize=8.5,
    )
    fig.text(
        0.5,
        0.040,
        "Ø105 preserves: bosses 3.00 mm, Teensy/wire 3.29 mm, SEN0678 3.32 mm inner-wall margins*",
        ha="center",
        fontsize=11,
        color="#17333B",
    )
    fig.text(0.5, 0.014, "* Provisional packaging envelopes; verify physical hardware and assembly access", ha="center", fontsize=9.5, color="#A13C32")
    fig.tight_layout(rect=(0.01, 0.11, 0.99, 0.93))
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def box_text(part: cq.Workplane) -> str:
    box = part.val().BoundingBox()
    return f"{box.xlen:.2f} × {box.ylen:.2f} × {box.zlen:.2f} mm"


def overlap_volume(a: cq.Workplane, b: cq.Workplane) -> float:
    return float(a.val().intersect(b.val()).Volume())


def write_validation_report(
    *,
    top: cq.Workplane,
    bottom: cq.Workplane,
    bottom_fastener_cuts: cq.Workplane,
    keyhole_cuts: cq.Workplane,
    strip_guide_cuts: cq.Workplane,
    sg90: cq.Workplane,
    teensy: cq.Workplane,
    rails: cq.Workplane,
    wire_volume: cq.Workplane,
    sensor: cq.Workplane,
    usb: cq.Workplane,
    usb_cradle: cq.Workplane,
    power_keepout: cq.Workplane,
    direct_support: cq.Workplane,
    top_stl: Path,
    bottom_stl: Path,
    step_path: Path,
    expected_step_solids: int,
    report_path: Path,
) -> None:
    top_mesh = tm.load_mesh(top_stl)
    bottom_mesh = tm.load_mesh(bottom_stl)
    step_shape = cq.importers.importStep(str(step_path)).val()
    bird_mesh = tm.load_mesh(ROOT / "work" / "folded.stl")
    if isinstance(bird_mesh, tm.Scene):
        bird_mesh = tm.util.concatenate(tuple(bird_mesh.geometry.values()))
    top_box = top.val().BoundingBox()
    skin_height = 0.08
    skin_z = D.enclosure_height - skin_height
    expected_visible_skin = (
        at_z(skin_z)
        .circle(R)
        .circle(D.pivot_clearance_hole / 2)
        .extrude(skin_height)
    )
    actual_visible_skin = top.intersect(
        at_z(skin_z).circle(R + 0.5).extrude(skin_height)
    )
    visible_skin_missing = expected_visible_skin.cut(actual_visible_skin).val().Volume()
    visible_skin_extra = actual_visible_skin.cut(expected_visible_skin).val().Volume()
    side_vent_cuts = make_sensor_side_vent_cuts()
    uncut_wall = annulus(R, INNER_R, DECK_Z)
    side_vent_wall_volume = overlap_volume(uncut_wall, side_vent_cuts)
    side_vent_refill = overlap_volume(top, side_vent_cuts)
    obstacles = (top, bottom, sensor, sg90, teensy, rails, wire_volume, usb, usb_cradle, power_keepout)
    blocked = [sum(overlap_volume(item, path) for item in obstacles) for path in air_paths()]
    assert len(blocked) == 3 and max(blocked) < 1e-7, blocked
    wire_box = wire_volume.val().BoundingBox()
    teensy_box = teensy.val().BoundingBox()
    sg90_box = sg90.val().BoundingBox()
    sensor_box = sensor.val().BoundingBox()
    power_box = power_keepout.val().BoundingBox()
    bottom_clearance = wire_box.zmin - D.bottom_thickness
    board_gap = teensy_box.zmin - wire_box.zmax
    sg90_bottom_gap = sg90_box.zmin - D.bottom_thickness
    sg90_overall_bottom = (
        D.bottom_thickness
        + D.comfortable_vertical_margin
        + D.sg90_direct_output_shift
    )
    sg90_body_top = sg90_overall_bottom + D.sg90_z
    sg90_output_top = sg90_overall_bottom + D.sg90_overall_z
    sg90_body_to_support_gap = D.direct_support_bottom_z - sg90_body_top
    sg90_output_bore_engagement = (
        min(sg90_output_top, D.direct_support_top_z)
        - max(sg90_body_top, D.direct_support_bottom_z)
    )
    sg90_output_radial_clearance = (D.pivot_clearance_hole - 6.0) / 2
    sensor_deck_gap = DECK_Z - sensor_box.zmax
    power_bottom_gap = power_box.zmin - D.bottom_thickness
    power_deck_gap = DECK_Z - power_box.zmax
    counterbore_roof = D.bottom_thickness - D.bottom_counterbore_depth
    strip_guide_roof = D.bottom_thickness - D.command_strip_guide_depth
    strip_flat_width = D.command_strip_guide_width - 2 * D.command_strip_guide_line
    strip_flat_height = D.command_strip_guide_height - 2 * D.command_strip_guide_line
    wire_radial_extent = rectangle_radial_extent(
        TEENSY_CENTER,
        D.teensy_x + 2.0,
        D.teensy_y + 7.0,
        TEENSY_ANGLE,
    )
    sensor_radial_extent = rectangle_radial_extent(
        SENSOR_CENTER,
        D.sensor_x,
        D.sensor_y,
        SENSOR_ANGLE,
    )
    power_radial_extent = rectangle_radial_extent(
        POWER_CENTER,
        D.power_keepout_x,
        D.power_keepout_y,
        0.0,
    )
    sg90_radial_extent = rectangle_radial_extent(
        (D.pivot_x + 5.5, D.pivot_y),
        D.sg90_ears_x,
        D.sg90_y,
        0.0,
    )
    boss_radial_extent = D.bottom_bolt_circle + D.boss_od / 2
    usb_board_radial_extent = rectangle_radial_extent(
        polar(USB_BOARD_RADIUS, USB_ANGLE),
        D.usb_board_x,
        D.usb_board_y,
        USB_ANGLE,
    )
    radial_extents = {
        "Teensy + 20 mm Dupont/bend envelope": wire_radial_extent,
        "SEN0678 PCB outline": sensor_radial_extent,
        "servo-power input/distribution keepout": power_radial_extent,
        "SG90 full-width ear envelope": sg90_radial_extent,
        "four enclosure bosses": boss_radial_extent,
    }
    radial_margins = {
        name: INNER_R - extent for name, extent in radial_extents.items()
    }
    controlling_extent = max(radial_extents.values())
    minimum_comfortable_od = 2 * (
        controlling_extent + D.wall + D.comfortable_inner_wall_margin
    )
    bird_extents = np.asarray(bird_mesh.extents, dtype=float)
    bird_vertices = np.asarray(bird_mesh.vertices, dtype=float) + np.asarray(
        (D.bird_shift_x, D.bird_shift_y, 0.0)
    )
    bird_radial_extent = float(
        np.max(np.hypot(bird_vertices[:, 0], bird_vertices[:, 1]))
    )
    bird_overhang = bird_radial_extent - R
    prior_bird_vertices = np.asarray(bird_mesh.vertices, dtype=float) + np.asarray(
        (1.0, 28.5, 0.0)
    )
    prior_bird_radial_extent = float(
        np.max(np.hypot(prior_bird_vertices[:, 0], prior_bird_vertices[:, 1]))
    )
    overhang_increase = bird_radial_extent - prior_bird_radial_extent
    translated_foot = (
        D.bird_foot_local_x + D.bird_shift_x,
        D.bird_foot_local_y + D.bird_shift_y,
    )
    keyhole_edge_margin = BOTTOM_R - math.hypot(
        D.wall_keyhole_spacing / 2,
        D.wall_keyhole_entry_y
        + D.wall_keyhole_travel
        + D.wall_keyhole_neck_width / 2,
    )
    strip_edge_margin = BOTTOM_R - math.hypot(
        D.command_strip_guide_x + D.command_strip_guide_width / 2,
        abs(D.command_strip_guide_y) + D.command_strip_guide_height / 2,
    )
    keyhole_to_fastener_overlap = overlap_volume(keyhole_cuts, bottom_fastener_cuts)
    strip_to_fastener_overlap = overlap_volume(strip_guide_cuts, bottom_fastener_cuts)
    keyhole_to_strip_overlap = overlap_volume(keyhole_cuts, strip_guide_cuts)
    assert keyhole_to_fastener_overlap < 1e-7
    assert strip_to_fastener_overlap < 1e-7
    assert keyhole_to_strip_overlap < 1e-7
    assert strip_guide_roof >= 1.5
    assert keyhole_edge_margin >= 5.0
    assert strip_edge_margin >= 5.0
    assert all(
        margin >= D.comfortable_inner_wall_margin
        for margin in radial_margins.values()
    ), radial_margins
    assert D.enclosure_od >= minimum_comfortable_od
    assert D.enclosure_od - minimum_comfortable_od < 2.0
    geometry_tolerance = 0.01
    assert sg90_bottom_gap >= D.comfortable_vertical_margin - geometry_tolerance, (
        sg90_box.zmin,
        D.bottom_thickness,
        sg90_bottom_gap,
    )
    assert sg90_body_to_support_gap > 0
    assert sg90_output_bore_engagement > 0
    assert sg90_output_radial_clearance > 0
    assert bottom_clearance >= D.comfortable_vertical_margin - geometry_tolerance
    assert sensor_deck_gap >= D.comfortable_vertical_margin - geometry_tolerance
    assert power_bottom_gap >= D.comfortable_vertical_margin - geometry_tolerance
    assert translated_foot == (D.pivot_x, D.pivot_y) == (0.0, 0.0)
    # OCCT may reuse the coarse render tessellation when reporting a later
    # bounding box; the exact thin-slice equality below is the authoritative
    # face check.  Keep the mesh-aware bbox within 0.1 mm of nominal.
    assert abs(top_box.zmax - D.enclosure_height) < 0.1, top_box.zmax
    assert visible_skin_missing < 1e-6, visible_skin_missing
    assert visible_skin_extra < 1e-6, visible_skin_extra
    assert side_vent_wall_volume > 0, side_vent_wall_volume
    assert side_vent_refill < 1e-7, side_vent_refill
    assert 79.99 <= bird_extents[1] <= 80.01
    assert bird_overhang > 0
    overlaps = {
        "top shell ↔ bottom insert": overlap_volume(top, bottom),
        "top shell ↔ SG90 placeholder": overlap_volume(top, sg90),
        "bottom insert ↔ SG90 placeholder": overlap_volume(bottom, sg90),
        "top shell ↔ Teensy placeholder": overlap_volume(top, teensy),
        "bottom insert ↔ wire keepout": overlap_volume(bottom, wire_volume),
        "top shell ↔ wire keepout": overlap_volume(top, wire_volume),
        "top shell ↔ SEN0678 carrier placeholder": overlap_volume(top, sensor),
        "top shell ↔ USB adapter placeholder": overlap_volume(top, usb),
        "USB cradle ↔ USB adapter placeholder": overlap_volume(usb_cradle, usb),
        "top shell ↔ servo-power keepout": overlap_volume(top, power_keepout),
        "bottom insert ↔ servo-power keepout": overlap_volume(bottom, power_keepout),
        "SG90 placeholder ↔ Teensy placeholder": overlap_volume(sg90, teensy),
        "SG90 placeholder ↔ SEN0678 carrier placeholder": overlap_volume(sg90, sensor),
        "SG90 placeholder ↔ wire keepout": overlap_volume(sg90, wire_volume),
        "SG90 placeholder ↔ USB adapter placeholder": overlap_volume(sg90, usb),
        "SG90 placeholder ↔ servo-power keepout": overlap_volume(sg90, power_keepout),
        "Teensy placeholder ↔ SEN0678 carrier placeholder": overlap_volume(teensy, sensor),
        "wire keepout ↔ SEN0678 carrier placeholder": overlap_volume(wire_volume, sensor),
        "wire keepout ↔ USB adapter placeholder": overlap_volume(wire_volume, usb),
        "wire keepout ↔ servo-power keepout": overlap_volume(wire_volume, power_keepout),
        "SEN0678 carrier placeholder ↔ USB adapter placeholder": overlap_volume(sensor, usb),
        "SEN0678 carrier placeholder ↔ servo-power keepout": overlap_volume(sensor, power_keepout),
        "USB adapter placeholder ↔ servo-power keepout": overlap_volume(usb, power_keepout),
    }
    intended_contacts = {
        "top shell ↔ printed USB cradle/hangers": overlap_volume(top, usb_cradle),
        "top shell ↔ integral direct-shaft support role": overlap_volume(top, direct_support),
    }
    assert all(volume < 1e-7 for volume in overlaps.values()), overlaps
    assert all(volume > 0 for volume in intended_contacts.values()), intended_contacts

    if len(step_shape.Solids()) != expected_step_solids:
        raise AssertionError(
            ("assembly STEP solid count", len(step_shape.Solids()), expected_step_solids)
        )

    lines = [
        "CANARY ENCLOSURE CONCEPT VALIDATION",
        "====================================",
        "",
        "Status: geometry-derived provisional concept; not approved for print.",
        "Generator: work/enclosure_concept.py",
        "",
        "SOLID / EXPORT CHECKS",
        f"- Top CadQuery shape: valid={top.val().isValid()}, solids={len(top.val().Solids())}",
        (
            "- Top STL: "
            f"watertight={top_mesh.is_watertight}, volume={top_mesh.is_volume}, "
            f"bodies={top_mesh.body_count}, euler={top_mesh.euler_number}"
        ),
        f"- Bottom CadQuery shape: valid={bottom.val().isValid()}, solids={len(bottom.val().Solids())}",
        (
            "- Bottom STL: "
            f"watertight={bottom_mesh.is_watertight}, volume={bottom_mesh.is_volume}, "
            f"bodies={bottom_mesh.body_count}, euler={bottom_mesh.euler_number}"
        ),
        (
            "- Assembly STEP re-import: "
            f"valid={step_shape.isValid()}, solids={len(step_shape.Solids())}"
        ),
        "",
        "PLACEHOLDER-ENVELOPE ZERO-OVERLAP CHECKS",
        *[f"- {name}: {volume:.6f} mm³" for name, volume in overlaps.items()],
        "- Result: no unintended overlap among the checked placeholder envelopes.",
        "",
        "INTENDED PRINTED CONTACTS",
        *[f"- {name}: {volume:.6f} mm³" for name, volume in intended_contacts.items()],
        "- The USB adapter itself remains clear; only its printed cradle/hangers are fused to the top shell.",
        "- The Ø14/Ø7.6 direct-shaft support role is fused into the top shell; it is not a separate mount.",
        "",
        "- Zero overlap does not validate real-part fit, connectors, horn motion, wiring, tolerances, or assembly access.",
        "",
        "PROVISIONAL ENCLOSURE / INTERFACE DIMENSIONS",
        f"- Top shell nominal OD × body height: {D.enclosure_od:.2f} × {D.enclosure_height:.2f} mm",
        (
            "- Controlling calculated OD for the stated 3.00 mm inner-wall margin: "
            f"{minimum_comfortable_od:.2f} mm; selected first practical rounded size: "
            f"Ø{D.enclosure_od:.0f} mm"
        ),
        f"- Inner wall radius: {INNER_R:.2f} mm",
        *[
            f"- {name} radial extent / inner-wall margin: "
            f"{radial_extents[name]:.2f} / {radial_margins[name]:.2f} mm"
            for name in radial_extents
        ],
        (
            "- Flush USB-adapter board radial extent / inner-wall margin: "
            f"{usb_board_radial_extent:.2f} / {INNER_R - usb_board_radial_extent:.2f} mm "
            "(intentional wall-interface exception)"
        ),
        f"- Top shell bounding box: {box_text(top)}",
        f"- Visible face top z: {top_box.zmax:.3f} mm (flat nominal z={D.enclosure_height:.3f} mm)",
        f"- Visible-face proof slice missing/extra material: {visible_skin_missing:.6f} / {visible_skin_extra:.6f} mm³",
        f"- Visible circular face has exactly one opening: centered Ø{D.pivot_clearance_hole:.2f} mm drive bore.",
        f"- Wall / top deck: {D.wall:.2f} / {D.deck:.2f} mm",
        f"- Bottom insert bounding box: {box_text(bottom)}",
        f"- Bottom radial clearance: {D.bottom_radial_clearance:.2f} mm/side",
        (
            f"- Four bottom pass-through holes / counterbores: "
            f"Ø{D.bottom_through_hole:.2f} / Ø{D.bottom_counterbore:.2f} mm"
        ),
        f"- Counterbore depth: {D.bottom_counterbore_depth:.2f} mm",
        f"- Counterbore roof: {counterbore_roof:.2f} mm",
        (
            f"- Four undersized top-boss thread pilots: Ø{D.boss_pilot:.2f} mm "
            f"at {D.bottom_bolt_circle:.2f} mm center radius / "
            f"Ø{2 * D.bottom_bolt_circle:.2f} mm pitch circle"
        ),
        "- Fastener rule: receiving/thread-forming pilots are undersized; pass-through holes are oversized.",
        "- The Ø2.8/Ø3.4 values remain provisional until printed with the selected screw and process.",
        (
            f"- Two wall keyholes: Ø{D.wall_keyhole_entry_diameter:.2f} mm entry, "
            f"{D.wall_keyhole_neck_width:.2f} mm neck × {D.wall_keyhole_travel:.2f} mm travel, "
            f"{D.wall_keyhole_spacing:.2f} mm center spacing"
        ),
        f"- Keyhole-to-plate-edge minimum margin: {keyhole_edge_margin:.2f} mm",
        (
            f"- Two command-strip guide outlines: {D.command_strip_guide_width:.2f} × "
            f"{D.command_strip_guide_height:.2f} mm, {D.command_strip_guide_line:.2f} mm line, "
            f"{D.command_strip_guide_depth:.2f} mm deep"
        ),
        (
            f"- Flat adhesive land inside each outline: {strip_flat_width:.2f} × "
            f"{strip_flat_height:.2f} mm; guide roof: {strip_guide_roof:.2f} mm"
        ),
        f"- Strip-guide-to-plate-edge minimum margin: {strip_edge_margin:.2f} mm",
        f"- Keyholes ↔ four enclosure fastener cuts overlap: {keyhole_to_fastener_overlap:.6f} mm³",
        f"- Strip guides ↔ four enclosure fastener cuts overlap: {strip_to_fastener_overlap:.6f} mm³",
        f"- Keyholes ↔ strip guides overlap: {keyhole_to_strip_overlap:.6f} mm³",
        f"- Full-height boss-to-wall/deck radial webs: {D.boss_web_width:.2f} mm thick",
        f"- Repacked provisional boss OD: Ø{D.boss_od:.2f} mm around Ø{D.boss_pilot:.2f} mm pilot",
        (
            f"- Repacked Teensy/wire-envelope center: "
            f"({TEENSY_CENTER[0]:.2f}, {TEENSY_CENTER[1]:.2f}) mm"
        ),
        (
            f"- Command-strip guide center Y shifted inward to {D.command_strip_guide_y:.2f} mm "
            "to preserve fastener separation"
        ),
        f"- Bird coordinate origin height: deck z + {D.body_origin_offset:.2f} mm; integral root flange retains the authored 0.20 mm deck gap.",
        (
            "- Archived bird source bounding box, unscaled: "
            f"{bird_extents[0]:.2f} × {bird_extents[1]:.2f} × {bird_extents[2]:.2f} mm"
        ),
        (
            f"- Bird XY translation only: ({D.bird_shift_x:.2f}, {D.bird_shift_y:.2f}) mm; "
            f"archived true foot ({D.bird_foot_local_x:.2f}, {D.bird_foot_local_y:.2f}) → "
            f"base center ({translated_foot[0]:.2f}, {translated_foot[1]:.2f})"
        ),
        (
            f"- Bird footprint radial extent / overhang beyond Ø{D.enclosure_od:.0f} base: "
            f"{bird_radial_extent:.2f} / {bird_overhang:.2f} mm"
        ),
        (
            "- True-foot correction increases modeled radial extent versus the superseded "
            f"(-1.00, -28.50) mapping by {overhang_increase:.2f} mm"
        ),
        "- Bird overhang is intentional; enclosure diameter is governed by internal packing, not the silhouette.",
        (
            "- Integral direct-shaft support: "
            f"Ø{D.direct_support_od:.2f} outer / Ø{D.pivot_clearance_hole:.2f} bore × "
            f"{D.direct_support_top_z - D.direct_support_bottom_z:.2f} mm axial length"
        ),
        (
            f"- Direct-support z extent: {D.direct_support_bottom_z:.2f} to "
            f"{D.direct_support_top_z:.2f} mm; fused into the enclosure top"
        ),
        "- No separate body coupler, drive cup, retention flange, or stem is present.",
        "- No raised pads, rear-face recess, or top-face vent slots are present.",
        (
            f"- Concealed perimeter airflow: 3 × ({D.sensor_side_vent_width:.2f} × "
            f"{D.sensor_side_vent_height:.2f} mm) wall slots near the SEN0678 sector; "
            f"uncut-wall intersection={side_vent_wall_volume:.3f} mm³; refill={side_vent_refill:.6f} mm³"
        ),
        "",
        f"- Outside to sensing face, three 1.5 × 0.7 mm passage probes, obstruction (mm³) {blocked}",
        "- Keep wiring, glue and mounts clear of the sensing region. Verify response on assembled hardware.",
        "PROVISIONAL COMPONENT / KEEPOUT ENVELOPES",
        f"- SG90 sourced body envelope: {D.sg90_x:.2f} × {D.sg90_y:.2f} × {D.sg90_z:.2f} mm",
        f"- SG90 sourced width across ears: {D.sg90_ears_x:.2f} mm",
        f"- SG90 sourced overall height including output: {D.sg90_overall_z:.2f} mm",
        f"- SG90 body + ears + output bounding box: {box_text(sg90)}",
        "- SG90 output axis offset from circular-base center: 0.00 mm (exactly coaxial).",
        f"- SG90 placeholder to bottom-insert top gap: {sg90_bottom_gap:.2f} mm",
        f"- SG90 body to integral-support underside gap: {sg90_body_to_support_gap:.2f} mm",
        (
            f"- SG90 Ø6 output proxy engagement in Ø{D.pivot_clearance_hole:.1f} support bore: "
            f"{sg90_output_bore_engagement:.2f} mm axial with "
            f"{sg90_output_radial_clearance:.2f} mm radial clearance"
        ),
        f"- SG90 envelope raised {D.sg90_direct_output_shift:.2f} mm for direct body engagement.",
        (
            "- Teensy 4.0 sourced board dimensions: "
            f"{D.teensy_x:.2f} × {D.teensy_y:.2f} × {D.teensy_z:.2f} mm"
        ),
        f"- Rotated Teensy axis-aligned bounding box: {box_text(teensy)}",
        (
            "- Teensy removable edge-rail local envelope / rotated axis-aligned box: "
            f"{D.teensy_x + 2.0:.2f} × {D.teensy_y + 4.6:.2f} × 5.50 mm / {box_text(rails)}"
        ),
        (
            "- Dupont/header wire keepout local envelope / rotated axis-aligned box: "
            f"{D.teensy_x + 2.0:.2f} × {D.teensy_y + 7.0:.2f} × "
            f"{D.wire_clearance_z:.2f} mm / {box_text(wire_volume)}"
        ),
        f"- Keepout height: {D.wire_clearance_z:.2f} mm",
        f"- Keepout to bottom-insert top clearance: {bottom_clearance:.2f} mm",
        f"- Keepout to Teensy-board underside gap: {board_gap:.2f} mm",
        f"- DFRobot SEN0678 official PCB outline: {D.sensor_x:.2f} × {D.sensor_y:.2f} × {D.sensor_board_z:.2f} mm",
        f"- SEN0678 PCB + provisional populated keepout: {box_text(sensor)}",
        f"- SEN0678 populated keepout to deck underside gap: {sensor_deck_gap:.2f} mm",
        f"- USB adapter placeholder: {box_text(usb)}",
        f"- Printed USB cradle/hanger envelope: {box_text(usb_cradle)}",
        (
            "- Separate servo-power input/distribution + bend keepout: "
            f"{box_text(power_keepout)} at ({POWER_CENTER[0]:.2f}, {POWER_CENTER[1]:.2f}) mm"
        ),
        f"- Servo-power keepout bottom / deck gaps: {power_bottom_gap:.2f} / {power_deck_gap:.2f} mm",
        "",
        "UNRESOLVED INPUTS",
        "- SEN0678 populated height, Gravity connector/cable exit, clamp locations, and final concealed-side ventilation clearance.",
        "- Detailed SG90 mounting-tab, spline, included screw, and direct body-socket geometry beyond the sourced envelope.",
        "- Exact short micro-USB-to-USB-C adapter geometry.",
        "- Exact external servo-power connector, distribution hardware, wire gauges, and cable exits.",
        "- Screw standard, head geometry, insert/pilot strategy, material, and print process.",
        "- Exact drywall screw head/shank, wall stand-off, and command-strip SKU.",
        "- Final press fits, tolerances, wire bend radii, and measured assembly/tool access.",
        "",
        "The Ø110 × 40 mm study is superseded by this repacked Ø105 × 40 mm pass.",
        "The 5 mm diameter reduction comes from moving the Teensy/wire envelope inward,",
        "repacking the four screw bosses, and shifting the strip guides without shrinking",
        "the electronics or cable keepouts. Height and 2 mm vertical margins are unchanged.",
        "",
    ]
    with report_path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines))


def main() -> None:
    top, usb_cradle = make_top()
    bottom_fastener_cuts = make_bottom_fastener_cuts()
    keyhole_cuts = make_wall_keyhole_cuts()
    strip_guide_cuts = make_command_strip_guide_cuts()
    bottom = make_bottom()
    sg90 = make_sg90()
    teensy, rails = make_teensy_and_rails()
    wire_volume = make_wire_volume()
    sensor = make_sensor()
    usb = make_usb_adapter()
    power_keepout = make_power_keepout()
    direct_support = make_direct_support_role()
    screws = make_screws()

    validate("top shell", top, 1)
    validate("bottom insert", bottom, 1)
    validate("SG90 sourced full envelope", sg90, 1)
    validate("Teensy 4.0 sourced board", teensy, 1)
    validate("Teensy rails", rails, 2)
    validate("wire clearance volume", wire_volume, 1)
    validate("DFRobot SEN0678 carrier placeholder", sensor, 1)
    validate("USB adapter placeholder", usb, 1)
    validate("printed USB cradle/hangers", usb_cradle, 1)
    validate("servo-power input/distribution keepout", power_keepout, 1)
    validate("integral direct-shaft support role", direct_support, 1)
    validate("bottom screws", screws, 8)

    radial_clearance = INNER_R - BOTTOM_R
    assert abs(radial_clearance - D.bottom_radial_clearance) < 1e-9
    assert D.wire_clearance_z >= 12.0
    print(f"bottom radial clearance: {radial_clearance:.2f} mm/side (provisional)")
    print(f"wire clearance height: {D.wire_clearance_z:.1f} mm (provisional)")

    top_stl = OUT / "enclosure-top-concept.stl"
    bottom_stl = OUT / "enclosure-bottom-concept.stl"
    cq.exporters.export(top, str(top_stl), tolerance=0.02, angularTolerance=0.12)
    cq.exporters.export(bottom, str(bottom_stl), tolerance=0.02, angularTolerance=0.12)

    bird_offset = (0.0, 0.0, D.enclosure_height + D.body_origin_offset)
    bird_body = cq.importers.importStep(
        str(OUT / "foot-pivot-integral-body-drive.step")
    ).translate(bird_offset)
    bird_wing = cq.importers.importStep(
        str(OUT / "foot-pivot-free-wing.step")
    ).translate(bird_offset)
    assembly = cq.Assembly(name="Canary circular enclosure - provisional")
    assembly_items = [
        (top, "Top shell - clean face, buried support, USB cradle", cq.Color(0.72, 0.72, 0.70)),
        (bottom, "Bottom insert", cq.Color(0.52, 0.53, 0.53)),
        (bird_body, "Active integral bird body and short peg", cq.Color(0.62, 0.62, 0.60)),
        (bird_wing, "Active free wing", cq.Color(0.45, 0.46, 0.46)),
        (sg90, "SG90 sourced full envelope - placement provisional", cq.Color(0.42, 0.43, 0.44)),
        (teensy, "Teensy 4.0 sourced board - mounting provisional", cq.Color(0.46, 0.47, 0.46)),
        (rails, "Teensy edge rails - concept", cq.Color(0.55, 0.55, 0.53)),
        (wire_volume, "Dupont wire keep-out - 20 mm provisional", cq.Color(0.68, 0.69, 0.69, 0.30)),
        (sensor, "DFRobot SEN0678 carrier and populated keepout", cq.Color(0.48, 0.48, 0.49)),
        (usb, "USB adapter placeholder - flush side placement", cq.Color(0.40, 0.41, 0.42)),
    ]
    for shape, name, color in assembly_items:
        assembly.add(shape, name=name, color=color)
    assembly.add(
        power_keepout,
        name="Servo-power input, distribution, and wire-bend keepout - provisional",
        color=cq.Color(0.66, 0.66, 0.65, 0.30),
    )
    assembly.add(screws, name="Bottom screw placeholders", color=cq.Color(0.32, 0.34, 0.35))
    expected_step_solids = sum(len(shape.val().Solids()) for shape, _, _ in assembly_items)
    expected_step_solids += len(power_keepout.val().Solids()) + len(screws.val().Solids())
    step_path = OUT / "enclosure-concept.step"
    assembly.export(str(step_path))

    top_png = OUT / "enclosure-clean-face-concept.png"
    section_png = OUT / "enclosure-clean-face-section.png"
    underside_png = OUT / "enclosure-underside-concept.png"
    render_top(top, top_png)
    render_top_section(top, sensor, section_png)
    render_underside(
        top,
        bottom,
        keyhole_cuts,
        strip_guide_cuts,
        sg90,
        teensy,
        rails,
        wire_volume,
        sensor,
        usb,
        usb_cradle,
        power_keepout,
        direct_support,
        screws,
        underside_png,
    )
    contact_sheet(top_png, underside_png, OUT / "enclosure-concept-overview.png")
    comparison_png = OUT / "enclosure-diameter-comparison.png"
    render_diameter_comparison(comparison_png)
    validation_path = OUT / "enclosure-validation.txt"
    write_validation_report(
        top=top,
        bottom=bottom,
        bottom_fastener_cuts=bottom_fastener_cuts,
        keyhole_cuts=keyhole_cuts,
        strip_guide_cuts=strip_guide_cuts,
        sg90=sg90,
        teensy=teensy,
        rails=rails,
        wire_volume=wire_volume,
        sensor=sensor,
        usb=usb,
        usb_cradle=usb_cradle,
        power_keepout=power_keepout,
        direct_support=direct_support,
        top_stl=top_stl,
        bottom_stl=bottom_stl,
        step_path=step_path,
        expected_step_solids=expected_step_solids,
        report_path=validation_path,
    )

    print("wrote", top_stl)
    print("wrote", bottom_stl)
    print("wrote", step_path)
    print("wrote", top_png)
    print("wrote", section_png)
    print("wrote", underside_png)
    print("wrote", OUT / "enclosure-concept-overview.png")
    print("wrote", comparison_png)
    print("wrote", validation_path)


if __name__ == "__main__":
    main()
