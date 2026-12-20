"""Build and render a provisional Canary integral body/foot-pivot concept.

The archived bird body is fused with the short coaxial pivot rod, hidden drive
web, circular nub, and two same-plane toe arcs as one continuous printable
driven solid.  The wing remains a separate free shoulder part.  A stationary
enclosure bearing, one-orientation drive cup, adapter, horn, and SG90
envelope complete the centered drive stack.  All new fit, stop, fastener, and
load dimensions are visualization assumptions pending hardware measurement
and a physical print test.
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

    # User-directed fastener convention.
    receiving_pilot_diameter: float = 2.9
    screw_clearance_diameter: float = 3.4

    # Provisional coaxial foot-stick presentation.  The stick runs front/back
    # along the rotation axis and therefore appears circular in the front view.
    # Latest user correction: the visible perch is one ultra-thin front-plane
    # circle, not a projecting stick.  The nub sits entirely in front of the
    # active wing's front with at least 0.5 mm axial running clearance.  Its
    # 1.0 mm thickness, rather than its absolute z position, controls the short
    # end-on appearance.
    foot_stick_axial_length: float = 1.0
    foot_stick_diameter: float = 5.0
    foot_stick_front_z: float = 18.15
    foot_stem_diameter: float = 5.0
    foot_stem_back_z: float = 0.6
    foot_stem_front_setback: float = 0.8
    minimum_free_wing_clearance: float = 0.5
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
    root_flange_diameter: float = 16.5
    root_flange_thickness: float = 1.5

    # Provisional bearing / drive stack.
    bearing_length: float = 8.0
    bearing_outer_diameter: float = 18.0
    bearing_mount_flange_diameter: float = 24.0
    bearing_mount_flange_thickness: float = 1.8
    bearing_to_flange_axial_gap: float = 0.20
    cup_to_bearing_gap: float = 0.20
    drive_profile_diameter: float = 6.8
    drive_profile_flat_x: float = 2.2
    drive_profile_clearance: float = 0.15
    drive_profile_engagement: float = 1.0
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


def make_body_drive_receiving_pilot() -> cq.Workplane:
    """Undersized Ø2.9 thread-forming pilot through the integral drive shaft."""

    bearing_front = -1.8
    bearing_back = bearing_front - D.bearing_length
    cup_front = bearing_back - D.cup_to_bearing_gap
    return (
        at_axis(cup_front - D.drive_profile_engagement - 0.2)
        .circle(D.receiving_pilot_diameter / 2)
        .extrude(D.bearing_length + D.drive_profile_engagement + D.root_flange_thickness + 3.4)
    )


def make_integral_drive_core() -> cq.Workplane:
    """Construction core fused into the bird body; never a separate print."""

    # The shaft runs in the stationary 7.6 mm bore.  Its one-orientation rear
    # profile transmits torque geometrically; the axial screw only retains cup.
    bearing_front = -1.8
    bearing_back = bearing_front - D.bearing_length
    shaft_back = bearing_back - 0.05
    shaft_front = -1.45
    shaft = at_axis(shaft_back).circle(D.shaft_diameter / 2).extrude(shaft_front - shaft_back)
    cup_front = bearing_back - D.cup_to_bearing_gap
    servo_coupling = d_prism(
        D.drive_profile_diameter,
        D.drive_profile_flat_x,
        cup_front - D.drive_profile_engagement,
        D.drive_profile_engagement + D.cup_to_bearing_gap + 0.05,
    )

    flange_front = -D.bearing_to_flange_axial_gap
    flange_back = flange_front - D.root_flange_thickness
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

    # A hidden round stem carries the body load directly back to the hub while
    # keeping every foot feature concentric with the drive axis.  It overlaps
    # both toe arcs radially, making one rigid core before it is fused into the
    # archived body as the final printable body/pivot solid.
    stem = (
        at_axis(D.foot_stem_back_z)
        .circle(D.foot_stem_diameter / 2)
        .extrude(
            D.foot_stick_front_z
            - D.foot_stem_back_z
            - D.foot_stem_front_setback
        )
    )

    # Two upper-left / upper-right annular-sector toes share the same ultra-thin
    # front plane as the circular nub.  They read as two little feet hugging a
    # rod rather than as full rings stacked along the rotation axis.
    right_foot = annular_sector(
        D.foot_collar_outer_diameter,
        D.foot_collar_inner_diameter,
        D.right_toe_start_degrees,
        D.right_toe_end_degrees,
        D.foot_toe_back_z,
        D.foot_collar_axial_width,
    )
    left_foot = annular_sector(
        D.foot_collar_outer_diameter,
        D.foot_collar_inner_diameter,
        D.left_toe_start_degrees,
        D.left_toe_end_degrees,
        D.foot_toe_back_z,
        D.foot_collar_axial_width,
    )
    feet = right_foot.union(left_foot)

    # This ultra-thin front nub is coaxial with the Z rotation axis.  Its axial
    # length is far smaller than its diameter, so it reads as a circle rather
    # than a perch or stalk in the bird-facing view.
    foot_stick_back = D.foot_stick_front_z - D.foot_stick_axial_length
    foot_stick = (
        at_axis(foot_stick_back)
        .circle(D.foot_stick_diameter / 2)
        .extrude(D.foot_stick_axial_length)
        .faces(">Z")
        .edges()
        .chamfer(0.35)
    )

    drive_core = (
        shaft
        .union(servo_coupling)
        .union(flange)
        .union(hub)
        .union(integral_web)
        .union(stem)
        .union(feet)
        .union(foot_stick)
    )
    return drive_core.cut(make_body_drive_receiving_pilot())


def make_visible_foot_feature_components() -> dict[str, cq.Workplane]:
    """Return the exact compact rod/feet roles used for clearance and close-up views."""

    rod_back = D.foot_stick_front_z - D.foot_stick_axial_length
    rod = (
        at_axis(rod_back)
        .circle(D.foot_stick_diameter / 2)
        .extrude(D.foot_stick_axial_length)
        .faces(">Z")
        .edges()
        .chamfer(0.35)
    )
    stem_front = D.foot_stick_front_z - D.foot_stem_front_setback
    stem = at_axis(rod_back).circle(D.foot_stem_diameter / 2).extrude(
        stem_front - rod_back
    )
    right_foot = annular_sector(
        D.foot_collar_outer_diameter,
        D.foot_collar_inner_diameter,
        D.right_toe_start_degrees,
        D.right_toe_end_degrees,
        D.foot_toe_back_z,
        D.foot_collar_axial_width,
    )
    left_foot = annular_sector(
        D.foot_collar_outer_diameter,
        D.foot_collar_inner_diameter,
        D.left_toe_start_degrees,
        D.left_toe_end_degrees,
        D.foot_toe_back_z,
        D.foot_collar_axial_width,
    )
    fused = stem.union(rod).union(right_foot).union(left_foot)
    return {
        "fused": fused,
        "stem": stem,
        "rod": rod,
        "right-foot": right_foot,
        "left-foot": left_foot,
    }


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
    drive_socket = d_prism(
        D.drive_profile_diameter + 2 * D.drive_profile_clearance,
        D.drive_profile_flat_x + D.drive_profile_clearance,
        p["cup_front"] - D.drive_profile_engagement - 0.05,
        D.drive_profile_engagement + 0.15,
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
    return cup.cut(drive_socket.union(pass_through).union(counterbore).union(adapter_pocket))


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
    pilot_shape = solid(make_body_drive_receiving_pilot())
    pilot_refill_volume = float(raw_union.intersect(pilot_shape).Volume())
    integral_body = raw_union.cut(pilot_shape).clean()
    if not integral_body.isValid() or len(integral_body.Solids()) != 1:
        raise AssertionError(
            ("integral body drive", integral_body.isValid(), len(integral_body.Solids()))
        )
    expected_volume = raw_union.Volume() - pilot_refill_volume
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
    visible_features = solid(parts["foot_features"])
    drive_core_static_box = drive_core.BoundingBox()
    feature_static_box = visible_features.BoundingBox()
    wing_static_box = wing_shape.BoundingBox()
    drive_core_clearances: list[tuple[float, float]] = []
    feature_clearances: list[tuple[float, float]] = []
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
        if feature_lower_bound > 0:
            # AABB separation is a conservative lower bound.  Here the visible
            # nub/toes sit in a front z plane, so this invariant proves they
            # cannot hit the wing at any sampled XY pose.
            feature_distance = feature_lower_bound
            feature_overlap = 0.0
        else:
            feature_distance = float(feature_pose.distance(wing_pose))
            feature_overlap = (
                0.0
                if feature_distance > 1e-6
                else float(feature_pose.intersect(wing_pose).Volume())
            )
        drive_core_clearances.append((drive_core_distance, angle))
        feature_clearances.append((feature_distance, angle))
        drive_core_overlaps.append((drive_core_overlap, angle))
        integral_body_overlaps.append(
            (float(integral_body_pose.intersect(wing_pose).Volume()), angle)
        )
        feature_overlaps.append((feature_overlap, angle))
        if sample_index == 1 or sample_index % 10 == 0 or sample_index == sample_count:
            print(
                f"clearance sweep {sample_index:02d}/{sample_count}: body={angle:+.1f}° "
                f"integral-core={drive_core_distance:.3f} mm visible={feature_distance:.3f} mm",
                flush=True,
            )

    drive_core_minimum, drive_core_minimum_angle = min(drive_core_clearances)
    feature_minimum, feature_minimum_angle = min(feature_clearances)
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
    add_mesh(ax, cq_mesh(parts["bearing"]), COLORS["bearing"], 0.78)
    add_mesh(ax, cq_mesh(parts["servo"]), COLORS["servo"], 0.74)
    add_mesh(ax, cq_mesh(parts["horn"]), COLORS["horn"])
    add_mesh(ax, cq_mesh(parts["adapter"]), COLORS["adapter"])
    add_mesh(ax, cq_mesh(parts["cup"]), COLORS["cup"])
    # The supplied body mesh already includes the foot pivot, hidden web, and
    # drive shaft as one fused CAD solid.
    add_mesh(ax, body, COLORS["body"], 0.95)
    add_mesh(ax, wing, COLORS["wing"], 0.98)
    add_mesh(ax, cq_mesh(parts["free_wing_retainer"]), COLORS["metal"])
    add_mesh(ax, cq_mesh(parts["free_wing_screw"]), COLORS["metal"])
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
        "4  WING is separate and free on the active round Ø7 / Ø7.6 bearing",
        "5  round wing retainer leaves 0.55 mm no-clamp axial gap*",
        "6  base center = bearing = body drive = servo shaft = circular-nub center",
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
        ax.set_zlim(14.4, 18.5)
        ax.set_box_aspect((10.4, 10.4, 4.1))
        ax.view_init(elev=elev, azim=azim)
        ax.set_axis_off()
        add_mesh(ax, cq_mesh(roles["stem"]), "#C97520", 0.72)
        add_mesh(ax, cq_mesh(roles["rod"]), "#82552D", 1.0)
        add_mesh(ax, cq_mesh(roles["right-foot"]), "#E69B22", 1.0)
        add_mesh(ax, cq_mesh(roles["left-foot"]), "#F4C43B", 1.0)
        ax.scatter(
            [D.foot_axis_x],
            [D.foot_axis_y],
            [D.foot_stick_front_z + 0.02],
            s=54,
            c=COLORS["axis"],
            marker="+",
            linewidths=1.6,
            depthshade=False,
        )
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
            f"free-wing sweep: {int(clearance['samples'])} samples over ±{D.internal_stop_degrees:.0f}°; "
            f"minimum visible-feature clearance {float(clearance['features-minimum']):.2f} mm"
        ),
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
    role_meshes = {name: cq_mesh(shape) for name, shape in roles.items() if name != "fused"}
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
                "dark circle = nub · gold arcs = feet · hidden stem omitted",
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
        ("deck", COLORS["deck"], 0.18),
        ("bearing", COLORS["bearing"], 1.0),
        ("integral_body", COLORS["body"], 1.0),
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
    ax.text2D(0.5, 0.98, "BODY DRIVE — ONE-ORIENTATION", transform=ax.transAxes, ha="center", va="top", fontsize=12, weight="bold", color="#17333B")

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
        ("shoulder_body_actual", COLORS["body"], 0.82),
        ("shoulder_wing_actual", COLORS["wing"], 1.0),
        ("free_wing_retainer", COLORS["metal"], 1.0),
        ("free_wing_screw", COLORS["metal"], 1.0),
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
        "BODY DRIVEN",
        "Base center / bearing / Ø7 body shaft / round nub + toe arcs / SG90: 0.000 mm offset",
        (
            f"Integral foot-drive core clears wing by ≥{float(clearance['drive-core-minimum']):.2f} mm; "
            f"visible nub/toes by ≥{float(clearance['features-minimum']):.2f} mm "
            f"({int(clearance['samples'])} poses over ±{D.internal_stop_degrees:.0f}°)"
        ),
        (
            f"Visible nub/toes z{D.foot_toe_back_z:.1f}–{D.foot_stick_front_z:.1f}; "
            f"wing front z{float(clearance['wing-zmax']):.2f}; axial gap "
            f"{D.foot_toe_back_z - float(clearance['wing-zmax']):.2f} mm"
        ),
        "Non-round servo profile carries torque; Ø2.9 pilot receives retention screw",
        "Foot drive cup uses separate Ø3.4 pass-through + Ø5.8 counterbore*",
        "WING FREE",
        "ACTUAL round Ø7 shaft / Ø7.6 body bore; NO KEY AT WING",
        "Ø14 countersunk retainer + flat-head screw leave 0.55 mm body gap*",
        "Wing bearing is not clamped and receives no servo torque",
    ]
    for index, note in enumerate(notes):
        fig.text(
            0.026,
            0.82 - index * 0.072,
            note,
            fontsize=9.3 if index not in (0, 6) else 10.5,
            weight="bold" if index in (0, 6) else "normal",
            color="#243A42",
            bbox={"boxstyle": "round,pad=0.28", "facecolor": "white", "alpha": 0.91, "edgecolor": "#C9D0D0"},
        )
    fig.text(0.026, 0.10, "* PROVISIONAL — printed fits require a material/orientation-specific coupon", fontsize=10, color="#A13C32")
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
    add_mesh(ax, moved_z(wing, 34.0), COLORS["wing"], 0.98)
    add_mesh(ax, moved_z(cq_mesh(parts["free_wing_retainer"]), 34.0), COLORS["metal"])
    add_mesh(ax, moved_z(cq_mesh(parts["free_wing_screw"]), 34.0), COLORS["metal"])
    add_mesh(ax, moved_z(body, 20.0), COLORS["body"], 0.95)
    add_mesh(ax, moved_z(cq_mesh(parts["bearing"]), -5.0), COLORS["bearing"])
    add_mesh(ax, cq_mesh(parts["deck"]), COLORS["deck"], 0.16)
    add_mesh(ax, moved_z(cq_mesh(parts["cup"]), -15.0), COLORS["cup"])
    add_mesh(ax, moved_z(cq_mesh(parts["screw"]), -15.0), COLORS["metal"])
    add_mesh(ax, moved_z(cq_mesh(parts["adapter"]), -25.0), COLORS["adapter"])
    add_mesh(ax, moved_z(cq_mesh(parts["horn"]), -33.0), COLORS["horn"])
    add_mesh(ax, moved_z(cq_mesh(parts["servo"]), -42.0), COLORS["servo"], 0.82)

    fig.text(0.026, 0.95, "BODY DRIVE + FREE WING — EXPLODED", fontsize=20, weight="bold", color="#17333B")
    fig.text(0.026, 0.914, "The body/pivot stays whole; only the approved +8% free wing and drive-stack parts separate.", fontsize=10.5, color="#52646A")
    notes = [
        "1  WING FREE: separate approved +8% wing + round retainer/screw",
        "2  BODY DRIVEN: body + web + pivot rod + feet are ONE printed solid",
        "3  integral ultra-thin round nub + two circular toe arcs / Ø7 drive shaft",
        "4  stationary base-center bearing and root support",
        "5  one-orientation body drive cup with Ø3.4 clearance + counterbore",
        "6  one-orientation foot adapter + SG90 horn",
        "7  SG90 output / all foot-drive centers exactly at base center",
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
    fig.text(0.026, 0.10, "PROVISIONAL — web strength, adapter, screw, horn, stops, and physical fits require test prints", fontsize=9.8, color="#A13C32")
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
        ("integral_body", COLORS["body"], 1.0),
        ("bearing", COLORS["bearing"], 1.0),
        ("cup", COLORS["cup"], 1.0),
        ("adapter", COLORS["adapter"], 1.0),
        ("horn", COLORS["horn"], 1.0),
        ("servo", COLORS["servo"], 0.80),
        ("screw", COLORS["metal"], 1.0),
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
        "yellow body/web/Ø7 shaft = one solid\none-orientation profile engages cup · Ø2.9 pilot stays in body/rod",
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
    separated.set_title("ONLY THE WING SEPARATES", fontsize=12, weight="bold", color="#17333B")
    separated.text2D(
        0.5,
        0.03,
        "free wing + retainer lift away\nno servo torque crosses the shoulder bearing",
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
    archived_body_mesh = archived["body_mesh"]
    integral_body_mesh = archived["integral_body_mesh"]
    wing_mesh = archived["wing_mesh"]
    archived_body_shape = archived["body_shape"]
    integral_body_shape = archived["integral_body_shape"]
    wing_shape = archived["wing_shape"]
    joining_overlap = float(archived["integral_joining_overlap"])
    wing_source_label = str(archived.get("wing_source_label", "active free wing"))
    if (
        not isinstance(archived_body_mesh, tm.Trimesh)
        or not isinstance(integral_body_mesh, tm.Trimesh)
        or not isinstance(wing_mesh, tm.Trimesh)
    ):
        raise TypeError("component mesh type")
    if (
        not isinstance(archived_body_shape, cq.Shape)
        or not isinstance(integral_body_shape, cq.Shape)
        or not isinstance(wing_shape, cq.Shape)
    ):
        raise TypeError("archived component shape type")

    printed = {
        "integral-body-drive": integral_body_shape,
        "bearing-block": parts["bearing"],
        "drive-cup": parts["cup"],
        "adapter": parts["adapter"],
        "horn": parts["horn"],
        "wing-retainer": parts["free_wing_retainer"],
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

    drive_core = solid(parts["drive_core"])
    bearing = solid(parts["bearing"])
    cup = solid(parts["cup"])
    adapter = solid(parts["adapter"])
    horn = solid(parts["horn"])
    drive_core_box = drive_core.BoundingBox()
    wing_box = wing_shape.BoundingBox()
    stem_front_z = D.foot_stick_front_z - D.foot_stem_front_setback
    integral_body_bearing = integral_body_shape.intersect(bearing).Volume()
    bearing_cup = bearing.intersect(cup).Volume()
    cup_adapter = cup.intersect(adapter).Volume()
    adapter_horn = adapter.intersect(horn).Volume()
    for name, value in {
        "integral body-drive/bearing": integral_body_bearing,
        "bearing/cup": bearing_cup,
        "cup/adapter": cup_adapter,
        "adapter/horn": adapter_horn,
    }.items():
        if value > 1e-6:
            raise AssertionError((name, value))
    if joining_overlap <= 1.0:
        raise AssertionError(("integral body/web seam", joining_overlap))
    if float(clearance["drive-core-minimum"]) + 1e-6 < D.minimum_free_wing_clearance:
        raise AssertionError(
            (
                "integral drive-core/free-wing clearance below constraint",
                clearance["drive-core-minimum"],
                D.minimum_free_wing_clearance,
            )
        )
    if float(clearance["integral-body-maximum-overlap"]) > 1e-6:
        raise AssertionError(
            ("integral body/free-wing overlap", clearance["integral-body-maximum-overlap"])
        )
    if float(clearance["features-minimum"]) + 1e-6 < D.minimum_free_wing_clearance:
        raise AssertionError(
            (
                "visible foot/free-wing clearance below constraint",
                clearance["features-minimum"],
                D.minimum_free_wing_clearance,
            )
        )

    radial_clearance = (D.bearing_bore_diameter - D.shaft_diameter) / 2
    if abs(radial_clearance - 0.30) > 1e-9:
        raise AssertionError(radial_clearance)
    if D.screw_clearance_diameter <= D.receiving_pilot_diameter:
        raise AssertionError("clearance hole must exceed receiving pilot")
    if D.render_motion_degrees > D.internal_stop_degrees:
        raise AssertionError("rendered motion exceeds stop envelope")
    toe_stem_overlap = (D.foot_stem_diameter - D.foot_collar_inner_diameter) / 2
    if toe_stem_overlap <= 0:
        raise AssertionError("circular toe arcs must overlap the rigid stem")
    right_toe_span = D.right_toe_end_degrees - D.right_toe_start_degrees
    left_toe_span = D.left_toe_end_degrees - D.left_toe_start_degrees
    toe_angular_gap = D.left_toe_start_degrees - D.right_toe_end_degrees
    if right_toe_span <= 0 or left_toe_span <= 0 or toe_angular_gap <= 0:
        raise AssertionError((right_toe_span, left_toe_span, toe_angular_gap))
    rod_projection = D.foot_stick_front_z - wing_box.zmax
    rod_aspect = D.foot_stick_axial_length / D.foot_stick_diameter
    rod_to_collar_radial_overlap = (
        D.foot_stick_diameter - D.foot_collar_inner_diameter
    ) / 2
    toe_front = D.foot_toe_back_z + D.foot_collar_axial_width
    if not 0 < rod_projection <= 1.6 + 1e-9:
        raise AssertionError(("rod projection", rod_projection))
    if rod_aspect >= 1.0:
        raise AssertionError(("rod must read as an end-on circle", rod_aspect))
    if rod_to_collar_radial_overlap <= 0:
        raise AssertionError(("rod/collar radial overlap", rod_to_collar_radial_overlap))
    if abs(D.foot_stick_front_z - toe_front) > 1e-9:
        raise AssertionError(("nub and toe arcs must share one front plane", toe_front))
    visible_axial_gap = D.foot_toe_back_z - wing_box.zmax
    if visible_axial_gap + 1e-9 < D.minimum_free_wing_clearance:
        raise AssertionError(
            (
                "visible foot axial gap below constraint",
                visible_axial_gap,
                D.minimum_free_wing_clearance,
            )
        )

    # Every item below must resolve to the exact geometric base center.
    coaxial_points = {
        "circular-base center": np.asarray((0.0, 0.0)),
        "stationary foot bearing": np.asarray((D.foot_axis_x, D.foot_axis_y)),
        "rigid body-drive shaft": np.asarray((D.foot_axis_x, D.foot_axis_y)),
        "round nub and circular toe arcs": np.asarray((D.foot_axis_x, D.foot_axis_y)),
        "drive cup / adapter / horn": np.asarray((D.foot_axis_x, D.foot_axis_y)),
        "SG90 output shaft": np.asarray((D.foot_axis_x, D.foot_axis_y)),
        "translated bird foot axis": np.asarray(
            (
                D.bird_foot_axis_local_x + BIRD_SHIFT[0],
                D.bird_foot_axis_local_y + BIRD_SHIFT[1],
            )
        ),
    }
    coaxial_offsets = {
        name: float(np.linalg.norm(point)) for name, point in coaxial_points.items()
    }
    if any(value > 1e-9 for value in coaxial_offsets.values()):
        raise AssertionError(coaxial_offsets)

    # Kinematics: body rotates with servo; free wing receives translation only.
    pose_checks: list[tuple[float, np.ndarray, float, float, float]] = []
    for angle in (-D.render_motion_degrees, 0.0, D.render_motion_degrees):
        body_pose = integral_body_shape.rotate((0, 0, 0), (0, 0, 1), angle)
        shoulder = shoulder_position(angle)
        delta = shoulder - SHOULDER_NEUTRAL
        wing_pose = wing_shape.translate(tuple(delta))
        # Body shoulder and translated wing shoulder are the same point by two
        # independent constructions; report the numerical residual explicitly.
        theta = math.radians(angle)
        body_shoulder = np.asarray(
            (
                math.cos(theta) * SHOULDER_NEUTRAL[0] - math.sin(theta) * SHOULDER_NEUTRAL[1],
                math.sin(theta) * SHOULDER_NEUTRAL[0] + math.cos(theta) * SHOULDER_NEUTRAL[1],
                0.0,
            )
        )
        wing_shoulder = SHOULDER_NEUTRAL + delta
        alignment_error = float(np.linalg.norm(body_shoulder - wing_shoulder))
        intersection = float(body_pose.intersect(wing_pose).Volume())
        wing_absolute_angle = 0.0
        relative_wing_angle = wing_absolute_angle - angle
        if alignment_error > 1e-9 or intersection > 1e-6 or abs(wing_absolute_angle) > 1e-12:
            raise AssertionError((angle, alignment_error, intersection, wing_absolute_angle))
        pose_checks.append((angle, shoulder, alignment_error, intersection, relative_wing_angle))

    body_back_z = float(archived_body_mesh.bounds[0, 2])
    retainer_front_z = -D.free_wing_axial_gap
    measured_no_clamp_gap = body_back_z - retainer_front_z
    if abs(measured_no_clamp_gap - D.free_wing_axial_gap) > 1e-5:
        raise AssertionError(measured_no_clamp_gap)

    # Validate the actual exported wing joint, retainer, and screw envelope.
    # These checks deliberately avoid the clean shoulder proxies used by an
    # earlier render so a hidden lug or keyway cannot pass validation.
    free_retainer = solid(parts["free_wing_retainer"])
    free_screw = solid(parts["free_wing_screw"])
    retainer_body_overlap = float(free_retainer.intersect(archived_body_shape).Volume())
    retainer_body_distance = float(free_retainer.distance(archived_body_shape))
    retainer_wing_distance = float(free_retainer.distance(wing_shape))
    retainer_screw_overlap = float(free_retainer.intersect(free_screw).Volume())
    screw_wing_thread_interference = float(free_screw.intersect(wing_shape).Volume())
    retainer_box = free_retainer.BoundingBox()
    screw_box = free_screw.BoundingBox()
    # The retainer's outer-edge chamfer can move its mathematical bounding-box
    # minimum by a few microns, so compare the screw head against the authored
    # rear-face datum rather than that incidental extremum.
    retainer_back_datum = -D.free_wing_axial_gap - D.free_wing_retainer_thickness
    screw_head_flush_error = abs(retainer_back_datum - screw_box.zmin)
    if retainer_body_overlap > 1e-6:
        raise AssertionError(("free-wing retainer/body overlap", retainer_body_overlap))
    if abs(retainer_body_distance - D.free_wing_axial_gap) > 1e-5:
        raise AssertionError(("free-wing retainer/body distance", retainer_body_distance))
    if retainer_wing_distance > 1e-6:
        raise AssertionError(("retainer must bottom on wing shaft", retainer_wing_distance))
    if retainer_screw_overlap > 1e-6:
        raise AssertionError(("flat-head screw/retainer interference", retainer_screw_overlap))
    if screw_head_flush_error > 1e-5:
        raise AssertionError(("flat-head screw flush error", screw_head_flush_error))
    if screw_wing_thread_interference <= 0:
        raise AssertionError("undersized wing pilot must engage the screw envelope")

    shoulder_x, shoulder_y = SHOULDER_NEUTRAL[:2]
    wing_pilot_probe = (
        at_point(shoulder_x, shoulder_y, WING_PILOT_BACK_Z)
        .circle(WING_PILOT_DIAMETER / 2)
        .extrude(WING_PILOT_FRONT_Z - WING_PILOT_BACK_Z)
        .val()
    )
    body_bore_probe = (
        at_point(shoulder_x, shoulder_y, -0.5)
        .circle(BODY_BORE_DIAMETER / 2)
        .extrude(H + 1.0)
        .val()
    )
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

    assembly = cq.Assembly(name="Canary circular-foot pivot concept")
    assembly.add(integral_body_shape, name="BODY + PIVOT DRIVEN - one continuous printed solid", color=cq.Color(1.0, 0.80, 0.03))
    assembly.add(wing_shape, name=f"WING FREE - {wing_source_label}", color=cq.Color(0.93, 0.60, 0.03))
    assembly.add(solid(parts["free_wing_retainer"]), name="Enlarged circular free-wing retainer with countersink", color=cq.Color(0.66, 0.68, 0.72))
    assembly.add(solid(parts["free_wing_screw"]), name="Flush flat-head free-wing screw envelope", color=cq.Color(0.58, 0.60, 0.64))
    assembly.add(bearing, name="Stationary enclosure bearing", color=cq.Color(0.77, 0.79, 0.76))
    assembly.add(solid(parts["deck"]), name="Enclosure top proxy", color=cq.Color(0.80, 0.81, 0.78, 0.25))
    assembly.add(cup, name="One-orientation screw-retained drive cup", color=cq.Color(0.88, 0.29, 0.13))
    assembly.add(adapter, name="One-orientation adapter", color=cq.Color(0.02, 0.56, 0.53))
    assembly.add(horn, name="SG90 horn proxy", color=cq.Color(0.05, 0.29, 0.62))
    assembly.add(solid(parts["servo"]), name="SG90 sourced envelope", color=cq.Color(0.08, 0.43, 0.65))
    assembly.add(solid(parts["screw"]), name="Retainer screw envelope", color=cq.Color(0.66, 0.68, 0.72))
    step_path = OUT / "foot-pivot-concept.step"
    assembly.export(str(step_path))
    imported = cq.importers.importStep(str(step_path)).val()
    if not imported.isValid() or len(imported.Solids()) != 11:
        raise AssertionError((imported.isValid(), len(imported.Solids())))

    report.extend(
        [
            f"- STEP re-import: valid={imported.isValid()}, solids={len(imported.Solids())}",
            f"- Active circular-bore body BRep mesh before union: watertight={archived_body_mesh.is_watertight}, bodies={archived_body_mesh.body_count}, extents={archived_body_mesh.extents[0]:.3f} × {archived_body_mesh.extents[1]:.3f} × {archived_body_mesh.extents[2]:.3f} mm",
            f"- Integral body/pivot mesh: watertight={integral_body_mesh.is_watertight}, bodies={integral_body_mesh.body_count}, extents={integral_body_mesh.extents[0]:.3f} × {integral_body_mesh.extents[1]:.3f} × {integral_body_mesh.extents[2]:.3f} mm",
            f"- {wing_source_label}: watertight={wing_mesh.is_watertight}, bodies={wing_mesh.body_count}, extents={wing_mesh.extents[0]:.3f} × {wing_mesh.extents[1]:.3f} × {wing_mesh.extents[2]:.3f} mm",
            "- Kinematics keep one integral body/pivot shape and one separate free-wing shape; the active wing is aligned to the unchanged archived shoulder center.",
            "- Archived bird body scale is unchanged; the active free-wing face is uniformly enlarged by 8% in-plane.",
            "",
            "ZERO-OVERLAP CHECKS (assembled nominal geometry)",
            f"- integral moving body-drive ↔ stationary bearing: {integral_body_bearing:.6f} mm³",
            f"- stationary bearing ↔ drive cup: {bearing_cup:.6f} mm³",
            f"- drive cup ↔ adapter: {cup_adapter:.6f} mm³",
            f"- adapter ↔ horn: {adapter_horn:.6f} mm³",
            "- Result: no unintended overlap in the checked coaxial stack.",
            f"- Pre-union integral web ↔ archived body seam overlap: {joining_overlap:.6f} mm³.",
            "- Post-union result: body, web, shaft, nub, and toe arcs are one valid solid; no detachable body/pivot interface remains.",
            "",
            "COAXIALITY — ALL REFERENCED TO CIRCULAR-BASE CENTER (0, 0)",
            *[f"- {name}: offset={value:.3f} mm" for name, value in coaxial_offsets.items()],
            "- Result: round-nub/toe center, foot pivot, bearing, body drive, drive cup, horn, SG90 shaft, and base center are one line.",
            "",
            "BODY-DRIVEN / WING-FREE KINEMATICS",
            f"- Bird local foot axis ({D.bird_foot_axis_local_x:.3f}, {D.bird_foot_axis_local_y:.3f}) is translated by ({BIRD_SHIFT[0]:.3f}, {BIRD_SHIFT[1]:.3f}) mm to base center.",
            f"- Neutral shoulder center after translation: ({SHOULDER_NEUTRAL[0]:.6f}, {SHOULDER_NEUTRAL[1]:.6f}) mm",
            *[
                (
                    f"- body={angle:+.1f}°: shoulder=({point[0]:.6f}, {point[1]:.6f}) mm; "
                    f"body/wing shoulder error={error:.9f} mm; body/wing intersection={intersection:.6f} mm³; "
                    f"wing absolute angle=0.0°; relative wing angle={relative:+.1f}°"
                )
                for angle, point, error, intersection, relative in pose_checks
            ],
            "- BODY is rigidly coupled to the one-orientation foot drive and follows the SG90.",
            "- WING receives pure shoulder translation only; it is not rotated by the body/servo transform.",
            "",
            "DENSE INTEGRAL BODY-DRIVE / ROUND-NUB / TOE-ARC ↔ FREE-WING CLEARANCE",
            f"- Required minimum modeled clearance: {D.minimum_free_wing_clearance:.3f} mm.",
            f"- Integral drive-core z extent: {drive_core_box.zmin:.3f} to {drive_core_box.zmax:.3f} mm.",
            f"- Hidden concentric stem z extent: {D.foot_stem_back_z:.3f} to {stem_front_z:.3f} mm.",
            f"- Visible circular nub/toe plane z extent: {D.foot_toe_back_z:.3f} to {D.foot_stick_front_z:.3f} mm.",
            f"- Active free-wing z extent: {wing_box.zmin:.3f} to {wing_box.zmax:.3f} mm.",
            f"- Visible foot plane axial gap beyond wing front: {visible_axial_gap:.3f} mm.",
            (
                f"- Dense clearance sweep: {int(clearance['samples'])} samples from "
                f"{float(clearance['start-angle']):+.1f}° to {float(clearance['end-angle']):+.1f}° "
                f"in {float(clearance['step']):.1f}° increments."
            ),
            "- Method: conservative AABB separation when disjoint; exact OCC distance and Boolean overlap when bounding boxes overlap.",
            (
                f"- Integral foot-drive core minimum clearance to free wing: "
                f"{float(clearance['drive-core-minimum']):.3f} mm at body="
                f"{float(clearance['drive-core-minimum-angle']):+.1f}°."
            ),
            (
                f"- Visible round nub + two toe arcs minimum clearance to free wing: "
                f"{float(clearance['features-minimum']):.3f} mm at body="
                f"{float(clearance['features-minimum-angle']):+.1f}°."
            ),
            (
                f"- Maximum integral drive-core/wing overlap: "
                f"{float(clearance['drive-core-maximum-overlap']):.6f} mm³."
            ),
            (
                f"- Maximum complete integral body/wing overlap: "
                f"{float(clearance['integral-body-maximum-overlap']):.6f} mm³."
            ),
            (
                f"- Maximum visible-feature/wing overlap: "
                f"{float(clearance['features-maximum-overlap']):.6f} mm³."
            ),
            "- Result: neither the complete integral body/pivot nor its compact nub/toe features hit the free wing anywhere in the sampled ±15° stop range.",
            "",
            "FREE WING BEARING / RETENTION",
            f"- Actual active round wing shaft / circular body bore: Ø{WING_SHAFT_DIAMETER:.2f} / Ø{BODY_BORE_DIAMETER:.2f} mm",
            f"- Nominal shoulder radial clearance: {radial_clearance:.2f} mm/side",
            "- NO KEY AT WING: no lug, flat, or other torque-transmitting feature crosses the free shoulder bearing.",
            f"- Enlarged circular retainer: Ø{D.free_wing_retainer_diameter:.2f} × {D.free_wing_retainer_thickness:.2f} mm",
            f"- Retainer pass-through / wing receiving pilot: Ø{D.screw_clearance_diameter:.2f} / Ø{WING_PILOT_DIAMETER:.2f} mm",
            f"- Provisional retainer countersink: Ø{D.free_wing_countersink_diameter:.2f} → Ø{D.screw_clearance_diameter:.2f} × {D.free_wing_countersink_depth:.2f} mm deep",
            f"- Provisional flat-head screw envelope: Ø{D.free_wing_screw_head_diameter:.2f} head / Ø{D.free_wing_screw_shank_diameter:.2f} shank; head sits flush",
            f"- Retainer/body no-clamp axial gap: {measured_no_clamp_gap:.2f} mm",
            "- Retainer bottoms on the extended wing shaft and travels with the wing; it retains axially without clamping the body.",
            f"- Actual retainer ↔ body overlap/distance: {retainer_body_overlap:.6f} mm³ / {retainer_body_distance:.3f} mm",
            f"- Actual retainer ↔ wing bottoming distance: {retainer_wing_distance:.6f} mm",
            f"- Actual retainer ↔ screw material overlap: {retainer_screw_overlap:.6f} mm³; flush-back error={screw_head_flush_error:.6f} mm",
            f"- Ø2.9 pilot / Ø7.6 bore refill: {wing_pilot_refill:.6f} / {body_bore_refill:.6f} mm³",
            f"- Former body keyway restored before the circular bore cut: {restored_keyway_volume:.6f} mm³",
            f"- Screw-envelope engagement in the undersized receiving pilot: {screw_wing_thread_interference:.6f} mm³ (thread-forming intent; not a printed-fit validation)",
            "",
            "PROVISIONAL BODY-DRIVE PRESENTATION",
            f"- Body motion rendered: ±{D.render_motion_degrees:.1f}°",
            f"- Internal stop envelope: ±{D.internal_stop_degrees:.1f}°",
            f"- Front coaxial circular nub: Ø{D.foot_stick_diameter:.2f} × {D.foot_stick_axial_length:.2f} mm axial thickness",
            f"- Nub front projection beyond active wing front: {rod_projection:.2f} mm",
            f"- Rod length/diameter ratio: {rod_aspect:.2f}; it is shorter than its diameter and reads end-on as a circle.",
            f"- Two same-plane circular toe arcs: Ø{D.foot_collar_outer_diameter:.2f} outer / Ø{D.foot_collar_inner_diameter:.2f} inner × {D.foot_collar_axial_width:.2f} mm axial thickness each",
            f"- Toe angular spans / top separation: {right_toe_span:.1f}° and {left_toe_span:.1f}° / {toe_angular_gap:.1f}°.",
            f"- Nub and toe arcs occupy the same z={D.foot_toe_back_z:.2f} to {toe_front:.2f} mm front plane.",
            f"- Nub-to-toe radial overlap: {rod_to_collar_radial_overlap:.2f} mm/side; the rounded toe arcs fuse into the Ø{D.foot_stick_diameter:.2f} nub and hidden Ø{D.foot_stem_diameter:.2f} stem.",
            f"- Hidden concentric integral stem: Ø{D.foot_stem_diameter:.2f} mm; radial toe overlap={toe_stem_overlap:.2f} mm",
            (
                f"- Hidden tapered integral body web: {D.integral_web_axis_width:.2f} → {D.integral_web_body_width:.2f} mm to "
                f"({D.integral_web_anchor_x:.2f}, {D.integral_web_anchor_y:.2f}) mm × "
                f"{D.integral_web_thickness:.2f} mm axial thickness."
            ),
            "- No long external stalk is present.",
            f"- Circular base proxy: Ø{D.enclosure_diameter:.1f} mm, centered on the drive axis; size is an electronics-packaging placeholder, not a bird-fit boundary.",
            "- The bird intentionally may overhang the base; it was not scaled to fit the disk.",
            "",
            "FOOT BODY-DRIVE / FASTENER ROLES",
            f"- Moving shaft / stationary bore: Ø{D.shaft_diameter:.2f} / Ø{D.bearing_bore_diameter:.2f} mm",
            f"- Nominal radial bearing clearance: {radial_clearance:.2f} mm/side",
            f"- Stationary bearing length: {D.bearing_length:.2f} mm",
            f"- Root support flange: Ø{D.root_flange_diameter:.2f} × {D.root_flange_thickness:.2f} mm",
            f"- Root-flange axial running gap: {D.bearing_to_flange_axial_gap:.2f} mm",
            f"- Drive cup / bearing axial gap: {D.cup_to_bearing_gap:.2f} mm",
            f"- Receiving/thread pilot in integral body/rod: Ø{D.receiving_pilot_diameter:.2f} mm (undersized role)",
            f"- Retainer screw pass-through in drive cup: Ø{D.screw_clearance_diameter:.2f} mm (oversized role)",
            f"- Counterbore: Ø{D.counterbore_diameter:.2f} × {D.counterbore_depth:.2f} mm",
            f"- Shaft/cup one-orientation profile engagement: {D.drive_profile_engagement:.2f} mm with {D.drive_profile_clearance:.2f} mm nominal clearance",
            f"- Adapter engagement / nose gap: {D.adapter_engagement:.2f} / {D.adapter_nose_gap:.2f} mm",
            f"- Adapter horn receiving pilots: Ø{D.horn_receiving_pilot_diameter:.2f} mm",
            f"- Horn screw pass-through holes: Ø{D.horn_pass_diameter:.2f} mm",
            "- The non-round torque profile exists only in the servo drive stack, never across the free-wing bearing.",
            "- The stationary enclosure bearing and root flange carry structural support; the SG90 does not.",
            "",
            "LOAD CONTEXT — NOT A MOTOR VALIDATION",
            f"- Integral body/pivot + separate free-wing center of mass at neutral: ({bird_com[0]:.3f}, {bird_com[1]:.3f}, {bird_com[2]:.3f}) mm",
            f"- Bird COM-to-foot-axis in-plane lever: {com_lever:.2f} mm",
            f"- Solid-PLA mass illustration at 1.24 g/cm³: {estimated_solid_pla_mass_kg * 1000:.1f} g",
            f"- Corresponding static wall-plane gravity moment illustration: {estimated_wall_moment_nm:.4f} N·m",
            "- Horizontal mounting has approximately zero gravity moment about the vertical servo axis.",
            "- Actual mass/infill, acceleration, duty cycle, backlash, friction, stops, and SG90 torque require measurement.",
            "",
            "UNVALIDATED",
            "- Integral-web strength/print orientation, printed thread formation, screw/head standard, counterbore fit, and access.",
            "- Free-wing countersink angle/head/length, printed pilot, and retainer fit still require measured hardware and a physical coupon.",
            "- Adapter press fit, material shrink, horn/spline geometry, bearing wear, noise, and fatigue.",
            "- Internal stop construction, real balance, servo current/power integrity, and physical fit.",
        ]
    )
    (OUT / "foot-pivot-validation.txt").write_text("\n".join(report) + "\n", encoding="utf-8", newline="\n")


def main() -> None:
    foot_roles = make_visible_foot_feature_components()
    drive_core = make_integral_drive_core()
    parts = {
        "drive_core": drive_core,
        "foot_features": foot_roles["fused"],
        "bearing": make_bearing_block(),
        "cup": make_drive_cup(),
        "adapter": make_adapter(),
        "horn": make_horn(),
        "servo": make_servo_proxy(),
        "deck": make_deck_proxy(),
        "screw": make_retainer_screw(),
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
    render_assembled(parts, integral_body, wing, OUT / "foot-pivot-assembled.png")
    render_feet_closeup(parts, clearance, OUT / "foot-pivot-feet-closeup.png")
    render_feet_on_bird(archived_body, wing, clearance, OUT / "foot-pivot-feet-on-bird.png")
    render_feet_on_bird(archived_body, wing, clearance, OUT / "foot-pivot-elegant-closer.png")
    render_motion(parts, integral_body, wing, OUT / "foot-pivot-motion.png")
    render_section(parts, clearance, OUT / "foot-pivot-section.png")
    render_wing_pivot_countersunk_retainer(
        parts,
        archived,
        OUT / "wing-pivot-countersunk-retainer.png",
    )
    render_exploded(parts, integral_body, wing, OUT / "foot-pivot-exploded.png")
    render_integral_body_proof(
        parts,
        wing,
        clearance,
        OUT / "foot-pivot-integral-body.png",
    )
    print("wrote foot-pivot concept outputs to", OUT)


if __name__ == "__main__":
    main()
