"""Render the archived Canary with the provisional servo/enclosure concepts.

This is an integration visualization, not manufacturing CAD.  It reads the
archived bird mesh and the separately validated concept meshes without changing
them.  Electronics and fasteners remain colored packaging proxies until the
exact physical hardware is measured.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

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
    # Inherited from the archived bird/enclosure concept.
    pivot_x: float = -1.2741
    pivot_y: float = 4.6832
    deck_top_z: float = 36.0
    bird_standoff: float = 1.2
    body_thickness: float = 11.2

    # User specified.
    axial_hole_diameter: float = 2.9

    # Provisional concept values.
    adapter_nose_gap: float = 0.75
    retainer_body_clearance: float = 0.55
    counterbore_diameter: float = 5.8
    counterbore_depth: float = 1.8
    wire_keepout_height: float = 20.0
    enclosure_diameter: float = 120.0
    enclosure_height: float = 36.0


D = Dims()
BIRD_Z = D.deck_top_z + D.bird_standoff
AXIS = np.asarray((D.pivot_x, D.pivot_y), dtype=float)


COLORS = {
    "bird": "#FFD21F",
    "top": "#D2D3CC",
    "bottom": "#65747B",
    "cup": "#ED8B2E",
    "adapter": "#1AA7A1",
    "horn": "#2E6FAF",
    "servo": "#267EA5",
    "teensy": "#347D5B",
    "wire": "#59B8C4",
    "sensor": "#B45B9D",
    "usb": "#7954A4",
    "support": "#E98D37",
    "gap": "#D92B83",
    "metal": "#AEB4BC",
}


def load_mesh(path: Path) -> tm.Trimesh:
    if not path.exists():
        raise FileNotFoundError(path)
    # STL files repeat vertices per triangle. Processing merges those vertices
    # so manifold/watertight checks reflect the actual archived shells.
    loaded = tm.load_mesh(path, process=True)
    if isinstance(loaded, tm.Scene):
        loaded = tm.util.concatenate(tuple(loaded.geometry.values()))
    if not isinstance(loaded, tm.Trimesh):
        raise TypeError(f"{path} did not load as a mesh")
    return loaded


def moved(mesh: tm.Trimesh, xyz: tuple[float, float, float]) -> tm.Trimesh:
    result = mesh.copy()
    result.apply_translation(np.asarray(xyz, dtype=float))
    return result


def box(extents: tuple[float, float, float], center: tuple[float, float, float]) -> tm.Trimesh:
    mesh = tm.creation.box(extents=extents)
    mesh.apply_translation(np.asarray(center, dtype=float))
    return mesh


def cylinder(radius: float, height: float, center: tuple[float, float, float], sections: int = 48) -> tm.Trimesh:
    mesh = tm.creation.cylinder(radius=radius, height=height, sections=sections)
    mesh.apply_translation(np.asarray(center, dtype=float))
    return mesh


def combine(*meshes: tm.Trimesh) -> tm.Trimesh:
    return tm.util.concatenate(meshes)


def make_sg90() -> tm.Trimesh:
    """Manufacturer-sized envelope; horn/spline geometry remains provisional."""

    cx = D.pivot_x + 5.5
    cy = D.pivot_y
    overall_top = D.deck_top_z - 3.0 - 0.2
    overall_bottom = overall_top - 30.3
    body_top = overall_bottom + 27.0
    body = box((22.7, 12.2, 27.0), (cx, cy, overall_bottom + 13.5))
    ears = box((32.3, 12.8, 2.2), (cx, cy, body_top - 4.1))
    output = cylinder(3.0, overall_top - body_top, (D.pivot_x, D.pivot_y, (overall_top + body_top) / 2))
    return combine(body, ears, output)


def make_teensy() -> tm.Trimesh:
    # Official PCB outline; connector/button detail is not modeled.
    return box((35.56, 17.78, 1.57), (-5.0, -27.0, 27.385))


def make_wire_keepout() -> tm.Trimesh:
    # 20 mm is a conservative render allowance, not a connector guarantee.
    return box((37.56, 24.78, D.wire_keepout_height), (-5.0, -27.0, 16.2))


def make_sensor_proxy() -> tm.Trimesh:
    # Deliberately not the 4 x 3 mm bare STCC4.  This is an unknown carrier zone.
    board = box((30.0, 22.0, 1.8), (36.5, 9.0, 25.8))
    keepout = box((18.0, 18.0, 6.0), (36.5, 9.0, 29.7))
    return combine(board, keepout)


def make_usb_proxy() -> tm.Trimesh:
    # Exact rigid dongle or cable assembly is still unknown.
    board = box((20.0, 10.0, 3.0), (48.0, -16.0, 17.7))
    receptacle = box((9.0, 12.0, 6.6), (56.0, -16.0, 17.7))
    return combine(board, receptacle)


def make_supports() -> tm.Trimesh:
    pads = []
    for x, y in [(-13.0, 22.0), (12.0, 21.0), (0.0, -27.0)]:
        pads.append(cylinder(3.8, D.bird_standoff, (x, y, D.deck_top_z + D.bird_standoff / 2)))
    return combine(*pads)


def make_gap_marker() -> tm.Trimesh:
    # Render-only marker for the adapter-to-retainer no-contact region.
    center_z = BIRD_Z - 3.45 - D.adapter_nose_gap / 2
    return box((7.8, 5.8, D.adapter_nose_gap), (D.pivot_x, D.pivot_y, center_z))


def make_retainer_screw(base_z: float) -> tm.Trimesh:
    shaft = cylinder(1.35, 8.2, (D.pivot_x, D.pivot_y, base_z - 0.2))
    head = cylinder(2.8, 1.55, (D.pivot_x, D.pivot_y, base_z - 4.25))
    return combine(shaft, head)


def face_colors(triangles: np.ndarray, color: str, opacity: float) -> np.ndarray:
    edge_a = triangles[:, 1] - triangles[:, 0]
    edge_b = triangles[:, 2] - triangles[:, 0]
    normals = np.cross(edge_a, edge_b)
    lengths = np.linalg.norm(normals, axis=1)
    lengths[lengths == 0] = 1
    normals /= lengths[:, None]
    key = np.asarray((-0.45, -0.55, 1.0), dtype=float)
    key /= np.linalg.norm(key)
    fill = np.asarray((0.8, 0.2, 0.3), dtype=float)
    fill /= np.linalg.norm(fill)
    light = 0.48 + 0.40 * np.abs(normals @ key) + 0.12 * np.abs(normals @ fill)
    rgb = np.clip(np.asarray(to_rgb(color))[None, :] * light[:, None], 0, 1)
    return np.column_stack([rgb, np.full(len(rgb), opacity)])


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
        keep = centroid_filter(triangles.mean(axis=1))
        triangles = triangles[keep]
    collection = Poly3DCollection(
        triangles,
        facecolors=face_colors(triangles, color, opacity),
        edgecolors="none",
        linewidths=0,
        zsort="average",
    )
    ax.add_collection3d(collection)


def number_marker(ax, number: int, point: tuple[float, float, float]) -> None:
    x, y, z = point
    ax.scatter([x], [y], [z], s=28, c="#17333B", depthshade=False, zorder=200)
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
        zorder=210,
        bbox={"boxstyle": "circle,pad=0.23", "facecolor": "white", "alpha": 0.95, "edgecolor": "#17333B"},
    )


def legend(fig, items: list[str], *, x: float = 0.024, y: float = 0.84, line_height: float = 0.052) -> None:
    for index, item in enumerate(items, start=1):
        fig.text(
            x,
            y - (index - 1) * line_height,
            f"{index}  {item}",
            fontsize=9.2,
            color="#17333B",
            ha="left",
            va="top",
            bbox={"boxstyle": "round,pad=0.28", "facecolor": "white", "alpha": 0.9, "edgecolor": "#C8D0CE"},
        )


def source_meshes() -> dict[str, tm.Trimesh]:
    paths = {
        "bird": ROOT / "work" / "folded.stl",
        "top": OUT / "enclosure-top-concept.stl",
        "bottom": OUT / "enclosure-bottom-concept.stl",
        "cup": OUT / "pivot-drive-cup.stl",
        "adapter": OUT / "pivot-adapter.stl",
        "horn": OUT / "pivot-horn.stl",
    }
    return {name: load_mesh(path) for name, path in paths.items()}


def render_exploded(meshes: dict[str, tm.Trimesh], path: Path) -> None:
    fig = plt.figure(figsize=(12, 8), dpi=150, facecolor="#F4F2EC")
    ax = fig.add_axes([0.31, 0.03, 0.67, 0.91], projection="3d", facecolor="#F4F2EC")
    ax.set_proj_type("ortho")
    ax.set_xlim(-74, 74)
    ax.set_ylim(-72, 72)
    ax.set_zlim(-24, 84)
    ax.set_box_aspect((148, 144, 108))
    ax.view_init(elev=25, azim=-53)
    ax.set_axis_off()

    bird_z = 64.0
    add_mesh(ax, moved(meshes["bird"], (0, 0, bird_z)), COLORS["bird"])
    add_mesh(ax, moved(meshes["cup"], (D.pivot_x, D.pivot_y, bird_z)), COLORS["cup"])
    add_mesh(ax, moved(meshes["adapter"], (D.pivot_x, D.pivot_y, bird_z - 8.0)), COLORS["adapter"])
    add_mesh(ax, moved(meshes["horn"], (D.pivot_x, D.pivot_y, bird_z - 14.0)), COLORS["horn"])
    add_mesh(ax, make_retainer_screw(bird_z - 0.5), COLORS["metal"])

    add_mesh(ax, meshes["top"], COLORS["top"], 0.20)
    add_mesh(ax, make_supports(), COLORS["support"])
    add_mesh(ax, make_sg90(), COLORS["servo"])
    add_mesh(ax, make_teensy(), COLORS["teensy"])
    add_mesh(ax, make_wire_keepout(), COLORS["wire"], 0.20)
    add_mesh(ax, make_sensor_proxy(), COLORS["sensor"])
    add_mesh(ax, make_usb_proxy(), COLORS["usb"])
    add_mesh(ax, moved(meshes["bottom"], (0, 0, -16.0)), COLORS["bottom"], 0.92)

    marker_points = [
        (5, 0, 75),
        (D.pivot_x, D.pivot_y, 54),
        (D.pivot_x, D.pivot_y, 47),
        (D.pivot_x + 5.5, D.pivot_y, 23),
        (-35, 35, 29),
        (-5, -27, 25),
        (36.5, 9, 30),
        (56, -16, 18),
        (0, 0, -13),
    ]
    for index, point in enumerate(marker_points, start=1):
        number_marker(ax, index, point)

    fig.text(0.024, 0.952, "CANARY SERVO ASSEMBLY — EXPLODED CONCEPT", fontsize=20, weight="bold", color="#17333B")
    fig.text(
        0.024,
        0.917,
        "Actual archived bird at full scale; colored mechanism/electronics envelopes are provisional.",
        fontsize=10.5,
        color="#53666C",
    )
    legend(
        fig,
        [
            "Archived two-part bird / wing",
            "Screw-retained drive cup + D-key anti-rotation; Ø2.9 pilot",
            "Split one-orientation adapter; counterbore and fit TBD",
            "Horn + SG90 envelope; coaxial torque path*",
            "Top shell, recess, and three independent supports*",
            "Teensy 4.0 PCB + 20 mm Dupont/wire keepout*",
            "Unidentified STCC4 carrier and vent zone*",
            "USB adapter proxy — exact part required*",
            "Circular bottom insert with four recessed screws*",
        ],
        y=0.84,
        line_height=0.054,
    )
    fig.text(
        0.024,
        0.08,
        "* PROVISIONAL — not print-validated. Exploded spacing is illustrative, not an assembly dimension.",
        fontsize=10.2,
        color="#A13C32",
    )
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def render_cutaway(meshes: dict[str, tm.Trimesh], path: Path) -> None:
    fig = plt.figure(figsize=(12, 8), dpi=150, facecolor="#F4F2EC")
    ax = fig.add_axes([0.33, 0.03, 0.65, 0.91], projection="3d", facecolor="#F4F2EC")
    ax.set_proj_type("ortho")
    ax.set_xlim(-68, 68)
    ax.set_ylim(-45, 45)
    ax.set_zlim(-4, 60)
    ax.set_box_aspect((136, 90, 56))
    ax.view_init(elev=4, azim=-90)
    ax.set_axis_off()

    add_mesh(
        ax,
        meshes["top"],
        COLORS["top"],
        0.24,
        centroid_filter=lambda c: c[:, 1] <= 2.0,
    )
    add_mesh(ax, meshes["bottom"], COLORS["bottom"], 0.75)
    add_mesh(ax, make_supports(), COLORS["support"])
    add_mesh(ax, moved(meshes["bird"], (0, 0, BIRD_Z)), COLORS["bird"], 0.95)

    add_mesh(ax, moved(meshes["cup"], (D.pivot_x, D.pivot_y, BIRD_Z)), COLORS["cup"])
    add_mesh(ax, moved(meshes["adapter"], (D.pivot_x, D.pivot_y, BIRD_Z)), COLORS["adapter"])
    add_mesh(ax, moved(meshes["horn"], (D.pivot_x, D.pivot_y, BIRD_Z)), COLORS["horn"])
    add_mesh(ax, make_gap_marker(), COLORS["gap"], 0.82)
    add_mesh(ax, make_sg90(), COLORS["servo"], 0.86)

    # The keepout and boards remain faint context in the cutaway.
    add_mesh(ax, make_teensy(), COLORS["teensy"], 0.62)
    add_mesh(ax, make_wire_keepout(), COLORS["wire"], 0.10)
    add_mesh(ax, make_sensor_proxy(), COLORS["sensor"], 0.58)
    add_mesh(ax, make_usb_proxy(), COLORS["usb"], 0.58)

    marker_points = [
        (-13, 22, 31.2),
        (13, 0, 30.6),
        (D.pivot_x, D.pivot_y, BIRD_Z - 3.45 - D.adapter_nose_gap / 2),
        (D.pivot_x, D.pivot_y, BIRD_Z - 0.28),
        (D.pivot_x + 5.5, D.pivot_y, 18),
        (-5, -27, 16),
    ]
    for index, point in enumerate(marker_points, start=1):
        number_marker(ax, index, point)

    fig.text(0.024, 0.952, "ASSEMBLED SIDE CUTAWAY — CLEARANCE INTENT", fontsize=20, weight="bold", color="#17333B")
    fig.text(
        0.024,
        0.917,
        "Cutaway is explanatory: the hidden shell half is suppressed to expose supports and drive stack.",
        fontsize=10.5,
        color="#53666C",
    )
    legend(
        fig,
        [
            "Three-point support touches the bird at 1.2 mm standoff*",
            "Deck remains below the bird; servo hardware carries no body load",
            "0.75 mm adapter nose gap prevents retainer preload*",
            "0.55 mm retainer/body axial clearance*",
            "SG90 output axis is coaxial with the wing pivot*",
            "20 mm Dupont/header + wire-bend keepout*",
        ],
        y=0.84,
        line_height=0.057,
    )
    fig.text(
        0.024,
        0.14,
        "ARCHIVED: Ø7.0 shaft / Ø7.6 bore   |   USER: Ø2.9 axial hole",
        fontsize=10.2,
        weight="bold",
        color="#8E3A1A",
    )
    fig.text(
        0.024,
        0.10,
        "PROVISIONAL: counterbore, press fit, supports, enclosure, horn, fasteners, boards, and cable",
        fontsize=9.6,
        color="#A13C32",
    )
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def make_overview(exploded_path: Path, cutaway_path: Path, out_path: Path) -> None:
    exploded = Image.open(exploded_path).convert("RGB")
    cutaway = Image.open(cutaway_path).convert("RGB")
    width = max(exploded.width, cutaway.width)
    header = 94
    gap = 18
    footer = 50
    sheet = Image.new("RGB", (width, header + exploded.height + gap + cutaway.height + footer), "white")
    sheet.paste(exploded, ((width - exploded.width) // 2, header))
    sheet.paste(cutaway, ((width - cutaway.width) // 2, header + exploded.height + gap))
    draw = ImageDraw.Draw(sheet)
    bold = Path("C:/Windows/Fonts/segoeuib.ttf")
    regular = Path("C:/Windows/Fonts/segoeui.ttf")
    title_font = ImageFont.truetype(str(bold), 34) if bold.exists() else ImageFont.load_default()
    note_font = ImageFont.truetype(str(regular), 18) if regular.exists() else ImageFont.load_default()
    draw.text((28, 18), "CANARY SERVO + ENCLOSURE — INTEGRATED CONCEPT", fill="#17333B", font=title_font)
    draw.text(
        (30, 60),
        "Geometry-derived views using the archived bird. Proxies and starred dimensions require hardware confirmation.",
        fill="#53666C",
        font=note_font,
    )
    draw.text(
        (30, sheet.height - 38),
        "Not for print: no physical fit, fastener, material, thermal, airflow, or wire-routing test has been performed.",
        fill="#A13C32",
        font=note_font,
    )
    sheet.save(out_path)


def validate(meshes: dict[str, tm.Trimesh], path: Path) -> None:
    lines = []
    for name, mesh in meshes.items():
        lines.append(
            f"{name}: watertight={mesh.is_watertight}, bodies={mesh.body_count}, "
            f"extents={mesh.extents[0]:.3f} x {mesh.extents[1]:.3f} x {mesh.extents[2]:.3f} mm"
        )
        if not mesh.is_watertight:
            raise AssertionError(f"{name} is not watertight")

    bird = moved(meshes["bird"], (0, 0, BIRD_Z))
    bird_back = float(bird.bounds[0, 2])
    no_rub_gap = bird_back - D.deck_top_z
    if abs(no_rub_gap - D.bird_standoff) > 1e-6:
        raise AssertionError(f"bird/deck gap {no_rub_gap} != {D.bird_standoff}")

    cup = moved(meshes["cup"], (D.pivot_x, D.pivot_y, BIRD_Z))
    retainer_clearance = bird_back - float(cup.bounds[1, 2])
    if abs(retainer_clearance - D.retainer_body_clearance) > 1e-3:
        raise AssertionError(
            f"retainer/body clearance {retainer_clearance} != {D.retainer_body_clearance}"
        )

    pivot_report = (OUT / "pivot-validation.txt").read_text(encoding="utf-8")
    enclosure_report = (OUT / "enclosure-validation.txt").read_text(encoding="utf-8")
    if "wing/cup anti-rotation engagement=1.000 mm" not in pivot_report:
        raise AssertionError("pivot report does not contain the expected D-key validation")
    if "Result: no unintended overlap among the checked placeholder envelopes." not in enclosure_report:
        raise AssertionError("enclosure report does not contain the expected zero-overlap result")

    lines.extend(
        [
            f"bird/deck no-rub gap: {no_rub_gap:.3f} mm (provisional)",
            f"retainer/body axial clearance: {retainer_clearance:.3f} mm (provisional)",
            f"adapter nose no-contact gap: {D.adapter_nose_gap:.3f} mm (provisional; inherited from pivot concept)",
            "wing/cup D-key anti-rotation: 1.0 mm axial engagement with 0.15 mm nominal socket clearance (provisional)",
            "split adapter compliance intent: 1.8 mm engagement, ±2 degrees / ±0.25 mm; not structurally validated",
            f"Dupont/header wire keepout height: {D.wire_keepout_height:.1f} mm (provisional)",
            "SG90 output envelope is centered on the archived wing pivot axis.",
            "STCC4 object is an unidentified carrier envelope, not the bare 4 x 3 mm LGA sensor.",
            "USB object is an unidentified adapter envelope; exact part is required.",
            "Referenced pivot report confirms the provisional 1.0 mm D-key engagement and split-adapter clearances.",
            "Referenced enclosure report confirms zero overlap for its checked placeholder envelopes.",
            "No integrated collision, airflow, thermal, screw, thread, press-fit, or physical print test has been completed.",
        ]
    )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def main() -> None:
    meshes = source_meshes()
    validate(meshes, OUT / "integrated-validation.txt")
    exploded = OUT / "integrated-exploded.png"
    cutaway = OUT / "integrated-side-cutaway.png"
    render_exploded(meshes, exploded)
    render_cutaway(meshes, cutaway)
    make_overview(exploded, cutaway, OUT / "integrated-overview.png")
    print("wrote", exploded)
    print("wrote", cutaway)
    print("wrote", OUT / "integrated-overview.png")
    print("wrote", OUT / "integrated-validation.txt")


if __name__ == "__main__":
    main()
