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
    enclosure_od: float = 120.0
    # Raised from the initial 30 mm sketch so a 20 mm header/wire keepout can
    # remain clear of both the Teensy and the removable bottom insert.
    enclosure_height: float = 36.0
    wall: float = 3.3
    deck: float = 3.0
    bottom_thickness: float = 2.2
    bottom_radial_clearance: float = 0.25
    bottom_insert_depth: float = 2.4
    bottom_bolt_circle: float = 45.0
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
    command_strip_guide_y: float = -15.0
    command_strip_guide_width: float = 18.0
    command_strip_guide_height: float = 46.0
    command_strip_guide_line: float = 0.8
    command_strip_guide_depth: float = 0.2
    command_strip_guide_radius: float = 3.0
    boss_od: float = 9.0
    boss_pilot: float = 2.8
    boss_web_width: float = 2.8
    bird_standoff: float = 1.2
    drive_cup_x: float = 16.0
    drive_cup_y: float = 12.0
    pivot_clearance_hole: float = 22.0
    retention_flange_od: float = 26.0
    retention_flange_thickness: float = 1.4
    retention_stem_od: float = 10.0
    retention_deck_gap: float = 0.5
    hidden_recess_x: float = 36.0
    hidden_recess_y: float = 24.0
    hidden_recess_depth: float = 1.8
    # The archived pivot axis in the centered bird coordinate system.
    pivot_x: float = -1.2741
    pivot_y: float = 4.6832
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


D = Dims()
R = D.enclosure_od / 2
INNER_R = R - D.wall
DECK_Z = D.enclosure_height - D.deck
BOTTOM_R = INNER_R - D.bottom_radial_clearance
ELECTRONICS_Z_SHIFT = D.enclosure_height - 30.0
USB_Z_SHIFT = ELECTRONICS_Z_SHIFT / 2
SENSOR_CENTER = (36.5, 9.0)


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


def bolt_points() -> list[tuple[float, float]]:
    a = D.bottom_bolt_circle / math.sqrt(2)
    return [(-a, -a), (-a, a), (a, -a), (a, a)]


def support_points() -> list[tuple[float, float]]:
    # Three discrete pads support the archived flat-back body independently of
    # the servo shaft. Locations are provisional and hidden by the bird.
    return [(-13.0, 22.0), (12.0, 21.0), (0.0, -27.0)]


def make_top() -> tuple[cq.Workplane, cq.Workplane, cq.Workplane]:
    deck = at_z(DECK_Z).circle(R).extrude(D.deck)
    wall = annulus(R, INNER_R, DECK_Z)
    ledge = annulus(INNER_R, INNER_R - 3.2, 2.0, D.bottom_insert_depth)
    top = deck.union(wall).union(ledge)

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

    pads = None
    for x, y in support_points():
        pad = (
            at_z(D.enclosure_height)
            .center(x, y)
            .circle(3.8)
            .extrude(D.bird_standoff)
            .faces(">Z")
            .edges()
            .fillet(0.45)
        )
        pads = pad if pads is None else pads.union(pad)
        top = top.union(pad)

    # Hidden rear-feature recess plus a through-clearance at the pivot axis.
    recess = rounded_box(
        D.hidden_recess_x,
        D.hidden_recess_y,
        D.hidden_recess_depth + 0.2,
        center=(D.pivot_x, D.pivot_y),
        z=D.enclosure_height - D.hidden_recess_depth,
        radius=5.0,
    )
    pivot_hole = (
        at_z(DECK_Z - 0.5)
        .center(D.pivot_x, D.pivot_y)
        .circle(D.pivot_clearance_hole / 2)
        .extrude(D.deck + D.bird_standoff + 1.0)
    )
    top = top.cut(recess).cut(pivot_hole)

    # Parallel top vents define a gas path above the identified SEN0678 PCB.
    # The exact component/cable keepout still requires physical measurement.
    for x in (24.0, 30.0, 36.0, 42.0):
        vent = rounded_box(
            2.2,
            12.0,
            D.deck + 1.0,
            center=(x, 11.0),
            z=DECK_Z - 0.5,
            radius=0.8,
        )
        top = top.cut(vent)

    # A side opening shows the intended flush USB-C end. The exact adapter is
    # still unknown, so the opening is intentionally labeled provisional.
    usb_opening = rounded_box(
        10.8,
        15.0,
        8.0,
        center=(56.7, -16.0),
        z=10.8 + USB_Z_SHIFT,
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

    assert pads is not None
    return top, pads, usb_cradle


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
    # Fit the full sourced envelope between the removable bottom and the
    # underside of the 33 mm deck. The resulting 0.2/0.3 mm gaps are only
    # placeholder-envelope checks, not recommended manufacturing clearances.
    overall_top = DECK_Z - 0.2
    overall_bottom = overall_top - D.sg90_overall_z
    body_top = overall_bottom + D.sg90_z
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
    center = (-5.0, -27.0)
    board = rounded_box(
        D.teensy_x,
        D.teensy_y,
        D.teensy_z,
        center=center,
        z=20.6 + ELECTRONICS_Z_SHIFT,
        radius=1.0,
    )
    rails = None
    for side in (-1, 1):
        rail = rounded_box(
            D.teensy_x + 2.0,
            2.2,
            5.5,
            center=(center[0], center[1] + side * (D.teensy_y / 2 + 1.2)),
            z=21.5 + ELECTRONICS_Z_SHIFT,
            radius=0.6,
        )
        rails = rail if rails is None else rails.union(rail)
    assert rails is not None
    return board, rails


def make_wire_volume() -> cq.Workplane:
    teensy_bottom = 20.6 + ELECTRONICS_Z_SHIFT
    keepout_top_gap = 0.4
    return rounded_box(
        D.teensy_x + 2.0,
        D.teensy_y + 7.0,
        D.wire_clearance_z,
        center=(-5.0, -27.0),
        z=teensy_bottom - D.wire_clearance_z - keepout_top_gap,
        radius=2.0,
    )


def make_sensor() -> cq.Workplane:
    carrier_top = DECK_Z - 0.3
    sensing_z = carrier_top - D.sensor_component_keepout_z
    board_z = sensing_z - D.sensor_board_z
    board = rounded_box(
        D.sensor_x,
        D.sensor_y,
        D.sensor_board_z,
        center=SENSOR_CENTER,
        z=board_z,
        radius=1.5,
    )
    sensing_body = rounded_box(
        16.0,
        16.0,
        D.sensor_component_keepout_z,
        center=SENSOR_CENTER,
        z=sensing_z,
        radius=2.5,
    )
    return board.union(sensing_body)


def make_usb_adapter() -> cq.Workplane:
    board = rounded_box(
        D.usb_board_x,
        D.usb_board_y,
        D.usb_board_z,
        center=(48.0, -16.0),
        z=13.2 + USB_Z_SHIFT,
        radius=1.2,
    )
    port = rounded_box(
        D.usb_port_x,
        D.usb_port_y,
        D.usb_port_z,
        center=(56.0, -16.0),
        z=11.4 + USB_Z_SHIFT,
        radius=1.5,
    )
    return board.union(port)


def make_usb_cradle() -> cq.Workplane:
    rail_z = 12.5 + USB_Z_SHIFT
    rail_a = rounded_box(21.5, 2.0, 4.4, center=(47.25, -23.3), z=rail_z, radius=0.6)
    rail_b = rounded_box(21.5, 2.0, 4.4, center=(47.25, -8.7), z=rail_z, radius=0.6)
    stop = rounded_box(2.0, 16.6, 4.4, center=(36.8, -16.0), z=rail_z, radius=0.5)
    hanger_height = DECK_Z - (rail_z + 4.4) + 0.3
    hanger_a = rounded_box(
        3.0,
        2.0,
        hanger_height,
        center=(38.0, -23.3),
        z=rail_z + 4.2,
        radius=0.45,
    )
    hanger_b = rounded_box(
        3.0,
        2.0,
        hanger_height,
        center=(38.0, -8.7),
        z=rail_z + 4.2,
        radius=0.45,
    )
    return rail_a.union(rail_b).union(stop).union(hanger_a).union(hanger_b)


def make_bird_retention() -> cq.Workplane:
    flange_z = DECK_Z - D.retention_deck_gap - D.retention_flange_thickness
    flange = (
        at_z(flange_z)
        .center(D.pivot_x, D.pivot_y)
        .circle(D.retention_flange_od / 2)
        .extrude(D.retention_flange_thickness)
    )
    stem_z = flange_z + D.retention_flange_thickness
    stem_height = D.enclosure_height + D.bird_standoff - stem_z
    stem = (
        at_z(stem_z)
        .center(D.pivot_x, D.pivot_y)
        .circle(D.retention_stem_od / 2)
        .extrude(stem_height)
    )
    return flange.union(stem)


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
        ax.set_ylim(-70, 70)
        ax.set_zlim(-3, 78)
        ax.set_box_aspect((140, 140, 81))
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
    bottom: cq.Workplane,
    pads: cq.Workplane,
    retention: cq.Workplane,
    path: Path,
) -> None:
    fig, ax = studio_axes(underside=False)
    add_triangles(ax, cq_triangles(top), "#D6D6CC")
    add_triangles(ax, cq_triangles(bottom), "#65747B")
    # Overlay pad surfaces to make the otherwise hidden three-point support clear.
    add_triangles(ax, cq_triangles(pads), "#E98D37")
    add_triangles(ax, cq_triangles(retention), "#C85E49")

    bird_lift = 22.0
    bird = mesh_triangles(
        ROOT / "work" / "folded.stl",
        (0, 0, D.enclosure_height + D.bird_standoff + bird_lift),
    )
    add_triangles(ax, bird, "#FFD21F", 0.96)

    # A translucent volume marks the hidden rear-feature recess under the lifted bird.
    recess_marker = rounded_box(
        D.hidden_recess_x - 1.0,
        D.hidden_recess_y - 1.0,
        D.hidden_recess_depth,
        center=(D.pivot_x, D.pivot_y),
        z=D.enclosure_height - D.hidden_recess_depth,
        radius=4.5,
    )
    add_triangles(ax, cq_triangles(recess_marker), "#3A8793", 0.55)

    add_number_markers(
        ax,
        [
            (-13, 22, D.enclosure_height + 1.3),
            (0, -27, D.enclosure_height + D.bird_standoff + bird_lift + 0.8),
            (D.pivot_x, D.pivot_y, D.enclosure_height - 0.9),
            (34, 11, D.enclosure_height + 0.5),
        ],
    )
    add_legend(
        fig,
        [
            "Three-point bird support; 1.2 mm standoff*",
            f"Bird lifted {bird_lift:.0f} mm in this view to expose hidden features",
            "Hidden rear recess + Ø22 mm rotating-cup clearance + central retention*",
            "Vent zone above identified DFRobot SEN0678 32 × 22 mm PCB*",
        ],
        x=0.025,
        y=0.86,
    )
    fig.text(0.025, 0.96, "TOP / BIRD SUPPORT CONCEPT", fontsize=18, weight="bold", color="#17333B")
    fig.text(0.975, 0.962, "* PROVISIONAL — NOT FOR PRINT", fontsize=12, color="#A13C32", ha="right")
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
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
    retention: cq.Workplane,
    screws: cq.Workplane,
    path: Path,
) -> None:
    fig, ax = studio_axes(underside=True)
    add_triangles(ax, cq_triangles(top), "#D6D6CC", 0.15)
    plate_offset = np.asarray((-82.0, -8.0, -12.0))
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
    add_triangles(ax, cq_triangles(retention), "#C85E49")

    add_number_markers(
        ax,
        [
            (D.pivot_x, D.pivot_y, 15 + ELECTRONICS_Z_SHIFT),
            (-5, -27, 21.5 + ELECTRONICS_Z_SHIFT),
            (-5, -27, 12.0),
            (*SENSOR_CENTER, 24 + ELECTRONICS_Z_SHIFT),
            (56, -16, 14.5 + USB_Z_SHIFT),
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
            (D.pivot_x, D.pivot_y, DECK_Z - 1.2),
        ],
    )
    add_legend(
        fig,
        [
            "Sourced SG90 full envelope; output axis coaxial with wing pivot*",
            "Sourced Teensy 4.0 board in provisional removable edge rails*",
            "20 mm Dupont/header connector + wire routing volume*",
            "SEN0678 32 × 22 mm PCB; populated height/cable keepout provisional*",
            "USB-C end flush to side opening with glue cradle*",
            "Two drywall-screw keyholes: Ø8 entry / 4.2 mm neck, 36 mm apart*",
            "Two 18 × 46 mm command-strip placement outlines; 0.2 mm deep*",
            "Four Ø3.4 pass-throughs; mating top pilots are Ø2.8 mm*",
            "Hidden central retention flange; three pads carry bird support*",
        ],
        x=0.025,
        y=0.87,
        line_height=0.043,
    )
    fig.text(0.025, 0.96, "UNDERSIDE / ELECTRONICS LAYOUT", fontsize=18, weight="bold", color="#17333B")
    fig.text(0.975, 0.962, "* PROVISIONAL ENVELOPES — VERIFY HARDWARE", fontsize=12, color="#A13C32", ha="right")
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def contact_sheet(top_path: Path, underside_path: Path, out_path: Path) -> None:
    a = Image.open(top_path).convert("RGB")
    b = Image.open(underside_path).convert("RGB")
    width = 1500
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
    draw.text((28, 18), "CANARY CIRCULAR ENCLOSURE — QUICK CONCEPT", fill="#17333B", font=title_font)
    draw.text(
        (30, 60),
        "Geometry-derived views. Enclosure, electronics, fasteners, and clearances are provisional pending measurements.",
        fill="#53666C",
        font=note_font,
    )
    draw.text(
        (30, sheet.height - 39),
        "Design intent: top-mounted mechanism, independent bird support, no visible rubbing, removable recessed bottom.",
        fill="#53666C",
        font=note_font,
    )
    sheet.save(out_path)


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
    retention: cq.Workplane,
    top_stl: Path,
    bottom_stl: Path,
    step_path: Path,
    report_path: Path,
) -> None:
    top_mesh = tm.load_mesh(top_stl)
    bottom_mesh = tm.load_mesh(bottom_stl)
    step_shape = cq.importers.importStep(str(step_path)).val()
    wire_box = wire_volume.val().BoundingBox()
    teensy_box = teensy.val().BoundingBox()
    sg90_box = sg90.val().BoundingBox()
    bottom_clearance = wire_box.zmin - D.bottom_thickness
    board_gap = teensy_box.zmin - wire_box.zmax
    sg90_bottom_gap = sg90_box.zmin - D.bottom_thickness
    sg90_deck_gap = DECK_Z - sg90_box.zmax
    drive_cup_diagonal = math.hypot(D.drive_cup_x, D.drive_cup_y)
    counterbore_roof = D.bottom_thickness - D.bottom_counterbore_depth
    strip_guide_roof = D.bottom_thickness - D.command_strip_guide_depth
    strip_flat_width = D.command_strip_guide_width - 2 * D.command_strip_guide_line
    strip_flat_height = D.command_strip_guide_height - 2 * D.command_strip_guide_line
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
        "top shell ↔ hidden bird-retention coupling": overlap_volume(top, retention),
        "bottom insert ↔ hidden bird-retention coupling": overlap_volume(bottom, retention),
        "SG90 placeholder ↔ Teensy placeholder": overlap_volume(sg90, teensy),
        "SG90 placeholder ↔ SEN0678 carrier placeholder": overlap_volume(sg90, sensor),
        "Teensy placeholder ↔ SEN0678 carrier placeholder": overlap_volume(teensy, sensor),
    }
    intended_contacts = {
        "top shell ↔ printed USB cradle/hangers": overlap_volume(top, usb_cradle),
        "SG90 output placeholder ↔ central bird-retention coupling": overlap_volume(sg90, retention),
    }
    assert all(volume < 1e-7 for volume in overlaps.values()), overlaps
    assert all(volume > 0 for volume in intended_contacts.values()), intended_contacts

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
        "INTENDED PRINTED / COUPLING CONTACTS",
        *[f"- {name}: {volume:.6f} mm³" for name, volume in intended_contacts.items()],
        "- The USB adapter itself remains clear; only its printed cradle/hangers are fused to the top shell.",
        "- The central retention coupling intentionally overlaps the SG90 output placeholder to show a coaxial connection.",
        "",
        "- Zero overlap does not validate real-part fit, connectors, horn motion, wiring, tolerances, or assembly access.",
        "",
        "PROVISIONAL ENCLOSURE / INTERFACE DIMENSIONS",
        f"- Top shell nominal OD × body height: {D.enclosure_od:.2f} × {D.enclosure_height:.2f} mm",
        f"- Top shell bounding box with bird supports: {box_text(top)}",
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
            f"on Ø{D.bottom_bolt_circle:.2f} mm bolt circle"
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
        f"- Three bird supports: Ø7.60 × {D.bird_standoff:.2f} mm standoff",
        (
            "- Hidden rear-feature recess: "
            f"{D.hidden_recess_x:.2f} × {D.hidden_recess_y:.2f} × {D.hidden_recess_depth:.2f} mm"
        ),
        (
            "- Rotating drive-cup envelope / diagonal: "
            f"{D.drive_cup_x:.2f} × {D.drive_cup_y:.2f} / {drive_cup_diagonal:.2f} mm"
        ),
        (
            f"- Pivot clearance: Ø{D.pivot_clearance_hole:.2f} mm "
            f"({(D.pivot_clearance_hole - drive_cup_diagonal) / 2:.2f} mm radial beyond the cup diagonal)"
        ),
        (
            "- Hidden bird-retention flange / stem: "
            f"Ø{D.retention_flange_od:.2f} × {D.retention_flange_thickness:.2f} mm / "
            f"Ø{D.retention_stem_od:.2f} mm"
        ),
        f"- Retention-flange gap below deck: {D.retention_deck_gap:.2f} mm",
        "- Retention intent: central flange prevents lift-off; three pads carry axial support.",
        "- Top vent slots: 4 × (2.20 × 12.00 mm)",
        "",
        "PROVISIONAL COMPONENT / KEEPOUT ENVELOPES",
        f"- SG90 sourced body envelope: {D.sg90_x:.2f} × {D.sg90_y:.2f} × {D.sg90_z:.2f} mm",
        f"- SG90 sourced width across ears: {D.sg90_ears_x:.2f} mm",
        f"- SG90 sourced overall height including output: {D.sg90_overall_z:.2f} mm",
        f"- SG90 body + ears + output bounding box: {box_text(sg90)}",
        f"- SG90 placeholder to bottom-insert top gap: {sg90_bottom_gap:.2f} mm",
        f"- SG90 placeholder to deck underside gap: {sg90_deck_gap:.2f} mm",
        f"- Teensy 4.0 sourced board dimensions: {box_text(teensy)}",
        f"- Teensy removable edge-rail envelope: {box_text(rails)}",
        f"- Dupont/header wire keepout: {box_text(wire_volume)}",
        f"- Keepout height: {D.wire_clearance_z:.2f} mm",
        f"- Keepout to bottom-insert top clearance: {bottom_clearance:.2f} mm",
        f"- Keepout to Teensy-board underside gap: {board_gap:.2f} mm",
        f"- DFRobot SEN0678 official PCB outline: {D.sensor_x:.2f} × {D.sensor_y:.2f} × {D.sensor_board_z:.2f} mm",
        f"- SEN0678 PCB + provisional populated keepout: {box_text(sensor)}",
        f"- USB adapter placeholder: {box_text(usb)}",
        f"- Printed USB cradle/hanger envelope: {box_text(usb_cradle)}",
        "",
        "UNRESOLVED INPUTS",
        "- SEN0678 populated height, Gravity connector/cable exit, clamp locations, and final ventilation clearance.",
        "- Detailed SG90 mounting-tab, spline, and horn geometry beyond the sourced envelope.",
        "- Exact short micro-USB-to-USB-C adapter geometry.",
        "- Screw standard, head geometry, insert/pilot strategy, material, and print process.",
        "- Exact drywall screw head/shank, wall stand-off, and command-strip SKU.",
        "- Final press fits, tolerances, wire bend radii, and enclosure diameter/height.",
        "",
        "The enclosure body height was increased from the first 30 mm sketch to",
        "36 mm so the sourced 20 mm header/wire keepout does not intersect the",
        "Teensy placeholder or removable bottom insert.",
        "",
    ]
    with report_path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines))


def main() -> None:
    top, pads, usb_cradle = make_top()
    bottom_fastener_cuts = make_bottom_fastener_cuts()
    keyhole_cuts = make_wall_keyhole_cuts()
    strip_guide_cuts = make_command_strip_guide_cuts()
    bottom = make_bottom()
    sg90 = make_sg90()
    teensy, rails = make_teensy_and_rails()
    wire_volume = make_wire_volume()
    sensor = make_sensor()
    usb = make_usb_adapter()
    retention = make_bird_retention()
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
    validate("hidden central bird-retention coupling", retention, 1)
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

    bird = cq.importers.importStep(str(ROOT / "outputs" / "Canary - Assembled.step"))
    bird = bird.translate((0, 0, D.enclosure_height + D.bird_standoff))
    assembly = cq.Assembly(name="Canary circular enclosure - provisional")
    assembly.add(top, name="Top shell, gussets, supports, and USB cradle", color=cq.Color(0.78, 0.79, 0.75))
    assembly.add(bottom, name="Bottom insert", color=cq.Color(0.36, 0.43, 0.47))
    assembly.add(bird, name="Archived Canary reference", color=cq.Color(1.0, 0.78, 0.02))
    assembly.add(sg90, name="SG90 sourced full envelope - placement provisional", color=cq.Color(0.10, 0.45, 0.65))
    assembly.add(teensy, name="Teensy 4.0 sourced board - mounting provisional", color=cq.Color(0.14, 0.48, 0.31))
    assembly.add(rails, name="Teensy edge rails - concept", color=cq.Color(0.91, 0.48, 0.13))
    assembly.add(wire_volume, name="Dupont wire keep-out - 20 mm provisional", color=cq.Color(0.28, 0.72, 0.78, 0.30))
    assembly.add(sensor, name="DFRobot SEN0678 carrier and populated keepout", color=cq.Color(0.68, 0.24, 0.58))
    assembly.add(usb, name="USB adapter placeholder - flush side placement", color=cq.Color(0.42, 0.25, 0.63))
    assembly.add(retention, name="Hidden central bird-retention coupling - provisional", color=cq.Color(0.74, 0.24, 0.17))
    assembly.add(screws, name="Bottom screw placeholders", color=cq.Color(0.32, 0.34, 0.35))
    step_path = OUT / "enclosure-concept.step"
    assembly.export(str(step_path))

    top_png = OUT / "enclosure-top-support-concept.png"
    underside_png = OUT / "enclosure-underside-concept.png"
    render_top(top, bottom, pads, retention, top_png)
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
        retention,
        screws,
        underside_png,
    )
    contact_sheet(top_png, underside_png, OUT / "enclosure-concept-overview.png")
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
        retention=retention,
        top_stl=top_stl,
        bottom_stl=bottom_stl,
        step_path=step_path,
        report_path=validation_path,
    )

    print("wrote", top_stl)
    print("wrote", bottom_stl)
    print("wrote", step_path)
    print("wrote", top_png)
    print("wrote", underside_png)
    print("wrote", OUT / "enclosure-concept-overview.png")
    print("wrote", validation_path)


if __name__ == "__main__":
    main()
