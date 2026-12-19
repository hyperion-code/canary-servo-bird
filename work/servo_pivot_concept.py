"""Build and render the provisional screw-retained Canary wing pivot.

This is deliberately an isolated concept model.  It does not modify the
archived release geometry in ``pivot.py`` and it does not claim print-ready
fits.  Dimensions called out as provisional are communication values chosen so
the requested assembly intent can be inspected in a geometry-derived render.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import cadquery as cq
import matplotlib
matplotlib.use("Agg")
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.colors import to_rgb
from matplotlib.figure import Figure
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import trimesh as tm


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "outputs" / "concepts"


@dataclass(frozen=True)
class Dimensions:
    # Archived dimensions.
    body_thickness: float = 11.2
    shaft_diameter: float = 7.0
    bore_diameter: float = 7.6
    shoulder_gap: float = 0.6
    wing_boss_diameter: float = 19.1
    wing_boss_thickness: float = 0.82

    # User-specified receiving pilot. It is intentionally distinct from the
    # mating pass-through clearance so the two roles cannot be confused.
    thread_pilot_diameter: float = 2.9

    # Provisional concept dimensions.
    screw_major_diameter: float = 3.0
    screw_clearance_diameter: float = 3.4
    body_proxy_diameter: float = 28.0
    retainer_diameter: float = 12.0
    body_retainer_clearance: float = 0.55
    counterbore_diameter: float = 5.8
    counterbore_depth: float = 1.8
    shaft_key_diameter: float = 6.2
    shaft_key_flat_x: float = 2.3
    shaft_key_engagement: float = 1.0
    shaft_key_clearance: float = 0.15
    adapter_engagement: float = 1.8
    adapter_nose_gap: float = 0.75
    adapter_nominal_clearance: float = 0.15
    crush_rib_interference: float = 0.15
    flex_slot_width: float = 0.65
    intended_angular_compliance_deg: float = 2.0
    intended_lateral_compliance: float = 0.25
    horn_hole_diameter: float = 2.1


D = Dimensions()


def prism(points: list[tuple[float, float]], z: float, height: float) -> cq.Workplane:
    return cq.Workplane("XY", origin=(0, 0, z)).polyline(points).close().extrude(height)


def d_prism(diameter: float, flat_x: float, z: float, height: float) -> cq.Workplane:
    """Cylinder with one X-side flat, used only outside the round body bearing."""

    radius = diameter / 2
    cylinder = cq.Workplane("XY", origin=(0, 0, z)).circle(radius).extrude(height)
    cutter = (
        cq.Workplane("XY", origin=(flat_x, -radius - 1.0, z - 0.1))
        .box(diameter + 2.0, diameter + 2.0, height + 0.2, centered=(False, False, False))
    )
    return cylinder.cut(cutter)


OUTER_D = [(-8.0, -6.0), (5.5, -6.0), (8.0, -3.5), (8.0, 6.0), (-8.0, 6.0)]
POCKET_D = [(-5.8, -3.8), (3.8, -3.8), (5.8, -1.8), (5.8, 3.8), (-5.8, 3.8)]
PLUG_D = [(-5.65, -3.65), (3.65, -3.65), (5.65, -1.65), (5.65, 3.65), (-5.65, 3.65)]
SHOULDER_D = [(-8.8, -6.8), (5.8, -6.8), (8.8, -3.8), (8.8, 6.8), (-8.8, 6.8)]


def model() -> dict[str, cq.Workplane]:
    """Return the assembled proxy components on a common coaxial Z axis."""

    # A local annular proxy represents only the body material around the pivot.
    body = (
        cq.Workplane("XY")
        .circle(D.body_proxy_diameter / 2)
        .circle(D.bore_diameter / 2)
        .extrude(D.body_thickness)
    )

    shaft_front = D.body_thickness + D.shoulder_gap + D.wing_boss_thickness / 2
    shaft_rear = -D.body_retainer_clearance
    shaft = (
        cq.Workplane("XY", origin=(0, 0, shaft_rear))
        .circle(D.shaft_diameter / 2)
        .extrude(shaft_front - shaft_rear)
    )
    key_rear = shaft_rear - D.shaft_key_engagement
    shaft_key = d_prism(
        D.shaft_key_diameter,
        D.shaft_key_flat_x,
        key_rear,
        D.shaft_key_engagement,
    )
    # The receiving wing uses Ian's Ø2.9 mm undersized pilot. A physical coupon
    # still needs to decide whether the printed part is thread-formed or tapped.
    pilot = (
        cq.Workplane("XY", origin=(0, 0, key_rear - 0.1))
        .circle(D.thread_pilot_diameter / 2)
        .extrude(9.5)
    )
    boss = (
        cq.Workplane("XY", origin=(0, 0, D.body_thickness + D.shoulder_gap))
        .circle(D.wing_boss_diameter / 2)
        .extrude(D.wing_boss_thickness)
    )
    wing = shaft.union(shaft_key).union(boss).cut(pilot)

    # Circular screw retainer, followed by a one-orientation drive cup.
    cup_front = -D.body_retainer_clearance
    retainer_rear = -2.55
    cup_floor = -5.00
    cup_rim = -7.55
    retainer = (
        cq.Workplane("XY", origin=(0, 0, retainer_rear))
        .circle(D.retainer_diameter / 2)
        .extrude(cup_front - retainer_rear)
    )
    cup_outer = prism(OUTER_D, cup_rim, retainer_rear - cup_rim)
    cup_pocket = prism(POCKET_D, cup_rim - 0.1, cup_floor - (cup_rim - 0.1))
    cup = retainer.union(cup_outer.cut(cup_pocket))
    socket = d_prism(
        D.shaft_key_diameter + 2 * D.shaft_key_clearance,
        D.shaft_key_flat_x + D.shaft_key_clearance,
        key_rear - 0.10,
        D.shaft_key_engagement + 0.20,
    )
    cup = cup.cut(socket)
    through_hole = (
        cq.Workplane("XY", origin=(0, 0, cup_rim - 0.2))
        .circle(D.screw_clearance_diameter / 2)
        .extrude(cup_front - (cup_rim - 0.2) + 0.2)
    )
    counterbore = (
        cq.Workplane("XY", origin=(0, 0, cup_floor - 0.02))
        .circle(D.counterbore_diameter / 2)
        .extrude(D.counterbore_depth + 0.02)
    )
    cup = cup.cut(through_hole.union(counterbore))

    # The plug shoulder seats on the cup rim while a short, split-finger plug
    # stops clear of the counterbore floor.  The short engagement and crossed
    # relief slots communicate intentional angular/lateral compliance.
    plug_nose = cup_floor - D.adapter_nose_gap
    assert abs((plug_nose - cup_rim) - D.adapter_engagement) < 1e-9
    plug = prism(PLUG_D, cup_rim, plug_nose - cup_rim)
    rib_left = (
        cq.Workplane("XY", origin=(-5.75, -0.9, cup_rim + 0.25))
        .box(0.40, 1.8, plug_nose - cup_rim - 0.5, centered=(True, False, False))
    )
    rib_top = (
        cq.Workplane("XY", origin=(-1.0, 3.55, cup_rim + 0.25))
        .box(2.0, 0.40, plug_nose - cup_rim - 0.5, centered=(False, False, False))
    )
    rib_bottom = (
        cq.Workplane("XY", origin=(0.2, -3.95, cup_rim + 0.25))
        .box(2.0, 0.40, plug_nose - cup_rim - 0.5, centered=(False, False, False))
    )
    shoulder = prism(SHOULDER_D, -9.05, 1.50)
    flex_slots = (
        cq.Workplane("XY", origin=(0, 0, cup_rim - 0.15))
        .box(D.flex_slot_width, 16.0, D.adapter_engagement + 0.30, centered=(True, True, False))
        .union(
            cq.Workplane("XY", origin=(0, 0, cup_rim - 0.15))
            .box(16.0, D.flex_slot_width, D.adapter_engagement + 0.30, centered=(True, True, False))
        )
    )
    adapter_core = plug.union(shoulder).cut(flex_slots)
    adapter = adapter_core.union(rib_left).union(rib_top).union(rib_bottom)
    adapter = adapter.cut(flex_slots)
    horn_holes = (
        cq.Workplane("XY", origin=(0, 0, -9.20))
        .pushPoints([(-5.0, 0), (5.0, 0)])
        .circle(D.horn_hole_diameter / 2)
        .extrude(1.9)
    )
    adapter = adapter.cut(horn_holes)

    # A generic two-hole SG90 horn proxy.  The exact horn remains an open input.
    horn_z = -10.35
    horn = cq.Workplane("XY", origin=(0, 0, horn_z)).rect(24.0, 4.2).extrude(1.30)
    horn = horn.union(
        cq.Workplane("XY", origin=(0, 0, horn_z)).pushPoints([(-12.0, 0), (12.0, 0)]).circle(2.1).extrude(1.30)
    )
    horn = horn.union(cq.Workplane("XY", origin=(0, 0, horn_z)).circle(4.1).extrude(1.30))
    horn = horn.cut(
        cq.Workplane("XY", origin=(0, 0, horn_z - 0.1))
        .pushPoints([(-5.0, 0), (5.0, 0)])
        .circle(D.horn_hole_diameter / 2)
        .extrude(1.5)
    )

    # Generic screw envelope only; no head standard or thread form is inferred.
    screw = (
        cq.Workplane("XY", origin=(0, 0, cup_floor + 0.10))
        .circle(2.8)
        .extrude(1.55)
        .union(
            cq.Workplane("XY", origin=(0, 0, cup_floor + 1.65))
            .circle(D.screw_major_diameter / 2)
            .extrude(9.7)
        )
    )

    # Two generic horn screws help communicate the assembly sequence.
    horn_screws = cq.Workplane("XY", origin=(0, 0, -10.65)).pushPoints([(-5.0, 0), (5.0, 0)]).circle(1.8).extrude(0.45)
    horn_screws = horn_screws.union(
        cq.Workplane("XY", origin=(0, 0, -10.20)).pushPoints([(-5.0, 0), (5.0, 0)]).circle(0.9).extrude(2.6)
    )

    # Render-only gap volume used in the half-section panel.
    gap = prism(PLUG_D, plug_nose, D.adapter_nose_gap)

    return {
        "body": body,
        "wing": wing,
        "drive_cup": cup,
        "adapter_core": adapter_core,
        "adapter": adapter,
        "horn": horn,
        "retainer_screw": screw,
        "horn_screws": horn_screws,
        "nose_gap": gap,
    }


def solid(wp: cq.Workplane) -> cq.Shape:
    value = wp.val()
    assert isinstance(value, cq.Shape)
    return value


def mesh_from_shape(shape: cq.Shape, tolerance: float = 0.075) -> tm.Trimesh:
    vertices, triangles = shape.tessellate(tolerance)
    points = np.asarray([(p.x, p.y, p.z) for p in vertices], dtype=float)
    faces = np.asarray(triangles, dtype=np.int64)
    return tm.Trimesh(vertices=points, faces=faces, process=False)


COLORS = {
    "body": "#F1CB3B",
    "wing": "#FFD51F",
    "drive_cup": "#ED8B2E",
    "adapter": "#1AA7A1",
    "horn": "#2E6FAF",
    "retainer_screw": "#B8BDC5",
    "horn_screws": "#9299A3",
    "nose_gap": "#D92B83",
}


def add_mesh(ax, shape: cq.Shape, color: str, opacity: float = 1.0) -> None:
    mesh = mesh_from_shape(shape)
    base = np.asarray(to_rgb(color), dtype=float)
    direction = np.asarray((-0.30, -0.55, 0.78), dtype=float)
    direction /= np.linalg.norm(direction)
    diffuse = np.clip(mesh.face_normals @ direction, 0.0, 1.0)
    brightness = 0.48 + 0.48 * diffuse
    face_colors = np.clip(base[None, :] * brightness[:, None] + 0.05, 0.0, 1.0)
    rgba = np.column_stack((face_colors, np.full(len(face_colors), opacity)))
    collection = Poly3DCollection(
        mesh.triangles,
        facecolors=rgba,
        edgecolors="none",
        linewidths=0.0,
        antialiased=True,
    )
    ax.add_collection3d(collection)


def render_panel(parts: dict[str, cq.Workplane], mode: str, path: Path) -> None:
    figure = Figure(figsize=(8.0, 6.2), dpi=100, facecolor="#F5F4F0")
    canvas = FigureCanvasAgg(figure)
    ax = figure.add_subplot(111, projection="3d", facecolor="#F5F4F0")
    ax.set_proj_type("ortho")

    if mode == "exploded":
        offsets = {
            "body": 0.0,
            "wing": 7.0,
            "drive_cup": -7.0,
            "adapter": -14.0,
            "horn": -20.0,
            "retainer_screw": -13.0,
            "horn_screws": -20.0,
        }
        for name in ["body", "wing", "drive_cup", "adapter", "horn", "retainer_screw", "horn_screws"]:
            item = solid(parts[name]).translate((0, 0, offsets[name]))
            add_mesh(ax, item, COLORS[name], 0.42 if name == "body" else 1.0)
        ax.set_xlim(-20, 20)
        ax.set_ylim(-20, 20)
        ax.set_zlim(-32, 25)
        ax.set_box_aspect((40, 40, 57))
        ax.view_init(elev=27, azim=-58)
    elif mode == "section":
        # Keep the far half relative to a camera looking along +Y.
        half = solid(cq.Workplane("XY").box(70, 35, 70, centered=(True, False, True)))
        for name in ["body", "wing", "drive_cup", "adapter", "horn", "retainer_screw", "horn_screws"]:
            clipped = solid(parts[name]).intersect(half)
            if clipped.Volume() > 1e-6:
                add_mesh(ax, clipped, COLORS[name], 0.62 if name == "body" else 1.0)
        clipped_gap = solid(parts["nose_gap"]).intersect(half)
        add_mesh(ax, clipped_gap, COLORS["nose_gap"], 0.55)
        ax.set_xlim(-17, 17)
        ax.set_ylim(0, 18)
        ax.set_zlim(-13, 15)
        ax.set_box_aspect((34, 18, 28))
        ax.view_init(elev=0, azim=-90)
    else:
        raise ValueError(mode)

    ax.set_axis_off()
    figure.subplots_adjust(left=0, right=1, bottom=0, top=1)
    canvas.print_png(path)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    suffix = "b" if bold else ""
    return ImageFont.truetype(f"C:/Windows/Fonts/segoeui{suffix}.ttf", size)


def arrow(draw: ImageDraw.ImageDraw, start: tuple[int, int], end: tuple[int, int], color: str) -> None:
    draw.line((*start, *end), fill=color, width=3)
    vector = np.asarray(start, dtype=float) - np.asarray(end, dtype=float)
    vector /= np.linalg.norm(vector)
    normal = np.asarray((-vector[1], vector[0]))
    tip = np.asarray(end, dtype=float)
    left = tip + 12 * vector + 5 * normal
    right = tip + 12 * vector - 5 * normal
    draw.polygon([tuple(tip), tuple(left), tuple(right)], fill=color)


def annotate_section(raw: Path, out: Path) -> None:
    image = Image.open(raw).convert("RGB")
    canvas = Image.new("RGB", (1200, 700), "#FFFFFF")
    canvas.paste(image, (200, 40))
    draw = ImageDraw.Draw(canvas)
    draw.text((24, 18), "INSTALLED SIDE SECTION — NO-RUB / NO-PRELOAD INTENT", fill="#17313A", font=font(23, True))

    def target(x: float, z: float) -> tuple[int, int]:
        # Matches the orthographic section limits in render_panel().
        return (int(200 + (x + 17) / 34 * 800), int(40 + (15 - z) / 28 * 620))

    callouts = [
        ((20, 120), target(-2.2, 5.0), "Round Ø7 bearing remains\nthe only body-running surface"),
        ((20, 255), target(-1.9, -1.05), "1.0 mm D-key engagement\ncarries torque; screw only retains"),
        ((20, 500), target(-2.1, -6.6), "Split 1.8 mm fingers\n±2° / ±0.25 mm intent*"),
        ((925, 170), target(6.5, -0.25), "0.55 mm body/retainer\nair gap*"),
        ((925, 340), target(1.0, -5.35), "0.75 mm adapter/floor\nair gap*"),
        ((925, 520), target(7.2, -7.55), "Positive stop:\nadapter shoulder on cup rim"),
    ]
    for origin, destination, label in callouts:
        width = 245 if origin[0] < 200 else 250
        box = (origin[0], origin[1], origin[0] + width, origin[1] + 72)
        draw.rounded_rectangle(box, 9, fill="#FFFFFF", outline="#AAB8BC", width=2)
        draw.multiline_text((origin[0] + 10, origin[1] + 9), label, fill="#263A42", font=font(15, True), spacing=3)
        start = (origin[0] + width, origin[1] + 36) if origin[0] < 200 else (origin[0], origin[1] + 36)
        arrow(draw, start, destination, "#8A3A18")
    draw.text((600, 676), "* Provisional geometry; compliance requires material/print testing or FEA.", anchor="mm", fill="#8A3A18", font=font(16, True))
    canvas.save(out)


def d_face_points(diameter: float, flat_x: float) -> list[tuple[float, float]]:
    radius = diameter / 2
    angle = np.arccos(flat_x / radius)
    theta = np.linspace(angle, 2 * np.pi - angle, 80)
    return [(radius * np.cos(value), radius * np.sin(value)) for value in theta]


def face_key_diagram(out: Path) -> None:
    canvas = Image.new("RGB", (1600, 520), "#FFFFFF")
    draw = ImageDraw.Draw(canvas)
    draw.text((34, 22), "FACE-ON KEYING — BOTH INTERFACES HAVE ONE INTENDED ORIENTATION", fill="#17313A", font=font(26, True))

    def polygon(points, center, scale, fill, outline="#17313A", width=3):
        mapped = [(center[0] + x * scale, center[1] - y * scale) for x, y in points]
        draw.polygon(mapped, fill=fill)
        draw.line(mapped + [mapped[0]], fill=outline, width=width, joint="curve")

    # Servo-side D/chamfer pocket and split-finger plug.
    draw.rounded_rectangle((28, 78, 782, 480), 18, fill="#F7F6F1", outline="#CCD5D7", width=2)
    draw.text((405, 102), "Servo adapter drive — rear view", anchor="mm", fill="#17313A", font=font(20, True))
    polygon(OUTER_D, (230, 285), 24, "#ED8B2E")
    polygon(POCKET_D, (230, 285), 24, "#FFFFFF", outline="#8A3A18")
    draw.ellipse((200, 255, 260, 315), fill="#B8BDC5", outline="#6B737C", width=2)
    polygon(PLUG_D, (565, 285), 24, "#1AA7A1")
    draw.rectangle((557, 190, 573, 380), fill="#FFFFFF")
    draw.rectangle((455, 277, 675, 293), fill="#FFFFFF")
    arrow(draw, (440, 285), (345, 285), "#8A3A18")
    draw.text((397, 330), "single chamfer\nsets orientation", anchor="mm", fill="#8A3A18", font=font(16, True), spacing=3)
    draw.text((565, 428), f"split fingers: {D.adapter_engagement:.1f} mm engagement", anchor="mm", fill="#263A42", font=font(16, True))

    # Wing-side D key and matching socket.
    draw.rounded_rectangle((818, 78, 1572, 480), 18, fill="#F7F6F1", outline="#CCD5D7", width=2)
    draw.text((1195, 102), "Wing-to-cup torque key — body-side view", anchor="mm", fill="#17313A", font=font(20, True))
    male = d_face_points(D.shaft_key_diameter, D.shaft_key_flat_x)
    socket = d_face_points(D.shaft_key_diameter + 2 * D.shaft_key_clearance, D.shaft_key_flat_x + D.shaft_key_clearance)
    draw.ellipse((920, 180, 1144, 404), outline="#D3A500", width=4)
    polygon(male, (1032, 292), 33, "#FFD51F")
    draw.ellipse((984, 244, 1080, 340), fill="#FFFFFF", outline="#17313A", width=3)
    polygon(socket, (1380, 292), 33, "#ED8B2E")
    polygon(male, (1380, 292), 33, "#FFFFFF", outline="#8A3A18", width=2)
    draw.ellipse((1332, 244, 1428, 340), fill="#FFFFFF", outline="#17313A", width=3)
    arrow(draw, (1248, 292), (1160, 292), "#8A3A18")
    chord = 2 * np.sqrt((D.shaft_key_diameter / 2) ** 2 - D.shaft_key_flat_x**2)
    draw.text((1032, 430), "round Ø7 bearing\nstays inside body", anchor="mm", fill="#263A42", font=font(16, True), spacing=3)
    draw.text(
        (1380, 430),
        f"D-key: {D.shaft_key_engagement:.1f} mm long, {chord:.2f} mm flat\n{D.shaft_key_clearance:.2f} mm nominal socket clearance*",
        anchor="mm",
        fill="#263A42",
        font=font(16, True),
        spacing=3,
    )
    draw.text((800, 500), "Ø2.9 receiving pilot + Ø3.4 mating clearance; anti-rotation remains geometric.  *Provisional.", anchor="mm", fill="#8A3A18", font=font(17, True))
    canvas.save(out)


def contact_sheet(exploded: Path, installed_section: Path, out: Path) -> None:
    canvas = Image.new("RGB", (1640, 900), "#FFFFFF")
    draw = ImageDraw.Draw(canvas)
    draw.text((40, 24), "PIVOT CONCEPT — PROVISIONAL, NOT PRINT-VALIDATED", fill="#17313A", font=font(30, True))
    draw.text((40, 68), "Geometry-derived view of the requested screw retention and keyed SG90 adapter", fill="#53666D", font=font(20))

    left = Image.open(exploded).convert("RGB")
    right = Image.open(installed_section).convert("RGB").resize((800, 467), Image.Resampling.LANCZOS)
    canvas.paste(left, (20, 108))
    canvas.paste(right, (820, 172))
    draw.text((420, 735), "Exploded coaxial stack", anchor="mm", fill="#17313A", font=font(22, True))
    draw.text((1220, 735), "Axial half-section — assembled", anchor="mm", fill="#17313A", font=font(22, True))

    legend = [
        ("#FFD51F", "wing shaft / boss"),
        ("#F1CB3B", "bird-body bearing proxy"),
        ("#ED8B2E", "screw-retained drive cup"),
        ("#1AA7A1", "one-orientation adapter"),
        ("#2E6FAF", "SG90 horn placeholder"),
        ("#D92B83", f"{D.adapter_nose_gap:.2f} mm no-contact gap (provisional)"),
    ]
    x = 48
    for color, label in legend:
        draw.rounded_rectangle((x, 776, x + 22, 798), 4, fill=color)
        draw.text((x + 31, 787), label, anchor="lm", fill="#263A42", font=font(17))
        x += 245 if "gap" not in label else 330

    notes = (
        "ARCHIVED: Ø7.0 shaft / Ø7.6 bore  |  USER: Ø2.9 receiving pilot  |  "
        "PROVISIONAL: Ø3.4 clearance, 1.0 mm D-key, 1.8 mm split adapter, ±2° intent, fits/horn"
    )
    draw.text((820, 842), notes, anchor="mm", fill="#8A3A18", font=font(17, True))
    canvas.save(out)


def validate_and_export(parts: dict[str, cq.Workplane]) -> list[str]:
    OUT.mkdir(parents=True, exist_ok=True)
    report: list[str] = []
    assert D.thread_pilot_diameter < D.screw_major_diameter < D.screw_clearance_diameter
    report.append(
        f"fastener diameters: Ø{D.thread_pilot_diameter:.3f} mm receiving pilot < "
        f"Ø{D.screw_major_diameter:.3f} mm nominal screw < "
        f"Ø{D.screw_clearance_diameter:.3f} mm mating pass-through (provisional)"
    )

    printed_names = ["body", "wing", "drive_cup", "adapter", "horn"]
    for name in printed_names:
        shape = solid(parts[name])
        assert shape.isValid(), name
        assert len(shape.Solids()) == 1, (name, len(shape.Solids()))
        bb = shape.BoundingBox()
        report.append(
            f"{name}: valid single solid, volume={shape.Volume():.3f} mm3, "
            f"bbox={bb.xlen:.3f} x {bb.ylen:.3f} x {bb.zlen:.3f} mm"
        )

        stl_path = OUT / f"pivot-{name.replace('_', '-')}.stl"
        cq.exporters.export(shape, str(stl_path), tolerance=0.01, angularTolerance=0.08)
        mesh = tm.load_mesh(stl_path)
        assert isinstance(mesh, tm.Trimesh)
        assert mesh.is_watertight and mesh.is_volume, name
        report.append(
            f"  STL: watertight={mesh.is_watertight}, volume={mesh.volume:.3f} mm3, "
            f"faces={len(mesh.faces)}"
        )

    body_wing = solid(parts["body"]).intersect(solid(parts["wing"])).Volume()
    body_cup = solid(parts["body"]).intersect(solid(parts["drive_cup"])).Volume()
    wing_cup = solid(parts["wing"]).intersect(solid(parts["drive_cup"])).Volume()
    cup_adapter_core = solid(parts["drive_cup"]).intersect(solid(parts["adapter_core"])).Volume()
    cup_adapter_ribbed = solid(parts["drive_cup"]).intersect(solid(parts["adapter"])).Volume()
    assert body_wing < 1e-6
    assert body_cup < 1e-6
    assert wing_cup < 1e-6
    assert cup_adapter_core < 1e-6
    assert cup_adapter_ribbed > 0.0  # Intentional sacrificial-rib interference.
    key_flat_chord = 2 * np.sqrt((D.shaft_key_diameter / 2) ** 2 - D.shaft_key_flat_x**2)
    report.extend(
        [
            f"body/wing interference={body_wing:.6f} mm3",
            f"body/drive-cup interference={body_cup:.6f} mm3",
            f"wing D-key/drive-cup interference={wing_cup:.6f} mm3",
            f"wing/cup anti-rotation engagement={D.shaft_key_engagement:.3f} mm axial, "
            f"{key_flat_chord:.3f} mm flat chord, {D.shaft_key_clearance:.3f} mm nominal socket clearance (provisional)",
            f"cup/adapter nominal-core interference={cup_adapter_core:.6f} mm3",
            f"cup/adapter including crush ribs={cup_adapter_ribbed:.6f} mm3 (intentional, provisional)",
            f"adapter-nose no-contact gap={D.adapter_nose_gap:.3f} mm (provisional)",
            f"adapter compliant engagement={D.adapter_engagement:.3f} mm with crossed "
            f"{D.flex_slot_width:.3f} mm relief slots (provisional)",
            f"intended misalignment accommodation=±{D.intended_angular_compliance_deg:.1f} degrees angular / "
            f"±{D.intended_lateral_compliance:.2f} mm lateral; not structurally validated",
            f"body/retainer axial clearance={D.body_retainer_clearance:.3f} mm (provisional)",
            "Receiving pilots are undersized and pass-through holes oversized by role; offsets remain print/process dependent.",
            "No thread form, screw standard, material shrink, flexure stress, fatigue, or physical press fit has been validated.",
        ]
    )

    assembly = cq.Assembly(name="Canary servo pivot concept")
    assembly.add(solid(parts["body"]), name="Bird body bearing proxy", color=cq.Color(0.94, 0.70, 0.05, 0.45))
    assembly.add(solid(parts["wing"]), name="Wing shaft and boss", color=cq.Color(1.0, 0.80, 0.02))
    assembly.add(solid(parts["drive_cup"]), name="Screw retained drive cup", color=cq.Color(0.93, 0.38, 0.06))
    assembly.add(solid(parts["adapter"]), name="Keyed press fit adapter", color=cq.Color(0.04, 0.55, 0.53))
    assembly.add(solid(parts["horn"]), name="SG90 horn placeholder", color=cq.Color(0.05, 0.29, 0.62))
    assembly.add(solid(parts["retainer_screw"]), name="Retainer screw envelope", color=cq.Color(0.65, 0.67, 0.72))
    assembly.add(solid(parts["horn_screws"]), name="Horn screw envelopes", color=cq.Color(0.48, 0.50, 0.55))
    assembly.export(str(OUT / "pivot-concept.step"))

    (OUT / "pivot-validation.txt").write_text("\n".join(report) + "\n", encoding="utf-8", newline="\n")
    return report


def main() -> None:
    parts = model()
    report = validate_and_export(parts)
    exploded = OUT / "pivot-exploded.png"
    section = OUT / "pivot-section.png"
    installed = OUT / "pivot-installed-section.png"
    face = OUT / "pivot-face-key.png"
    render_panel(parts, "exploded", exploded)
    render_panel(parts, "section", section)
    annotate_section(section, installed)
    face_key_diagram(face)
    contact_sheet(exploded, installed, OUT / "pivot-detail.png")
    print("\n".join(report))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
