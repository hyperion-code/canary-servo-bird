"""Generate printable 1-inch directional-feather texture study coupons.

The four height-field solids in this study are geometry, not shader bump maps.
They are intended to compare surface language before any texture is mapped onto
the Canary. Dimensions and feature scales are provisional until sliced and
physically printed with the target nozzle, material, and orientation.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LightSource, LinearSegmentedColormap
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import trimesh as tm


ROOT = Path(__file__).resolve().parent.parent
MESH_DIR = ROOT / "work" / "feather-texture-coupons"
HANDOFF_DIR = ROOT / "collaboration" / "ian"

COUPON_SIZE = 25.4
BASE_THICKNESS = 1.6
GRID_STEP = 0.2
GRID_COUNT = int(round(COUPON_SIZE / GRID_STEP)) + 1


@dataclass(frozen=True)
class CouponSpec:
    key: str
    name: str
    intent: str
    nominal_relief: float
    direction_label: str


SPECS = (
    CouponSpec(
        "a-swept-microbarbs",
        "A  Swept micro-barbs",
        "Closest to directional fuzzy skin",
        0.38,
        "flow ↘",
    ),
    CouponSpec(
        "b-herringbone-vanes",
        "B  Rachis + herringbone vanes",
        "Anatomical shaft-and-barb read",
        0.45,
        "flow ↓",
    ),
    CouponSpec(
        "c-overlapping-shingles",
        "C  Overlapping contour feathers",
        "Strongest layered feather silhouette",
        0.62,
        "flow ↓",
    ),
    CouponSpec(
        "d-wind-combed-flow",
        "D  Wind-combed flow lines",
        "Subtle continuous plumage grain",
        0.33,
        "flow ↘",
    ),
)


def coordinate_grid() -> tuple[np.ndarray, np.ndarray]:
    axis = np.linspace(-COUPON_SIZE / 2, COUPON_SIZE / 2, GRID_COUNT)
    return np.meshgrid(axis, axis, indexing="xy")


def capsule_ridge(
    x: np.ndarray,
    y: np.ndarray,
    *,
    center_s: float,
    center_t: float,
    direction: np.ndarray,
    length: float,
    width: float,
    height: float,
) -> np.ndarray:
    """A tapered, soft-edged ridge in direction/perpendicular coordinates."""

    perpendicular = np.asarray((-direction[1], direction[0]))
    s = x * direction[0] + y * direction[1] - center_s
    t = x * perpendicular[0] + y * perpendicular[1] - center_t
    progress = s / length + 0.5
    support = (progress >= 0.0) & (progress <= 1.0)
    taper_width = width * (0.98 - 0.42 * progress)
    taper_width = np.maximum(taper_width, width * 0.42)
    cross = np.exp(-((2.0 * t / taper_width) ** 4))
    end_envelope = np.sin(np.pi * np.clip(progress, 0.0, 1.0)) ** 0.42
    lean = 0.78 + 0.22 * np.clip(progress, 0.0, 1.0)
    return np.where(support, height * cross * end_envelope * lean, 0.0)


def swept_microbarbs(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    direction = np.asarray((0.34, -0.94), dtype=float)
    direction /= np.linalg.norm(direction)
    height = np.zeros_like(x)
    rng = np.random.default_rng(240319)
    for row_index, center_t in enumerate(np.arange(-18.0, 18.1, 0.86)):
        phase = 1.35 if row_index % 2 else 0.0
        for center_s in np.arange(-19.0 + phase, 19.1, 2.70):
            ridge = capsule_ridge(
                x,
                y,
                center_s=center_s + rng.uniform(-0.22, 0.22),
                center_t=center_t + rng.uniform(-0.07, 0.07),
                direction=direction,
                length=rng.uniform(3.05, 3.65),
                width=rng.uniform(0.50, 0.62),
                height=rng.uniform(0.30, 0.38),
            )
            height = np.maximum(height, ridge)
    return np.clip(height, 0.0, 0.38)


def feather_vane(
    x: np.ndarray,
    y: np.ndarray,
    center_x: float,
    center_y: float,
    *,
    length: float = 8.2,
    width: float = 4.8,
) -> np.ndarray:
    u = x - center_x
    v = -(y - center_y)
    progress = v / length + 0.5
    half_width = (width / 2) * (1.02 - 0.74 * np.clip(progress, 0.0, 1.0) ** 1.35)
    inside = (progress >= 0.0) & (progress <= 1.0) & (np.abs(u) <= half_width)
    radial = np.clip(1.0 - (u / np.maximum(half_width, 0.01)) ** 2, 0.0, 1.0)
    body = 0.055 * radial**1.2 * (0.70 + 0.30 * progress)
    shaft = 0.34 * np.exp(-((u / 0.29) ** 4)) * np.sin(np.pi * np.clip(progress, 0, 1)) ** 0.3

    barbs = np.zeros_like(x)
    for root in np.linspace(-2.6, 2.6, 7):
        line = root + 0.48 * np.abs(u)
        ridge = 0.18 * np.exp(-(((v - line) / 0.21) ** 4))
        ridge *= np.clip((np.abs(u) - 0.18) / 0.55, 0.0, 1.0)
        barbs = np.maximum(barbs, ridge)

    texture = body + np.maximum(shaft, barbs)
    return np.where(inside, texture, 0.0)


def herringbone_vanes(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    height = np.zeros_like(x)
    for row_index, center_y in enumerate(np.arange(-14.0, 15.0, 6.7)):
        offset = 2.55 if row_index % 2 else 0.0
        for center_x in np.arange(-15.5 + offset, 16.0, 5.1):
            height = np.maximum(height, feather_vane(x, y, center_x, center_y))
    return np.clip(height, 0.0, 0.45)


def contour_shingle(
    x: np.ndarray,
    y: np.ndarray,
    center_x: float,
    top_y: float,
    *,
    length: float = 4.8,
    width: float = 3.35,
) -> np.ndarray:
    u = x - center_x
    progress = (top_y - y) / length
    clipped = np.clip(progress, 0.0, 1.0)
    half_width = (width / 2) * (0.96 - 0.74 * clipped + 0.08 * np.sin(np.pi * clipped))
    inside = (progress >= 0.0) & (progress <= 1.0) & (np.abs(u) <= half_width)
    across = np.clip(1.0 - (u / np.maximum(half_width, 0.01)) ** 2, 0.0, 1.0) ** 0.62
    rise = 0.09 + 0.53 * clipped**1.35
    center_fold = 0.035 * np.exp(-((u / 0.34) ** 2))
    return np.where(inside, across * rise + center_fold, 0.0)


def overlapping_shingles(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    height = np.zeros_like(x)
    for row_index, top_y in enumerate(np.arange(15.0, -16.0, -2.55)):
        offset = 1.65 if row_index % 2 else 0.0
        for center_x in np.arange(-15.0 + offset, 15.1, 3.3):
            height = np.maximum(height, contour_shingle(x, y, center_x, top_y))
    return np.clip(height, 0.0, 0.62)


def wind_combed_flow(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    angle = np.deg2rad(19.0)
    direction = np.asarray((np.sin(angle), -np.cos(angle)))
    perpendicular = np.asarray((-direction[1], direction[0]))
    s = x * direction[0] + y * direction[1]
    t = x * perpendicular[0] + y * perpendicular[1]
    wander = 0.24 * np.sin(2 * np.pi * s / 10.8) + 0.08 * np.sin(2 * np.pi * s / 4.4 + 0.55)
    pitch = 0.96
    wrapped = np.mod(t - wander + pitch / 2, pitch) - pitch / 2
    primary = np.exp(-((wrapped / 0.18) ** 4))
    longitudinal = 0.86 + 0.14 * np.sin(2 * np.pi * s / 6.5 + 0.7 * np.sin(t / 3.0))
    secondary = 0.045 * np.exp(-(((np.abs(wrapped) - 0.38) / 0.08) ** 2))
    return np.clip(0.29 * primary * longitudinal + secondary, 0.0, 0.33)


GENERATORS = {
    "a-swept-microbarbs": swept_microbarbs,
    "b-herringbone-vanes": herringbone_vanes,
    "c-overlapping-shingles": overlapping_shingles,
    "d-wind-combed-flow": wind_combed_flow,
}


def heightfield_mesh(x: np.ndarray, y: np.ndarray, relief: np.ndarray) -> tm.Trimesh:
    rows, columns = relief.shape
    top_vertices = np.column_stack((x.ravel(), y.ravel(), (BASE_THICKNESS + relief).ravel()))
    faces: list[tuple[int, int, int]] = []
    for row in range(rows - 1):
        for column in range(columns - 1):
            lower_left = row * columns + column
            lower_right = lower_left + 1
            upper_left = lower_left + columns
            upper_right = upper_left + 1
            faces.append((lower_left, lower_right, upper_right))
            faces.append((lower_left, upper_right, upper_left))

    boundary_top: list[int] = []
    boundary_top.extend(range(0, columns))
    boundary_top.extend(row * columns + columns - 1 for row in range(1, rows))
    boundary_top.extend((rows - 1) * columns + column for column in range(columns - 2, -1, -1))
    boundary_top.extend(row * columns for row in range(rows - 2, 0, -1))

    boundary_xy = top_vertices[np.asarray(boundary_top), :2]
    bottom_start = len(top_vertices)
    bottom_vertices = np.column_stack((boundary_xy, np.zeros(len(boundary_xy))))
    center_index = bottom_start + len(bottom_vertices)
    vertices = np.vstack((top_vertices, bottom_vertices, np.asarray([[0.0, 0.0, 0.0]])))

    for index, top_0 in enumerate(boundary_top):
        next_index = (index + 1) % len(boundary_top)
        top_1 = boundary_top[next_index]
        bottom_0 = bottom_start + index
        bottom_1 = bottom_start + next_index
        faces.append((top_0, bottom_1, top_1))
        faces.append((top_0, bottom_0, bottom_1))
        faces.append((center_index, bottom_1, bottom_0))

    mesh = tm.Trimesh(vertices=vertices, faces=np.asarray(faces, dtype=np.int64), process=True)
    if mesh.volume < 0:
        mesh.invert()
    return mesh


def add_coupon_to_axis(ax, x: np.ndarray, y: np.ndarray, relief: np.ndarray, spec: CouponSpec) -> None:
    yellow = LinearSegmentedColormap.from_list(
        "canary-yellow", ["#7D5700", "#D99400", "#FFD43A", "#FFF0A0"]
    )
    light = LightSource(azdeg=315, altdeg=32)
    top = BASE_THICKNESS + relief
    rgb = light.shade(top, cmap=yellow, vert_exag=2.6, blend_mode="soft")
    ax.plot_surface(
        x, y, top, rstride=1, cstride=1, facecolors=rgb,
        linewidth=0, antialiased=True, shade=False,
    )

    edges = (
        (x[0, :], y[0, :], top[0, :]),
        (x[:, -1], y[:, -1], top[:, -1]),
        (x[-1, ::-1], y[-1, ::-1], top[-1, ::-1]),
        (x[::-1, 0], y[::-1, 0], top[::-1, 0]),
    )
    for edge_x, edge_y, edge_z in edges:
        strip_x = np.vstack((edge_x, edge_x))
        strip_y = np.vstack((edge_y, edge_y))
        strip_z = np.vstack((edge_z, np.zeros_like(edge_z)))
        ax.plot_surface(strip_x, strip_y, strip_z, color="#C89200", linewidth=0, shade=True)

    half = COUPON_SIZE / 2
    ax.set_xlim(-half - 1.0, half + 1.0)
    ax.set_ylim(-half - 1.0, half + 1.0)
    ax.set_zlim(0.0, BASE_THICKNESS + 2.0)
    ax.set_box_aspect((1.0, 1.0, 0.26))
    ax.view_init(elev=37, azim=-56)
    ax.set_axis_off()
    ax.set_title(spec.name, loc="left", fontsize=14, fontweight="bold", color="#17333B", pad=0)
    ax.text2D(0.01, 0.055, spec.intent, transform=ax.transAxes, fontsize=9.5, color="#53666C")
    ax.text2D(
        0.01, 0.012,
        f"25.4 × 25.4 mm  •  {spec.nominal_relief:.2f} mm max relief*",
        transform=ax.transAxes, fontsize=9.0, color="#8A3A18",
    )
    ax.text2D(0.82, 0.012, spec.direction_label, transform=ax.transAxes, fontsize=10, fontweight="bold", color="#17333B")


def render_oblique_sheet(
    x: np.ndarray,
    y: np.ndarray,
    reliefs: dict[str, np.ndarray],
    path: Path,
) -> None:
    background = "#F3F0E8"
    figure = plt.figure(figsize=(14, 10.5), dpi=180, facecolor=background)
    figure.text(0.035, 0.980, "DIRECTIONAL FEATHER TEXTURE — 1 in COUPON STUDY", fontsize=21, fontweight="bold", color="#17333B", va="top")
    figure.text(
        0.035, 0.946,
        "Geometry-derived surfaces at identical scale and lighting; all dimensions are provisional pending Bambu slicing and a physical print.",
        fontsize=10.5, color="#53666C", va="top",
    )
    for index, spec in enumerate(SPECS, start=1):
        ax = figure.add_subplot(2, 2, index, projection="3d", facecolor=background)
        add_coupon_to_axis(ax, x, y, reliefs[spec.key], spec)
    figure.text(
        0.5, 0.018,
        "* Flat coupons compare style and feature scale only. Curved-surface mapping, print orientation, nozzle/material response, and optional low-amplitude fuzz remain untested.",
        ha="center", fontsize=9.2, color="#8A3A18",
    )
    figure.subplots_adjust(left=0.015, right=0.985, top=0.885, bottom=0.055, wspace=0.02, hspace=0.13)
    figure.savefig(path, facecolor=figure.get_facecolor())
    plt.close(figure)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidate = Path("C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf")
    if candidate.exists():
        return ImageFont.truetype(str(candidate), size)
    return ImageFont.load_default()


def render_top_sheet(reliefs: dict[str, np.ndarray], path: Path) -> None:
    panel = 760
    margin = 54
    header = 116
    footer = 66
    gap = 32
    canvas = Image.new("RGB", (2 * panel + 2 * margin + gap, header + 2 * panel + gap + footer), "#F3F0E8")
    draw = ImageDraw.Draw(canvas)
    draw.text((margin, 22), "TOP VIEW — FEATHER RHYTHM AND DIRECTION", fill="#17333B", font=font(30, True))
    draw.text((margin, 67), "Relief-shaded geometry; each square is exactly 25.4 × 25.4 mm.", fill="#53666C", font=font(19))

    cmap = LinearSegmentedColormap.from_list(
        "canary-yellow-top", ["#6B4D00", "#C58300", "#FFD43A", "#FFF3B4"]
    )
    light = LightSource(azdeg=315, altdeg=28)
    for index, spec in enumerate(SPECS):
        row, column = divmod(index, 2)
        left = margin + column * (panel + gap)
        top = header + row * (panel + gap)
        shaded = light.shade(reliefs[spec.key], cmap=cmap, vert_exag=4.0, blend_mode="soft")
        image = Image.fromarray(np.uint8(np.clip(shaded[:, :, :3], 0, 1) * 255), "RGB")
        image = image.resize((panel, panel), Image.Resampling.LANCZOS)
        canvas.paste(image, (left, top))
        draw.rectangle((left, top, left + panel - 1, top + panel - 1), outline="#A98B39", width=2)
        draw.rounded_rectangle((left + 14, top + 14, left + 500, top + 82), radius=10, fill="#F3F0E8", outline="#D2C8AA", width=2)
        draw.text((left + 30, top + 24), spec.name, fill="#17333B", font=font(23, True))
        draw.text((left + 30, top + 54), spec.intent, fill="#53666C", font=font(16))
        if "↓" in spec.direction_label:
            arrow_start = (left + panel - 68, top + 40)
            arrow_end = (left + panel - 68, top + 105)
        else:
            arrow_start = (left + panel - 94, top + 50)
            arrow_end = (left + panel - 42, top + 88)
        draw.line((*arrow_start, *arrow_end), fill="#17333B", width=6)
        vector = np.asarray(arrow_start, dtype=float) - np.asarray(arrow_end, dtype=float)
        vector /= np.linalg.norm(vector)
        normal = np.asarray((-vector[1], vector[0]))
        tip = np.asarray(arrow_end, dtype=float)
        draw.polygon(
            [tuple(tip), tuple(tip + 22 * vector + 10 * normal), tuple(tip + 22 * vector - 10 * normal)],
            fill="#17333B",
        )

    draw.text(
        (canvas.width // 2, canvas.height - 38),
        "Visual study only — no option has been approved or print-validated.",
        anchor="mm", fill="#8A3A18", font=font(18, True),
    )
    canvas.save(path)


def validate_and_export(
    x: np.ndarray,
    y: np.ndarray,
    reliefs: dict[str, np.ndarray],
) -> list[str]:
    MESH_DIR.mkdir(parents=True, exist_ok=True)
    report = [
        "Directional feather texture coupon study",
        f"nominal coupon planform: {COUPON_SIZE:.3f} x {COUPON_SIZE:.3f} mm",
        f"base thickness: {BASE_THICKNESS:.3f} mm (provisional)",
        f"height-field sample pitch: {GRID_STEP:.3f} mm",
        "All feature scales are provisional and require slicing plus a physical test.",
        "Bambu Studio fuzzy skin is wall-normal random jitter; these directed patterns are modeled relief.",
        "",
    ]
    for spec in SPECS:
        relief = reliefs[spec.key]
        mesh = heightfield_mesh(x, y, relief)
        path = MESH_DIR / f"{spec.key}-25p4mm.stl"
        mesh.export(path)
        loaded = tm.load_mesh(path, process=True)
        if not isinstance(loaded, tm.Trimesh):
            raise TypeError(f"{path} did not reload as a single mesh")
        if not loaded.is_watertight or not loaded.is_volume:
            raise AssertionError(f"{spec.key} is not a watertight solid")
        extents = loaded.extents
        if not np.allclose(extents[:2], (COUPON_SIZE, COUPON_SIZE), atol=1e-4):
            raise AssertionError((spec.key, extents))
        report.extend(
            [
                f"{spec.name}",
                f"  STL: {path.relative_to(ROOT).as_posix()}",
                f"  watertight={loaded.is_watertight}, volume={loaded.is_volume}, winding_consistent={loaded.is_winding_consistent}",
                f"  bounds={extents[0]:.3f} x {extents[1]:.3f} x {extents[2]:.3f} mm",
                f"  measured max relief={float(relief.max()):.3f} mm; faces={len(loaded.faces)}",
            ]
        )
    report.extend(
        [
            "",
            "Not checked: slicing behavior, minimum printable ridge width, overhang quality, tactile result, curved-bird mapping, seam placement, material shrink, or physical appearance.",
            "A flat coupon does not reproduce native fuzzy skin on its top face; the top texture here is explicit mesh geometry.",
        ]
    )
    (MESH_DIR / "validation.txt").write_text("\n".join(report) + "\n", encoding="utf-8", newline="\n")
    return report


def main() -> None:
    MESH_DIR.mkdir(parents=True, exist_ok=True)
    HANDOFF_DIR.mkdir(parents=True, exist_ok=True)
    x, y = coordinate_grid()
    reliefs: dict[str, np.ndarray] = {}
    for spec in SPECS:
        relief = GENERATORS[spec.key](x, y)
        reliefs[spec.key] = relief * (spec.nominal_relief / float(relief.max()))
    report = validate_and_export(x, y, reliefs)
    render_oblique_sheet(x, y, reliefs, HANDOFF_DIR / "feather-texture-options-oblique.png")
    render_top_sheet(reliefs, HANDOFF_DIR / "feather-texture-options-top.png")
    print("\n".join(report))
    print(f"wrote {HANDOFF_DIR / 'feather-texture-options-oblique.png'}")
    print(f"wrote {HANDOFF_DIR / 'feather-texture-options-top.png'}")


if __name__ == "__main__":
    main()
