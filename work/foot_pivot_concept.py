"""Build and render a provisional Canary foot/perch pivot concept.

The archived bird remains unchanged.  This script adds a separate short foot
carrier, perch, enclosure-supported bearing, keyed drive cup, one-orientation
adapter, horn, and SG90 envelope around a new axis at the bird's feet.  All new
fit, stop, fastener, and load dimensions are visualization assumptions pending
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


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs" / "concepts"
OUT.mkdir(parents=True, exist_ok=True)


@dataclass(frozen=True)
class Dims:
    # Archived / measured geometry.
    foot_axis_x: float = -1.0
    foot_axis_y: float = -28.5
    archived_wing_axis_x: float = -1.2741
    archived_wing_axis_y: float = 4.6832
    shaft_diameter: float = 7.0
    bearing_bore_diameter: float = 7.6

    # User-directed fastener convention.
    receiving_pilot_diameter: float = 2.9
    screw_clearance_diameter: float = 3.4

    # Provisional foot/perch presentation.
    perch_length: float = 42.0
    perch_diameter: float = 4.5
    visible_foot_length: float = 5.5
    visible_foot_width: float = 2.4
    carrier_front_z: float = 18.2
    perch_center_z: float = 17.2
    hidden_hub_x: float = 14.0
    hidden_hub_y: float = 10.0
    root_flange_diameter: float = 18.0
    root_flange_thickness: float = 1.5

    # Provisional bearing / drive stack.
    bearing_length: float = 8.0
    bearing_outer_diameter: float = 18.0
    bearing_mount_flange_diameter: float = 24.0
    bearing_mount_flange_thickness: float = 1.8
    bearing_to_flange_axial_gap: float = 0.20
    cup_to_bearing_gap: float = 0.20
    shaft_key_diameter: float = 6.8
    shaft_key_flat_x: float = 2.2
    shaft_key_clearance: float = 0.15
    shaft_key_engagement: float = 1.0
    drive_cup_diameter: float = 14.0
    drive_cup_thickness: float = 4.4
    counterbore_diameter: float = 5.8
    counterbore_depth: float = 1.8
    adapter_pocket_x: float = 10.0
    adapter_pocket_y: float = 8.0
    adapter_chamfer: float = 2.0
    adapter_clearance: float = 0.20
    adapter_engagement: float = 1.8
    adapter_nose_gap: float = 0.75
    adapter_body_x: float = 14.0
    adapter_body_y: float = 10.0
    horn_receiving_pilot_diameter: float = 1.8
    horn_pass_diameter: float = 2.2

    # Motion visualization only.
    render_motion_degrees: float = 12.0
    internal_stop_degrees: float = 15.0

    # Existing enclosure envelope used only for context.
    enclosure_diameter: float = 120.0
    enclosure_deck_thickness: float = 3.0


D = Dims()
AXIS = np.asarray((D.foot_axis_x, D.foot_axis_y, 0.0), dtype=float)


COLORS = {
    "bird": "#FFD21F",
    "carrier": "#E69325",
    "perch": "#9B6336",
    "bearing": "#D3D5CF",
    "deck": "#D7D8D1",
    "cup": "#E9683A",
    "adapter": "#17A5A0",
    "horn": "#2E6FAF",
    "servo": "#267EA5",
    "metal": "#AEB4BC",
    "axis": "#B82457",
}


def at_axis(z: float) -> cq.Workplane:
    return cq.Workplane("XY", origin=(D.foot_axis_x, D.foot_axis_y, z))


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


def d_points(diameter: float, flat_x: float) -> list[tuple[float, float]]:
    radius = diameter / 2
    if not -radius < flat_x < radius:
        raise ValueError((diameter, flat_x))
    angle = math.acos(flat_x / radius)
    theta = np.linspace(angle, 2 * math.pi - angle, 96)
    return [(radius * math.cos(value), radius * math.sin(value)) for value in theta]


def d_prism(diameter: float, flat_x: float, z: float, height: float) -> cq.Workplane:
    return at_axis(z).polyline(d_points(diameter, flat_x)).close().extrude(height)


def chamfered_rect_points(sx: float, sy: float, chamfer: float) -> list[tuple[float, float]]:
    x = sx / 2
    y = sy / 2
    return [(-x, -y), (x - chamfer, -y), (x, -y + chamfer), (x, y), (-x, y)]


def chamfered_prism(sx: float, sy: float, chamfer: float, z: float, height: float) -> cq.Workplane:
    return at_axis(z).polyline(chamfered_rect_points(sx, sy, chamfer)).close().extrude(height)


def make_carrier() -> cq.Workplane:
    """One moving printed part: root shaft, hidden hub, short feet, and perch."""

    # The shaft runs in the stationary 7.6 mm bore.  Its rear D stub transmits
    # torque geometrically; the axial screw only retains the cup.
    bearing_front = -1.8
    bearing_back = bearing_front - D.bearing_length
    shaft_back = bearing_back - 0.05
    shaft_front = -1.45
    shaft = at_axis(shaft_back).circle(D.shaft_diameter / 2).extrude(shaft_front - shaft_back)
    cup_front = bearing_back - D.cup_to_bearing_gap
    key = d_prism(
        D.shaft_key_diameter,
        D.shaft_key_flat_x,
        cup_front - D.shaft_key_engagement,
        D.shaft_key_engagement + D.cup_to_bearing_gap + 0.05,
    )

    flange_front = -D.bearing_to_flange_axial_gap
    flange_back = flange_front - D.root_flange_thickness
    flange = at_axis(flange_back).circle(D.root_flange_diameter / 2).extrude(D.root_flange_thickness)
    hub = rounded_box_xy(
        D.hidden_hub_x,
        D.hidden_hub_y,
        1.8,
        center=(D.foot_axis_x, D.foot_axis_y),
        z=-0.75,
        radius=2.0,
    )

    # The two compact links overlap the hidden hub, pass through the conceptual
    # bird attachment zone, and meet the perch.  The actual bird pockets/fusion
    # strategy remains a production-CAD task.
    feet = None
    for x in (D.foot_axis_x - 4.0, D.foot_axis_x + 3.5):
        foot = rounded_box_xy(
            D.visible_foot_width,
            D.visible_foot_length,
            D.carrier_front_z + 0.55,
            center=(x, D.foot_axis_y + D.visible_foot_length / 2),
            z=-0.55,
            radius=0.85,
        )
        feet = foot if feet is None else feet.union(foot)
    assert feet is not None

    # Workplane YZ extrudes along +X, producing a true cylindrical stick.
    perch = (
        cq.Workplane(
            "YZ",
            origin=(D.foot_axis_x - D.perch_length / 2, D.foot_axis_y, D.perch_center_z),
        )
        .circle(D.perch_diameter / 2)
        .extrude(D.perch_length)
    )
    perch = perch.faces("<X or >X").edges().chamfer(0.45)

    carrier = shaft.union(key).union(flange).union(hub).union(feet).union(perch)
    receiving_pilot = (
        at_axis(cup_front - D.shaft_key_engagement - 0.2)
        .circle(D.receiving_pilot_diameter / 2)
        .extrude(D.bearing_length + D.shaft_key_engagement + D.root_flange_thickness + 3.4)
    )
    return carrier.cut(receiving_pilot)


def make_bearing_block() -> cq.Workplane:
    """Stationary enclosure-supported radial bearing; it does not rely on SG90."""

    bearing_front = -1.8
    bearing_back = bearing_front - D.bearing_length
    sleeve = (
        at_axis(bearing_back)
        .circle(D.bearing_outer_diameter / 2)
        .circle(D.bearing_bore_diameter / 2)
        .extrude(D.bearing_length)
    )
    mount = (
        at_axis(bearing_back + 0.4)
        .circle(D.bearing_mount_flange_diameter / 2)
        .circle(D.bearing_bore_diameter / 2)
        .extrude(D.bearing_mount_flange_thickness)
    )
    return sleeve.union(mount)


def drive_positions() -> dict[str, float]:
    bearing_front = -1.8
    bearing_back = bearing_front - D.bearing_length
    cup_front = bearing_back - D.cup_to_bearing_gap
    cup_back = cup_front - D.drive_cup_thickness
    pocket_floor = cup_back + D.adapter_engagement + D.adapter_nose_gap
    adapter_front = pocket_floor - D.adapter_nose_gap
    adapter_back = cup_back - 2.0
    horn_front = adapter_back
    horn_back = horn_front - 1.3
    return {
        "bearing_front": bearing_front,
        "bearing_back": bearing_back,
        "cup_front": cup_front,
        "cup_back": cup_back,
        "pocket_floor": pocket_floor,
        "adapter_front": adapter_front,
        "adapter_back": adapter_back,
        "horn_front": horn_front,
        "horn_back": horn_back,
    }


def make_drive_cup() -> cq.Workplane:
    p = drive_positions()
    cup = at_axis(p["cup_back"]).circle(D.drive_cup_diameter / 2).extrude(D.drive_cup_thickness)

    # Slightly enlarged D socket: 0.15 mm nominal radial/profile clearance.
    key_socket = d_prism(
        D.shaft_key_diameter + 2 * D.shaft_key_clearance,
        D.shaft_key_flat_x + D.shaft_key_clearance,
        p["cup_front"] - D.shaft_key_engagement - 0.05,
        D.shaft_key_engagement + 0.15,
    )
    pass_through = (
        at_axis(p["cup_back"] - 0.1)
        .circle(D.screw_clearance_diameter / 2)
        .extrude(D.drive_cup_thickness + 0.2)
    )
    counterbore = (
        at_axis(p["cup_back"] - 0.1)
        .circle(D.counterbore_diameter / 2)
        .extrude(D.counterbore_depth + 0.1)
    )
    adapter_pocket = chamfered_prism(
        D.adapter_pocket_x,
        D.adapter_pocket_y,
        D.adapter_chamfer,
        p["cup_back"] - 0.1,
        D.adapter_engagement + D.adapter_nose_gap + 0.1,
    )
    return cup.cut(key_socket.union(pass_through).union(counterbore).union(adapter_pocket))


def make_adapter() -> cq.Workplane:
    p = drive_positions()
    body = chamfered_prism(
        D.adapter_body_x,
        D.adapter_body_y,
        D.adapter_chamfer + 0.6,
        p["adapter_back"],
        2.0,
    )
    plug = chamfered_prism(
        D.adapter_pocket_x - 2 * D.adapter_clearance,
        D.adapter_pocket_y - 2 * D.adapter_clearance,
        D.adapter_chamfer - D.adapter_clearance,
        p["cup_back"] - 0.05,
        D.adapter_engagement + 0.05,
    )
    adapter = body.union(plug)

    # Central opening clears the retained screw head.  The two smaller holes
    # are deliberately undersized receiving pilots for the horn screws.
    head_relief = (
        at_axis(p["adapter_back"] - 0.1)
        .circle((D.counterbore_diameter + 0.2) / 2)
        .extrude(2.2 + D.adapter_engagement)
    )
    horn_pilots = (
        cq.Workplane("XY", origin=(D.foot_axis_x, D.foot_axis_y, p["adapter_back"] - 0.1))
        .pushPoints([(-4.5, 0), (4.5, 0)])
        .circle(D.horn_receiving_pilot_diameter / 2)
        .extrude(2.2)
    )
    return adapter.cut(head_relief.union(horn_pilots))


def make_horn() -> cq.Workplane:
    p = drive_positions()
    horn = (
        cq.Workplane("XY", origin=(D.foot_axis_x, D.foot_axis_y, p["horn_back"]))
        .rect(24.0, 4.2)
        .extrude(1.3)
    )
    horn = horn.union(
        cq.Workplane("XY", origin=(D.foot_axis_x, D.foot_axis_y, p["horn_back"]))
        .pushPoints([(-12.0, 0), (12.0, 0)])
        .circle(2.1)
        .extrude(1.3)
    )
    horn = horn.union(at_axis(p["horn_back"]).circle(4.1).extrude(1.3))
    pass_holes = (
        cq.Workplane("XY", origin=(D.foot_axis_x, D.foot_axis_y, p["horn_back"] - 0.1))
        .pushPoints([(-4.5, 0), (4.5, 0)])
        .circle(D.horn_pass_diameter / 2)
        .extrude(1.5)
    )
    return horn.cut(pass_holes)


def make_servo_proxy() -> cq.Workplane:
    p = drive_positions()
    output_front = p["horn_back"] - 0.25
    body_front = output_front - 1.7
    body_back = body_front - 27.0
    cx = D.foot_axis_x + 5.5
    body = rounded_box_xy(22.7, 12.2, 27.0, center=(cx, D.foot_axis_y), z=body_back, radius=1.2)
    ears = rounded_box_xy(32.3, 12.8, 2.2, center=(cx, D.foot_axis_y), z=body_front - 5.2, radius=1.0)
    output = at_axis(body_front).circle(3.0).extrude(output_front - body_front)
    return body.union(ears).union(output)


def make_deck_proxy() -> cq.Workplane:
    # Render/STEP context only; the production enclosure will integrate the
    # bearing block and stops into its top shell.
    return (
        at_axis(-5.1)
        .center(-D.foot_axis_x, -D.foot_axis_y)
        .circle(D.enclosure_diameter / 2)
        .center(D.foot_axis_x, D.foot_axis_y)
        .circle(D.bearing_mount_flange_diameter / 2 + 0.4)
        .extrude(D.enclosure_deck_thickness)
    )


def make_retainer_screw() -> cq.Workplane:
    p = drive_positions()
    head = at_axis(p["cup_back"] + 0.05).circle(2.75).extrude(1.55)
    shaft = at_axis(p["cup_back"] + 1.55).circle(1.45).extrude(10.0)
    return head.union(shaft)


def make_passive_wing_retainer_proxy() -> cq.Workplane:
    """Render/STEP marker for the prior screw-retained, non-driven wing intent."""

    head = (
        cq.Workplane(
            "XY",
            origin=(D.archived_wing_axis_x, D.archived_wing_axis_y, 16.25),
        )
        .circle(2.8)
        .extrude(1.15)
    )
    shaft = (
        cq.Workplane(
            "XY",
            origin=(D.archived_wing_axis_x, D.archived_wing_axis_y, 7.0),
        )
        .circle(D.receiving_pilot_diameter / 2 - 0.06)
        .extrude(9.35)
    )
    return head.union(shaft)


def solid(part: cq.Workplane) -> cq.Shape:
    value = part.val()
    if not isinstance(value, cq.Shape):
        raise TypeError(type(value))
    return value


def cq_mesh(part: cq.Workplane | cq.Shape, tolerance: float = 0.18) -> tm.Trimesh:
    shape = solid(part) if isinstance(part, cq.Workplane) else part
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


def rotate_about_foot(mesh: tm.Trimesh, degrees: float) -> tm.Trimesh:
    result = mesh.copy()
    matrix = tm.transformations.rotation_matrix(
        math.radians(degrees),
        (0.0, 0.0, 1.0),
        point=(D.foot_axis_x, D.foot_axis_y, 0.0),
    )
    result.apply_transform(matrix)
    return result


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


def half_section(shape: cq.Shape) -> cq.Shape:
    # Keep the +Y half, creating a true axial section through the foot axis.
    cutter = cq.Workplane("XY").box(180, 90, 100, centered=(True, False, True)).translate(
        (0, D.foot_axis_y, -14)
    )
    return shape.intersect(solid(cutter))


def common_axes(ax, *, front: bool = False) -> None:
    ax.set_proj_type("ortho")
    ax.set_axis_off()
    if front:
        ax.set_xlim(-48, 48)
        ax.set_ylim(-48, 45)
        ax.set_zlim(-9, 22)
        ax.set_box_aspect((96, 93, 31))
        ax.view_init(elev=90, azim=-90)
    else:
        ax.set_xlim(-66, 66)
        ax.set_ylim(-54, 48)
        ax.set_zlim(-50, 24)
        ax.set_box_aspect((132, 102, 74))
        ax.view_init(elev=68, azim=-90)


def render_assembled(parts: dict[str, cq.Workplane], bird: tm.Trimesh, path: Path) -> None:
    fig = plt.figure(figsize=(12, 8), dpi=150, facecolor="#F5F3EE")
    ax = fig.add_axes([0.30, 0.03, 0.68, 0.91], projection="3d", facecolor="#F5F3EE")
    common_axes(ax)
    add_mesh(ax, cq_mesh(parts["deck"]), COLORS["deck"], 0.16)
    add_mesh(ax, cq_mesh(parts["bearing"]), COLORS["bearing"], 0.78)
    add_mesh(ax, cq_mesh(parts["servo"]), COLORS["servo"], 0.74)
    add_mesh(ax, cq_mesh(parts["horn"]), COLORS["horn"])
    add_mesh(ax, cq_mesh(parts["adapter"]), COLORS["adapter"])
    add_mesh(ax, cq_mesh(parts["cup"]), COLORS["cup"])
    # Hide the carrier features that sit behind the opaque bird in this
    # aesthetic view.  The full carrier remains visible in section/exploded.
    add_mesh(
        ax,
        cq_mesh(parts["carrier"]),
        COLORS["carrier"],
        centroid_filter=lambda centers: centers[:, 2] > 14.0,
    )
    add_mesh(ax, bird, COLORS["bird"], 0.94)
    add_mesh(ax, cq_mesh(parts["wing_retainer"]), COLORS["metal"])
    ax.plot(
        [D.foot_axis_x, D.foot_axis_x],
        [D.foot_axis_y, D.foot_axis_y],
        [-48, 22],
        color=COLORS["axis"],
        linewidth=1.6,
        linestyle="--",
    )
    ax.scatter([D.foot_axis_x], [D.foot_axis_y], [21.0], s=38, c=COLORS["axis"], depthshade=False)

    fig.text(0.026, 0.95, "SHORT FOOT-AXIS / PERCH CONCEPT", fontsize=20, weight="bold", color="#17333B")
    fig.text(
        0.026,
        0.914,
        "Archived bird unchanged; new orange carrier rotates about the dashed axis at its feet.",
        fontsize=10.5,
        color="#52646A",
    )
    notes = [
        "1  feet-axis assumption: (-1.0, -28.5) mm in archived bird XY",
        "2  42 × Ø4.5 mm perch; no long stalk*",
        "3  two 5.5 mm visible foot links hide the carrier hub*",
        "4  Ø7 shaft runs in an 8 mm-long Ø7.6 enclosure bearing",
        "5  bearing/flange carries the bird; SG90 is not the support",
        "6  silver marker carries forward a passive screw-retained wing intent",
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


def render_motion(parts: dict[str, cq.Workplane], bird: tm.Trimesh, path: Path) -> None:
    carrier = cq_mesh(parts["carrier"])
    deck = cq_mesh(parts["deck"])
    wing_retainer = cq_mesh(parts["wing_retainer"])
    angles = (-D.render_motion_degrees, 0.0, D.render_motion_degrees)
    fig = plt.figure(figsize=(15, 6.8), dpi=150, facecolor="#F5F3EE")
    for index, angle in enumerate(angles, start=1):
        ax = fig.add_subplot(1, 3, index, projection="3d", facecolor="#F5F3EE")
        common_axes(ax, front=True)
        add_mesh(ax, deck, COLORS["deck"], 0.10)
        add_mesh(
            ax,
            rotate_about_foot(carrier, angle),
            COLORS["carrier"],
            centroid_filter=lambda centers: centers[:, 2] > 14.0,
        )
        add_mesh(ax, rotate_about_foot(bird, angle), COLORS["bird"], 0.95)
        add_mesh(ax, rotate_about_foot(wing_retainer, angle), COLORS["metal"])
        ax.scatter([D.foot_axis_x], [D.foot_axis_y], [21], s=45, c=COLORS["axis"], depthshade=False)
        ax.text2D(
            0.5,
            0.08,
            "●  FEET AXIS",
            transform=ax.transAxes,
            fontsize=9,
            weight="bold",
            color=COLORS["axis"],
            ha="center",
        )
        ax.set_title(f"{angle:+.0f}°" if angle else "0°", fontsize=17, weight="bold", color="#17333B", pad=1)
    fig.text(0.025, 0.955, "WHOLE-BIRD MOTION ABOUT THE FEET", fontsize=21, weight="bold", color="#17333B")
    fig.text(
        0.025,
        0.918,
        "Rendered travel ±12°.  Provisional internal stop envelope ±15°; actual speed/acceleration and duty cycle are unresolved.",
        fontsize=10.5,
        color="#52646A",
    )
    fig.text(
        0.5,
        0.035,
        "The perch/carrier moves with the bird in this first-pass interpretation.  No SG90 torque adequacy claim is made.",
        ha="center",
        fontsize=10,
        color="#A13C32",
    )
    fig.subplots_adjust(left=0.01, right=0.99, top=0.88, bottom=0.08, wspace=0.01)
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def render_section(parts: dict[str, cq.Workplane], path: Path) -> None:
    fig = plt.figure(figsize=(12, 8), dpi=150, facecolor="#F5F3EE")
    ax = fig.add_axes([0.30, 0.04, 0.68, 0.90], projection="3d", facecolor="#F5F3EE")
    ax.set_proj_type("ortho")
    ax.set_xlim(-18, 18)
    ax.set_ylim(D.foot_axis_y, D.foot_axis_y + 22)
    ax.set_zlim(-51, 22)
    ax.set_box_aspect((36, 22, 73))
    ax.view_init(elev=0, azim=-90)
    ax.set_axis_off()

    for name, color, opacity in [
        ("deck", COLORS["deck"], 0.18),
        ("bearing", COLORS["bearing"], 1.0),
        ("carrier", COLORS["carrier"], 1.0),
        ("cup", COLORS["cup"], 1.0),
        ("adapter", COLORS["adapter"], 1.0),
        ("horn", COLORS["horn"], 1.0),
        ("servo", COLORS["servo"], 0.82),
        ("screw", COLORS["metal"], 1.0),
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

    fig.text(0.026, 0.95, "AXIAL HALF-SECTION — BEARING / FASTENER ROLES", fontsize=20, weight="bold", color="#17333B")
    fig.text(0.026, 0.914, "Section passes through the feet axis; front of bird is up, SG90 is behind/below.", fontsize=10.5, color="#52646A")
    notes = [
        "Ø7 moving shaft / Ø7.6 stationary bore = 0.30 mm radial clearance",
        "8 mm bearing length + Ø18 root flange support the moving bird*",
        "Ø2.9 receiving pilot is intentionally undersized for thread engagement",
        "Ø3.4 cup pass-through is intentionally oversized for screw clearance",
        "Ø5.8 × 1.8 counterbore is provisional pending the actual screw head",
        "D-key carries torque; retention screw does not supply anti-rotation",
        "1.8 mm keyed-adapter engagement + 0.75 mm nose gap*",
        "SG90 envelope is coaxial but carries no enclosure/bird support load",
    ]
    for index, note in enumerate(notes):
        fig.text(
            0.026,
            0.83 - index * 0.063,
            note,
            fontsize=9.4,
            color="#243A42",
            bbox={"boxstyle": "round,pad=0.28", "facecolor": "white", "alpha": 0.91, "edgecolor": "#C9D0D0"},
        )
    fig.text(0.026, 0.10, "* PROVISIONAL — printed fits require a material/orientation-specific coupon", fontsize=10, color="#A13C32")
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def render_exploded(parts: dict[str, cq.Workplane], bird: tm.Trimesh, path: Path) -> None:
    fig = plt.figure(figsize=(12, 8), dpi=150, facecolor="#F5F3EE")
    ax = fig.add_axes([0.31, 0.03, 0.67, 0.91], projection="3d", facecolor="#F5F3EE")
    ax.set_proj_type("ortho")
    ax.set_xlim(-66, 66)
    ax.set_ylim(-56, 48)
    ax.set_zlim(-82, 46)
    ax.set_box_aspect((132, 104, 128))
    ax.view_init(elev=32, azim=-62)
    ax.set_axis_off()
    add_mesh(ax, moved_z(bird, 22.0), COLORS["bird"], 0.94)
    add_mesh(ax, moved_z(cq_mesh(parts["wing_retainer"]), 22.0), COLORS["metal"])
    add_mesh(ax, moved_z(cq_mesh(parts["carrier"]), 8.0), COLORS["carrier"])
    add_mesh(ax, moved_z(cq_mesh(parts["bearing"]), -5.0), COLORS["bearing"])
    add_mesh(ax, cq_mesh(parts["deck"]), COLORS["deck"], 0.16)
    add_mesh(ax, moved_z(cq_mesh(parts["cup"]), -15.0), COLORS["cup"])
    add_mesh(ax, moved_z(cq_mesh(parts["screw"]), -15.0), COLORS["metal"])
    add_mesh(ax, moved_z(cq_mesh(parts["adapter"]), -25.0), COLORS["adapter"])
    add_mesh(ax, moved_z(cq_mesh(parts["horn"]), -33.0), COLORS["horn"])
    add_mesh(ax, moved_z(cq_mesh(parts["servo"]), -42.0), COLORS["servo"], 0.82)

    fig.text(0.026, 0.95, "FOOT-PIVOT ASSEMBLY — EXPLODED", fontsize=20, weight="bold", color="#17333B")
    fig.text(0.026, 0.914, "Exploded offsets are illustrative. The archived bird is reference geometry, not rewritten.", fontsize=10.5, color="#52646A")
    notes = [
        "1  archived bird envelope + passive wing-retainer marker",
        "2  short moving foot carrier / perch / Ø7 shaft",
        "3  stationary enclosure bearing and root support",
        "4  D-keyed drive cup with Ø3.4 clearance + counterbore",
        "5  one-orientation adapter with undersized horn pilots",
        "6  horn with oversized pass-through holes",
        "7  sourced-size SG90 envelope; exact horn/spline still required",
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
    fig.text(0.026, 0.10, "NOT FOR PRINT — adapter, screw, horn, stop, and bird-attachment details require measurements", fontsize=9.8, color="#A13C32")
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def validate_and_export(parts: dict[str, cq.Workplane], bird: tm.Trimesh) -> None:
    printed = {
        "carrier": parts["carrier"],
        "bearing-block": parts["bearing"],
        "drive-cup": parts["cup"],
        "adapter": parts["adapter"],
        "horn": parts["horn"],
    }
    report = [
        "CANARY FOOT-PIVOT CONCEPT VALIDATION",
        "====================================",
        "",
        "Status: geometry-derived provisional concept; not approved for print.",
        "Generator: work/foot_pivot_concept.py",
        "",
        "SOLID / MESH EXPORT CHECKS",
    ]
    for name, part in printed.items():
        shape = solid(part)
        if not shape.isValid() or len(shape.Solids()) != 1:
            raise AssertionError((name, shape.isValid(), len(shape.Solids())))
        stl_path = OUT / f"foot-pivot-{name}.stl"
        cq.exporters.export(shape, str(stl_path), tolerance=0.02, angularTolerance=0.10)
        mesh = load_mesh(stl_path)
        if not mesh.is_watertight or not mesh.is_volume or mesh.body_count != 1:
            raise AssertionError((name, mesh.is_watertight, mesh.is_volume, mesh.body_count))
        box = shape.BoundingBox()
        report.append(
            f"- {name}: valid single solid; STL watertight={mesh.is_watertight}, "
            f"volume={mesh.is_volume}, bodies={mesh.body_count}; "
            f"bbox={box.xlen:.3f} × {box.ylen:.3f} × {box.zlen:.3f} mm"
        )

    carrier = solid(parts["carrier"])
    bearing = solid(parts["bearing"])
    cup = solid(parts["cup"])
    adapter = solid(parts["adapter"])
    horn = solid(parts["horn"])
    carrier_bearing = carrier.intersect(bearing).Volume()
    bearing_cup = bearing.intersect(cup).Volume()
    cup_adapter = cup.intersect(adapter).Volume()
    adapter_horn = adapter.intersect(horn).Volume()
    for name, value in {
        "carrier/bearing": carrier_bearing,
        "bearing/cup": bearing_cup,
        "cup/adapter": cup_adapter,
        "adapter/horn": adapter_horn,
    }.items():
        if value > 1e-6:
            raise AssertionError((name, value))

    radial_clearance = (D.bearing_bore_diameter - D.shaft_diameter) / 2
    if abs(radial_clearance - 0.30) > 1e-9:
        raise AssertionError(radial_clearance)
    if D.screw_clearance_diameter <= D.receiving_pilot_diameter:
        raise AssertionError("clearance hole must exceed receiving pilot")
    if D.render_motion_degrees > D.internal_stop_degrees:
        raise AssertionError("rendered motion exceeds stop envelope")

    bird_com = np.asarray(bird.center_mass)
    com_lever = float(np.linalg.norm(bird_com[:2] - AXIS[:2]))
    estimated_solid_pla_mass_kg = float(bird.volume * 1.24e-6)
    estimated_wall_moment_nm = estimated_solid_pla_mass_kg * 9.80665 * com_lever / 1000

    assembly = cq.Assembly(name="Canary short foot-pivot concept")
    archived = cq.importers.importStep(str(ROOT / "outputs" / "Canary - Assembled.step"))
    assembly.add(archived, name="Archived bird and passive wing", color=cq.Color(1.0, 0.80, 0.03))
    assembly.add(
        solid(parts["wing_retainer"]),
        name="Passive wing-retainer intent proxy",
        color=cq.Color(0.66, 0.68, 0.72),
    )
    assembly.add(carrier, name="Moving short foot carrier and perch", color=cq.Color(0.91, 0.48, 0.09))
    assembly.add(bearing, name="Stationary enclosure bearing", color=cq.Color(0.77, 0.79, 0.76))
    assembly.add(solid(parts["deck"]), name="Enclosure top proxy", color=cq.Color(0.80, 0.81, 0.78, 0.25))
    assembly.add(cup, name="D-keyed screw-retained drive cup", color=cq.Color(0.88, 0.29, 0.13))
    assembly.add(adapter, name="One-orientation adapter", color=cq.Color(0.02, 0.56, 0.53))
    assembly.add(horn, name="SG90 horn proxy", color=cq.Color(0.05, 0.29, 0.62))
    assembly.add(solid(parts["servo"]), name="SG90 sourced envelope", color=cq.Color(0.08, 0.43, 0.65))
    assembly.add(solid(parts["screw"]), name="Retainer screw envelope", color=cq.Color(0.66, 0.68, 0.72))
    step_path = OUT / "foot-pivot-concept.step"
    assembly.export(str(step_path))
    imported = cq.importers.importStep(str(step_path)).val()
    if not imported.isValid() or len(imported.Solids()) < 9:
        raise AssertionError((imported.isValid(), len(imported.Solids())))

    report.extend(
        [
            f"- STEP re-import: valid={imported.isValid()}, solids={len(imported.Solids())}",
            f"- Archived folded mesh: watertight={bird.is_watertight}, bodies={bird.body_count}, volume={bird.volume:.3f} mm³",
            "",
            "ZERO-OVERLAP CHECKS (assembled nominal geometry)",
            f"- moving carrier ↔ stationary bearing: {carrier_bearing:.6f} mm³",
            f"- stationary bearing ↔ drive cup: {bearing_cup:.6f} mm³",
            f"- drive cup ↔ adapter: {cup_adapter:.6f} mm³",
            f"- adapter ↔ horn: {adapter_horn:.6f} mm³",
            "- Result: no unintended overlap in the checked coaxial stack.",
            "- The carrier intentionally overlaps the archived bird attachment zone; final pockets/fusion are unresolved.",
            "",
            "PROVISIONAL MOTION / PRESENTATION",
            f"- Foot axis: ({D.foot_axis_x:.2f}, {D.foot_axis_y:.2f}) mm in archived bird XY, normal to the face",
            f"- Rendered motion: ±{D.render_motion_degrees:.1f}°",
            f"- Internal stop envelope: ±{D.internal_stop_degrees:.1f}°",
            f"- Perch: {D.perch_length:.2f} × Ø{D.perch_diameter:.2f} mm",
            f"- Two visible foot links: {D.visible_foot_length:.2f} mm long × {D.visible_foot_width:.2f} mm wide",
            "- No long external stalk is present.",
            "- The perch/carrier rotates with the bird in this first-pass interpretation.",
            "- The archived wing is passive; a screw-head/shaft proxy carries forward the prior retention intent.",
            "- The proxy does not rewrite or validate the archived bayonet geometry in this isolated concept.",
            "",
            "BEARING / DRIVE / FASTENER ROLES",
            f"- Moving shaft / stationary bore: Ø{D.shaft_diameter:.2f} / Ø{D.bearing_bore_diameter:.2f} mm",
            f"- Nominal radial bearing clearance: {radial_clearance:.2f} mm/side",
            f"- Stationary bearing length: {D.bearing_length:.2f} mm",
            f"- Root support flange: Ø{D.root_flange_diameter:.2f} × {D.root_flange_thickness:.2f} mm",
            f"- Root-flange axial running gap: {D.bearing_to_flange_axial_gap:.2f} mm",
            f"- Drive cup / bearing axial gap: {D.cup_to_bearing_gap:.2f} mm",
            f"- Receiving/thread pilot in moving carrier: Ø{D.receiving_pilot_diameter:.2f} mm (undersized role)",
            f"- Retainer screw pass-through in drive cup: Ø{D.screw_clearance_diameter:.2f} mm (oversized role)",
            f"- Counterbore: Ø{D.counterbore_diameter:.2f} × {D.counterbore_depth:.2f} mm",
            f"- Shaft/cup D-key engagement: {D.shaft_key_engagement:.2f} mm with {D.shaft_key_clearance:.2f} mm nominal profile clearance",
            f"- Adapter engagement / nose gap: {D.adapter_engagement:.2f} / {D.adapter_nose_gap:.2f} mm",
            f"- Adapter horn receiving pilots: Ø{D.horn_receiving_pilot_diameter:.2f} mm",
            f"- Horn screw pass-through holes: Ø{D.horn_pass_diameter:.2f} mm",
            "- The stationary enclosure bearing and root flange carry structural support; the SG90 does not.",
            "",
            "LOAD CONTEXT — NOT A MOTOR VALIDATION",
            f"- Archived bird center of mass from folded mesh: ({bird_com[0]:.3f}, {bird_com[1]:.3f}, {bird_com[2]:.3f}) mm",
            f"- Bird COM-to-foot-axis in-plane lever: {com_lever:.2f} mm",
            f"- Solid-PLA mass illustration at 1.24 g/cm³: {estimated_solid_pla_mass_kg * 1000:.1f} g",
            f"- Corresponding static wall-plane gravity moment illustration: {estimated_wall_moment_nm:.4f} N·m",
            "- Horizontal mounting has approximately zero gravity moment about the vertical servo axis.",
            "- Actual mass/infill, acceleration, duty cycle, backlash, friction, stops, and SG90 torque require measurement.",
            "",
            "UNVALIDATED",
            "- Bird-to-carrier attachment, printed thread formation, screw/head standard, counterbore fit, and access.",
            "- Adapter press fit, material shrink, horn/spline geometry, bearing wear, noise, and fatigue.",
            "- Internal stop construction, real balance, servo current/power integrity, and physical fit.",
        ]
    )
    (OUT / "foot-pivot-validation.txt").write_text("\n".join(report) + "\n", encoding="utf-8", newline="\n")


def main() -> None:
    parts = {
        "carrier": make_carrier(),
        "bearing": make_bearing_block(),
        "cup": make_drive_cup(),
        "adapter": make_adapter(),
        "horn": make_horn(),
        "servo": make_servo_proxy(),
        "deck": make_deck_proxy(),
        "screw": make_retainer_screw(),
        "wing_retainer": make_passive_wing_retainer_proxy(),
    }
    bird = load_mesh(ROOT / "work" / "folded.stl")
    validate_and_export(parts, bird)
    render_assembled(parts, bird, OUT / "foot-pivot-assembled.png")
    render_motion(parts, bird, OUT / "foot-pivot-motion.png")
    render_section(parts, OUT / "foot-pivot-section.png")
    render_exploded(parts, bird, OUT / "foot-pivot-exploded.png")
    print("wrote foot-pivot concept outputs to", OUT)


if __name__ == "__main__":
    main()
