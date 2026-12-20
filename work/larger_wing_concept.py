"""Build and validate a modestly larger free-wing Canary concept.

The visible wing face grows while the archived keyed/bayonet shoulder is
replaced in the active concept by a Ø7 round shaft, Ø7.6 circular body bore, and
Ø2.9 axial receiving pilot.  The wing remains a free bearing part; its enlarged
countersunk rear retainer is modeled in ``foot_pivot_concept.py``.  Outputs are
new concept artifacts and do not overwrite the archived release.
"""

from __future__ import annotations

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
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

from bird import closest, p
from pivot import H, X, Y, layout, model as archived_model
from round_wing_pivot import (
    BODY_BORE_DIAMETER,
    WING_BOSS_BACK_Z,
    WING_BOSS_DIAMETER,
    WING_PILOT_BACK_Z,
    WING_PILOT_DIAMETER,
    WING_PILOT_FRONT_Z,
    WING_SHAFT_DIAMETER,
    make_round_bearing_body,
    make_round_wing_peg,
)


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs" / "concepts"
OUT.mkdir(parents=True, exist_ok=True)

VISIBLE_FACE_SCALE = 1.08
WING_FACE_THICKNESS = 4.8

BIRD_FOOT_AXIS_LOCAL = np.asarray((-1.0, -42.6, 0.0), dtype=float)
BIRD_SHIFT = -BIRD_FOOT_AXIS_LOCAL
SHOULDER_NEUTRAL = np.asarray((X + BIRD_SHIFT[0], Y + BIRD_SHIFT[1], 0.0), dtype=float)

COLORS = {
    "body": "#FFD21F",
    "wing": "#EFB41A",
    "drive_highlight": "#E69325",
    "axis": "#B82457",
}

# Compact integral foot nub under development in the foot-axis pass.  It is
# reproduced here only as a conservative collision envelope; the canonical
# continuous body-drive/web geometry remains owned by work/foot_pivot_concept.py.
NUB_ROD_DIAMETER = 5.0
NUB_ROD_LENGTH = 1.0
NUB_FRONT_Z = 18.15
NUB_STEM_DIAMETER = 5.0
NUB_STEM_BACK_Z = 0.6
NUB_BAND_OUTER_DIAMETER = 7.6
NUB_BAND_INNER_DIAMETER = 4.8
NUB_BAND_WIDTH = 1.0
NUB_BAND_Z = 17.15
FOOT_SWEEP_RADIAL_CLEARANCE = 0.5
FOOT_SWEEP_SAMPLES = 61


def shoulder_position(degrees: float) -> np.ndarray:
    angle = math.radians(degrees)
    rotation = np.asarray(
        ((math.cos(angle), -math.sin(angle)), (math.sin(angle), math.cos(angle))),
        dtype=float,
    )
    xy = rotation @ SHOULDER_NEUTRAL[:2]
    return np.asarray((xy[0], xy[1], 0.0), dtype=float)


def cq_mesh(shape: cq.Shape, tolerance: float = 0.18) -> tm.Trimesh:
    vertices, triangles = shape.tessellate(tolerance)
    points = np.asarray([(value.x, value.y, value.z) for value in vertices], dtype=float)
    faces = np.asarray(triangles, dtype=np.int64)
    return tm.Trimesh(vertices=points, faces=faces, process=False)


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


def add_mesh(ax, mesh: tm.Trimesh, color: str, opacity: float = 1.0) -> None:
    triangles = np.asarray(mesh.triangles, dtype=float)
    collection = Poly3DCollection(
        triangles,
        facecolors=face_colors(triangles, color, opacity),
        edgecolors="none",
        linewidths=0,
        zsort="average",
    )
    ax.add_collection3d(collection)


def scaled_profile_point(x: float, y: float) -> tuple[float, float]:
    """Scale the visible profile uniformly about the unchanged shoulder center."""

    point = np.asarray(p(x, y), dtype=float)
    center = np.asarray((X, Y), dtype=float)
    result = center + VISIBLE_FACE_SCALE * (point - center)
    return float(result[0]), float(result[1])


def make_foot_stem_sweep_relief() -> cq.Shape:
    """Return the exact ±15° relative sweep of a cleared Ø5.4 foot stem.

    The free wing translates with the moving shoulder while remaining at a
    constant absolute angle.  In wing-local coordinates the centered body stem
    therefore traces the inverse shoulder translation.  Cutting that swept
    envelope is the minimum local relief that avoids driving the free wing.
    """

    original_foot = BIRD_FOOT_AXIS_LOCAL[:2]
    relief_radius = NUB_STEM_DIAMETER / 2 + FOOT_SWEEP_RADIAL_CLEARANCE
    centers: list[tuple[float, float]] = []
    for angle in np.linspace(-15.0, 15.0, FOOT_SWEEP_SAMPLES):
        delta = shoulder_position(float(angle))[:2] - SHOULDER_NEUTRAL[:2]
        center = original_foot - delta
        centers.append((float(center[0]), float(center[1])))
    if not centers:
        raise AssertionError("foot-stem sweep relief missing")
    samples = np.asarray(centers, dtype=float)
    x_min, y_min = samples.min(axis=0)
    x_max, y_max = samples.max(axis=0)
    center_x = (x_min + x_max) / 2
    center_y = (y_min + y_max) / 2
    # One smooth capsule intentionally contains the exact shallow arc plus the
    # requested radial gap.  Its radius absorbs the arc's small Y excursion;
    # unlike a cylinder union it leaves no scalloped bite in the silhouette.
    slot_radius = relief_radius + (y_max - y_min) / 2
    slot_diameter = 2 * slot_radius
    slot_length = (x_max - x_min) + slot_diameter
    result = (
        cq.Workplane("XY", origin=(center_x, center_y, H + 0.20))
        .slot2D(slot_length, slot_diameter, 0)
        .extrude(WING_FACE_THICKNESS + 1.2)
        .val()
    )
    if not result.isValid():
        raise AssertionError("foot-stem sweep relief invalid")
    return result


def make_larger_wing(*, include_foot_sweep_relief: bool = False) -> cq.Shape:
    """Return the enlarged face fused to the keyless round screw-retained peg."""

    tip = scaled_profile_point(116.35, 105.52)
    wing = (
        cq.Workplane("XY")
        .moveTo(*scaled_profile_point(97.8, 75.6))
        .threePointArc(
            scaled_profile_point(107.075, 66.325),
            scaled_profile_point(116.35, 75.6),
        )
        .lineTo(*tip)
        .bezier(
            [
                scaled_profile_point(103.25, 99.6),
                scaled_profile_point(97.8, 90.8),
                scaled_profile_point(97.8, 75.6),
            ],
            includeCurrent=True,
        )
        .close()
        .extrude(WING_FACE_THICKNESS)
    )
    wing = closest(wing, (*tip, WING_FACE_THICKNESS / 2)).fillet(2.68 * VISIBLE_FACE_SCALE)
    wing = wing.faces(">Z").edges().chamfer(1.25)
    side_pick = scaled_profile_point(116.35, 80.0)
    wing = closest(
        wing,
        (side_pick[0], Y - 12.0 * VISIBLE_FACE_SCALE, WING_FACE_THICKNESS - 1.25),
    ).fillet(2.15)
    wing = wing.faces("<Z").edges().fillet(0.72)
    wing = wing.translate((0, 0, H + 0.6))
    result = wing.union(make_round_wing_peg()).val()
    if include_foot_sweep_relief:
        result = result.cut(make_foot_stem_sweep_relief())
    if not result.isValid() or len(result.Solids()) != 1:
        raise AssertionError("larger wing must be one valid solid")
    return result


def make_compact_nub_envelope() -> cq.Shape:
    """Build the target compact circular-foot envelope for collision checks."""

    rod_back = NUB_FRONT_Z - NUB_ROD_LENGTH
    rod = (
        cq.Workplane("XY", origin=(0, 0, rod_back))
        .circle(NUB_ROD_DIAMETER / 2)
        .extrude(NUB_ROD_LENGTH)
    )
    stem = (
        cq.Workplane("XY", origin=(0, 0, NUB_STEM_BACK_Z))
        .circle(NUB_STEM_DIAMETER / 2)
        .extrude(NUB_BAND_Z + 0.1 - NUB_STEM_BACK_Z)
    )
    # A full annulus is a conservative collision envelope for the two
    # circumferential C-shaped feet owned by the foot-pivot source.  Both feet
    # lie in this one thin front plane instead of extending axially through the
    # free wing.
    feet = (
        cq.Workplane("XY", origin=(0, 0, NUB_BAND_Z))
        .circle(NUB_BAND_OUTER_DIAMETER / 2)
        .circle(NUB_BAND_INNER_DIAMETER / 2)
        .extrude(NUB_BAND_WIDTH)
    )
    result = rod.union(stem).union(feet).val()
    if not result.isValid() or len(result.Solids()) != 1:
        raise AssertionError("compact nub must be one valid solid")
    return result


def make_integral_body_web_proxy() -> cq.Shape:
    """Conservative old centered pad used to cross-check integral web reach."""

    return (
        cq.Workplane("XY", origin=(0, 0, -0.75))
        .rect(14.0, 10.0)
        .extrude(1.8)
        .edges("|Z")
        .fillet(2.0)
        .val()
    )


def rotate_shape_about_foot(shape: cq.Shape, degrees: float) -> cq.Shape:
    return shape.rotate((0, 0, 0), (0, 0, 1), degrees)


def wing_shape_pose(shape: cq.Shape, body_degrees: float) -> cq.Shape:
    delta = shoulder_position(body_degrees) - SHOULDER_NEUTRAL
    return shape.translate(tuple(delta))


def shape_distance(a: cq.Shape, b: cq.Shape) -> float:
    solver = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    solver.Perform()
    if not solver.IsDone():
        raise RuntimeError("BRep distance solver did not finish")
    return float(solver.Value())


def mesh_rotated(mesh: tm.Trimesh, degrees: float) -> tm.Trimesh:
    result = mesh.copy()
    result.apply_transform(
        tm.transformations.rotation_matrix(math.radians(degrees), (0, 0, 1), point=(0, 0, 0))
    )
    return result


def mesh_translated(mesh: tm.Trimesh, offset: np.ndarray) -> tm.Trimesh:
    result = mesh.copy()
    result.apply_translation(offset)
    return result


def planar_section_area(shape: cq.Shape, z: float = 14.0) -> float:
    """Measure the visible-face XY section without the lower pivot hardware."""

    section = cq_mesh(shape, tolerance=0.05).section(
        plane_origin=(0, 0, z),
        plane_normal=(0, 0, 1),
    )
    if section is None or not section.entities:
        raise AssertionError("wing face section missing")
    area = 0.0
    for entity in section.entities:
        points = np.asarray(entity.discrete(section.vertices), dtype=float)[:, :2]
        if len(points) < 3:
            continue
        if np.linalg.norm(points[0] - points[-1]) > 1e-6:
            points = np.vstack((points, points[0]))
        area += abs(
            float(
                np.dot(points[:-1, 0], points[1:, 1])
                - np.dot(points[:-1, 1], points[1:, 0])
            )
        ) / 2
    if area <= 0:
        raise AssertionError("wing face section area invalid")
    return area


def set_front_view(ax) -> None:
    ax.set_proj_type("ortho")
    ax.set_xlim(-34, 34)
    ax.set_ylim(-10, 96)
    ax.set_zlim(-2, 20)
    ax.set_box_aspect((68, 106, 22))
    ax.view_init(elev=90, azim=-90)
    ax.set_axis_off()


def render_before_after(
    body_mesh: tm.Trimesh,
    archived_wing_mesh: tm.Trimesh,
    larger_wing_mesh: tm.Trimesh,
    face_area_growth_percent: float,
    path: Path,
) -> None:
    fig = plt.figure(figsize=(13, 7), dpi=150, facecolor="#F5F3EE")
    for index, (title, wing, color) in enumerate(
        (
            ("ARCHIVED KEYED WING", archived_wing_mesh, "#D2A316"),
            (f"ROUND SHAFT · FACE +{face_area_growth_percent:.1f}%", larger_wing_mesh, "#EFB41A"),
        )
    ):
        ax = fig.add_axes([0.02 + index * 0.49, 0.08, 0.47, 0.80], projection="3d", facecolor="#F5F3EE")
        set_front_view(ax)
        add_mesh(ax, body_mesh, COLORS["body"], 0.38)
        add_mesh(ax, wing, color, 0.98)
        ax.scatter(
            [SHOULDER_NEUTRAL[0]],
            [SHOULDER_NEUTRAL[1]],
            [17.0],
            marker="+",
            s=80,
            linewidths=2,
            c=COLORS["axis"],
        )
        ax.text2D(0.5, 0.98, title, transform=ax.transAxes, ha="center", va="top", fontsize=15, weight="bold", color="#17333B")
    fig.text(0.025, 0.95, "FREE WING — KEY REMOVED / ROUND SCREW PIVOT", fontsize=21, weight="bold", color="#17333B")
    fig.text(
        0.025,
        0.91,
        "The active export has a circular shaft and Ø2.9 axial pilot; no lug or entry keyway remains.",
        fontsize=10.5,
        color="#52646A",
    )
    fig.text(
        0.5,
        0.025,
        "PROVISIONAL — compare silhouette before physical print or torque approval",
        ha="center",
        fontsize=10,
        color="#B23B2E",
    )
    fig.savefig(path, facecolor=fig.get_facecolor())
    plt.close(fig)


def render_motion_clearance(
    body_mesh: tm.Trimesh,
    larger_wing_mesh: tm.Trimesh,
    nub_mesh: tm.Trimesh,
    minimum_nub_clearance: float,
    path: Path,
) -> None:
    fig = plt.figure(figsize=(15, 7), dpi=150, facecolor="#F5F3EE")
    for index, angle in enumerate((-15.0, 0.0, 15.0)):
        ax = fig.add_axes([0.015 + index * 0.33, 0.10, 0.32, 0.78], projection="3d", facecolor="#F5F3EE")
        set_front_view(ax)
        body_pose = mesh_rotated(body_mesh, angle)
        delta = shoulder_position(angle) - SHOULDER_NEUTRAL
        wing_pose = mesh_translated(larger_wing_mesh, delta)
        add_mesh(ax, body_pose, COLORS["body"], 0.92)
        add_mesh(ax, wing_pose, COLORS["wing"], 0.98)
        add_mesh(ax, nub_mesh, COLORS["drive_highlight"], 1.0)
        ax.scatter([0], [0], [NUB_FRONT_Z + 0.05], marker="+", s=75, linewidths=2, c=COLORS["axis"])
        ax.text2D(0.5, 0.98, f"BODY {angle:+.0f}° / WING FREE", transform=ax.transAxes, ha="center", va="top", fontsize=13, weight="bold", color="#17333B")
    fig.text(0.025, 0.95, "LARGER FREE WING — FULL ±15° BODY SWEEP", fontsize=20, weight="bold", color="#17333B")
    fig.text(
        0.025,
        0.91,
        f"Dense sweep: zero body/wing and compact-foot/wing intersections; minimum wing-to-nub clearance {minimum_nub_clearance:.2f} mm.",
        fontsize=10.5,
        color="#52646A",
    )
    fig.text(
        0.5,
        0.025,
        "Wing stays gravity-referenced; shoulder follows the rotating body.",
        ha="center",
        fontsize=10,
        color="#B23B2E",
    )
    fig.savefig(path, facecolor=fig.get_facecolor())
    plt.close(fig)


def export_and_validate() -> None:
    archived_body_local, archived_wing_local = archived_model()
    body_local = make_round_bearing_body(archived_body_local)
    larger_wing_local = make_larger_wing()
    compact_nub = make_compact_nub_envelope()
    integral_web_proxy = make_integral_body_web_proxy()

    body = body_local.translate(tuple(BIRD_SHIFT))
    archived_wing = archived_wing_local.translate(tuple(BIRD_SHIFT))
    larger_wing = larger_wing_local.translate(tuple(BIRD_SHIFT))

    body_mesh = cq_mesh(body, tolerance=0.10)
    archived_wing_mesh = cq_mesh(archived_wing, tolerance=0.10)
    larger_wing_mesh = cq_mesh(larger_wing, tolerance=0.10)
    nub_mesh = cq_mesh(compact_nub, tolerance=0.08)
    archived_face_area = planar_section_area(archived_wing_local)
    larger_face_area = planar_section_area(larger_wing_local)
    face_area_growth_percent = (larger_face_area / archived_face_area - 1.0) * 100
    if face_area_growth_percent <= 0:
        raise AssertionError((archived_face_area, larger_face_area))
    web_proxy_body_overlap = float(body.intersect(integral_web_proxy).Volume())

    # Prove that the exported shoulder is circular and the archived lug is gone.
    shaft_probe = (
        cq.Workplane("XY", origin=(X, Y, 4.0))
        .circle(5.0)
        .extrude(2.0)
        .val()
    )
    shaft_slice = larger_wing_local.intersect(shaft_probe)
    shaft_box = shaft_slice.BoundingBox()
    former_lug_probe = (
        cq.Workplane("XY", origin=(X, Y, 0.8))
        .circle(8.0)
        .extrude(0.4)
        .val()
    )
    former_lug_slice = larger_wing_local.intersect(former_lug_probe)
    expected_lug_zone_volume = (
        math.pi
        * ((WING_SHAFT_DIAMETER / 2) ** 2 - (WING_PILOT_DIAMETER / 2) ** 2)
        * 0.4
    )
    boss_probe = (
        cq.Workplane("XY", origin=(X, Y, WING_BOSS_BACK_Z + 0.05))
        .circle(12.0)
        .extrude(0.30)
        .val()
    )
    boss_slice = larger_wing_local.intersect(boss_probe)
    boss_box = boss_slice.BoundingBox()
    if (
        abs(shaft_box.xlen - WING_SHAFT_DIAMETER) > 0.02
        or abs(shaft_box.ylen - WING_SHAFT_DIAMETER) > 0.02
    ):
        raise AssertionError((shaft_box.xlen, shaft_box.ylen))
    if (
        abs(boss_box.xlen - WING_BOSS_DIAMETER) > 0.02
        or abs(boss_box.ylen - WING_BOSS_DIAMETER) > 0.02
    ):
        raise AssertionError((boss_box.xlen, boss_box.ylen))
    if abs(former_lug_slice.Volume() - expected_lug_zone_volume) > 0.08:
        raise AssertionError(("former wing-key zone", former_lug_slice.Volume(), expected_lug_zone_volume))
    pilot_probe = (
        cq.Workplane("XY", origin=(X, Y, WING_PILOT_BACK_Z))
        .circle(WING_PILOT_DIAMETER / 2)
        .extrude(WING_PILOT_FRONT_Z - WING_PILOT_BACK_Z)
        .val()
    )
    pilot_refill = float(larger_wing_local.intersect(pilot_probe).Volume())
    if pilot_refill > 1e-6:
        raise AssertionError(("wing pilot refill", pilot_refill))
    body_bore_probe = (
        cq.Workplane("XY", origin=(X, Y, -0.5))
        .circle(BODY_BORE_DIAMETER / 2)
        .extrude(H + 1.0)
        .val()
    )
    body_bore_refill = float(body_local.intersect(body_bore_probe).Volume())
    if body_bore_refill > 1e-6:
        raise AssertionError(("round body bore refill", body_bore_refill))
    restored_keyway_volume = float(body_local.cut(archived_body_local).Volume())
    if restored_keyway_volume <= 1.0:
        raise AssertionError(("restored body keyway", restored_keyway_volume))

    # Dense full-travel collision and distance proof.
    sweep_rows: list[tuple[float, float, float, float]] = []
    minimum_nub_clearance = math.inf
    minimum_body_clearance = math.inf
    for angle in np.linspace(-15.0, 15.0, 61):
        body_pose = rotate_shape_about_foot(body, float(angle))
        wing_pose = wing_shape_pose(larger_wing, float(angle))
        body_overlap = float(body_pose.intersect(wing_pose).Volume())
        nub_overlap = float(compact_nub.intersect(wing_pose).Volume())
        body_clearance = shape_distance(body_pose, wing_pose)
        nub_clearance = shape_distance(compact_nub, wing_pose)
        if body_overlap > 1e-5 or nub_overlap > 1e-5:
            raise AssertionError((angle, body_overlap, nub_overlap))
        minimum_body_clearance = min(minimum_body_clearance, body_clearance)
        minimum_nub_clearance = min(minimum_nub_clearance, nub_clearance)
        sweep_rows.append((float(angle), body_overlap, nub_overlap, nub_clearance))

    # New outputs; archived release files stay untouched.
    print_layout = layout(larger_wing_local.rotate((0, 0, 0), (0, 1, 0), 180), 0.0)
    wing_stl = OUT / "larger-wing-free-concept.stl"
    print_layout.exportStl(str(wing_stl), tolerance=0.007, angularTolerance=0.075, relative=False)
    exported = tm.load_mesh(wing_stl, process=True)
    if isinstance(exported, tm.Scene):
        exported = tm.util.concatenate(tuple(exported.geometry.values()))
    if not isinstance(exported, tm.Trimesh) or not exported.is_watertight or exported.body_count != 1:
        raise AssertionError("larger-wing STL must be one watertight body")

    assembly = cq.Assembly(name="Canary larger free-wing concept")
    assembly.add(body_local, name="Body - circular keyless shoulder bore", color=cq.Color(1.0, 0.82, 0.08))
    assembly.add(larger_wing_local, name="Larger free wing - round shaft and axial pilot", color=cq.Color(0.93, 0.60, 0.03))
    step_path = OUT / "larger-wing-free-concept.step"
    assembly.export(str(step_path))
    imported_step = cq.importers.importStep(str(step_path)).val()
    if not imported_step.isValid() or len(imported_step.Solids()) != 2:
        raise AssertionError("larger-wing STEP re-import failed")

    render_before_after(
        body_mesh,
        archived_wing_mesh,
        larger_wing_mesh,
        face_area_growth_percent,
        OUT / "larger-wing-before-after.png",
    )
    render_motion_clearance(
        body_mesh,
        larger_wing_mesh,
        nub_mesh,
        minimum_nub_clearance,
        OUT / "larger-wing-motion-clearance.png",
    )

    original_box = archived_wing_local.BoundingBox()
    larger_box = larger_wing_local.BoundingBox()
    report = [
        "CANARY LARGER FREE-WING CONCEPT VALIDATION",
        "===========================================",
        "",
        "Status: geometry-derived provisional concept; not approved for print.",
        "Generator: work/larger_wing_concept.py",
        "",
        "WING SIZE / ROUND SCREW-RETAINED HARDWARE",
        f"- Full visible profile linear scale about unchanged shoulder center: {VISIBLE_FACE_SCALE:.3f}× (+{(VISIBLE_FACE_SCALE - 1) * 100:.1f}%).",
        "- Original lower outline is retained; no slot, notch, or forced wing angle is used.",
        f"- Mid-face planar section area: {archived_face_area:.3f} → {larger_face_area:.3f} mm² (+{face_area_growth_percent:.2f}%).",
        f"- Archived overall wing bounding box: {original_box.xlen:.3f} × {original_box.ylen:.3f} × {original_box.zlen:.3f} mm.",
        f"- Larger overall wing bounding box: {larger_box.xlen:.3f} × {larger_box.ylen:.3f} × {larger_box.zlen:.3f} mm.",
        f"- Shoulder center remains ({X:.6f}, {Y:.6f}) mm in archived bird coordinates.",
        f"- Foot/rotation axis is lowered to ({BIRD_FOOT_AXIS_LOCAL[0]:.2f}, {BIRD_FOOT_AXIS_LOCAL[1]:.2f}) mm in archived bird coordinates.",
        f"- Keyless round shaft / circular body bore: Ø{shaft_box.xlen:.2f} / Ø{BODY_BORE_DIAMETER:.2f} mm.",
        f"- Wing receiving/thread pilot: Ø{WING_PILOT_DIAMETER:.2f} mm from z={WING_PILOT_BACK_Z:.2f} to {WING_PILOT_FRONT_Z:.2f} mm; refill={pilot_refill:.6f} mm³.",
        f"- Round boss slice: Ø{boss_box.xlen:.2f} mm; front running gap starts at z={WING_BOSS_BACK_Z:.2f} mm ({WING_BOSS_BACK_Z - H:.2f} mm beyond the body face).",
        f"- Former wing-key zone matches a circular shaft annulus only; no lug remainder (volume error={former_lug_slice.Volume() - expected_lug_zone_volume:.6f} mm³).",
        f"- Former body keyway restored before circular bore cut: {restored_keyway_volume:.6f} mm³; body-bore refill={body_bore_refill:.6f} mm³.",
        f"- Wing face thickness remains {WING_FACE_THICKNESS:.2f} mm.",
        "- NO KEY AT WING: no lug, flat, entry slot, or torque feature crosses the shoulder bearing.",
        "- No scaling is applied to the round shaft, boss, retainer axis, or body bearing.",
        "",
        "DENSE BODY-DRIVE / FREE-WING SWEEP",
        "- Body angles checked: -15.0° through +15.0° in 0.5° increments (61 poses).",
        "- Wing absolute angle remains constant; only shoulder translation follows the body.",
        "- Maximum body ↔ larger-wing intersection: 0.000000 mm³.",
        "- Maximum compact-nub ↔ larger-wing intersection: 0.000000 mm³.",
        f"- Minimum body ↔ larger-wing BRep distance: {minimum_body_clearance:.3f} mm.",
        f"- Minimum compact-nub ↔ larger-wing BRep distance: {minimum_nub_clearance:.3f} mm.",
        "",
        "COMPACT INTEGRAL FOOT ENVELOPE USED FOR THE CROSS-CHECK",
        f"- Rod: Ø{NUB_ROD_DIAMETER:.2f} × {NUB_ROD_LENGTH:.2f} mm; front face z={NUB_FRONT_Z:.2f} mm.",
        f"- Two circumferential C-shaped feet share a conservative annular envelope Ø{NUB_BAND_OUTER_DIAMETER:.2f} / Ø{NUB_BAND_INNER_DIAMETER:.2f} × {NUB_BAND_WIDTH:.2f} mm at z={NUB_BAND_Z:.2f} mm.",
        "- No wing relief is used; the lowered true-foot axis places the complete stem sweep outside the wing outline.",
        "- This nub is a conservative collision envelope coordinated with the canonical integral body-drive revision, not a second drive-part definition.",
        f"- Old centered 14 × 10 × 1.8 mm web proxy ↔ translated body overlap: {web_proxy_body_overlap:.3f} mm³.",
        "- The zero old-proxy overlap shows that a centered pad alone cannot form the continuous body/pivot solid; the canonical foot-pivot source supplies and validates the diagonal integral web.",
        "",
        "EXPORT CHECKS",
        f"- STL: watertight={exported.is_watertight}, volume={exported.is_volume}, bodies={exported.body_count}; extents={exported.extents[0]:.3f} × {exported.extents[1]:.3f} × {exported.extents[2]:.3f} mm.",
        f"- STEP re-import: valid={imported_step.isValid()}, solids={len(imported_step.Solids())}.",
        "",
        "UNVALIDATED",
        "- Physical balance, added inertia, SG90 acceleration/current margin, print quality, and wear.",
        "- Countersink/head/length selection, integral-web strength and print orientation, exact foot-band printability, physical print testing, and real hardware fit.",
    ]
    (OUT / "larger-wing-validation.txt").write_text("\n".join(report) + "\n", encoding="utf-8", newline="\n")

    print(f"wrote larger free-wing concept outputs to {OUT}")
    print(f"minimum compact-nub clearance: {minimum_nub_clearance:.3f} mm")


if __name__ == "__main__":
    export_and_validate()
