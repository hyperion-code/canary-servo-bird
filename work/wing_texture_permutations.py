"""Render 36 deterministic A/C/D feather-texture studies on the Canary wing.

This is a style-search visualization, not a printable wing revision. The four
controls and sixteen raw blends use a fixed global texture field. The matching
sixteen K-series blends use the same weights after arranging the grain in
gently nested feather layers that progress down the canonical wing.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib.colors import LightSource, LinearSegmentedColormap
from matplotlib.path import Path as MplPath
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import trimesh as tm


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "collaboration" / "ian"
DATA = ROOT / "work" / "wing-texture-permutations"

SCALE = 80.0 / 58.07945
GRID_STEP = 0.15
MAX_MIX_RELIEF = 0.34


@dataclass(frozen=True)
class MixSpec:
    index: int
    a: int
    c: int
    d: int

    @property
    def weight_label(self) -> str:
        return f"A{self.a:02d}  C{self.c:02d}  D{self.d:02d}"


@dataclass(frozen=True)
class Variant:
    key: str
    title: str
    subtitle: str
    group: str
    mix: MixSpec | None
    relief: np.ndarray
    macro: np.ndarray


MIXES = (
    MixSpec(1, 10, 0, 90),
    MixSpec(2, 20, 0, 80),
    MixSpec(3, 35, 0, 65),
    MixSpec(4, 50, 0, 50),
    MixSpec(5, 0, 10, 90),
    MixSpec(6, 0, 20, 80),
    MixSpec(7, 0, 35, 65),
    MixSpec(8, 0, 50, 50),
    MixSpec(9, 10, 10, 80),
    MixSpec(10, 20, 10, 70),
    MixSpec(11, 10, 20, 70),
    MixSpec(12, 25, 25, 50),
    MixSpec(13, 40, 10, 50),
    MixSpec(14, 10, 40, 50),
    MixSpec(15, 35, 25, 40),
    MixSpec(16, 25, 35, 40),
)


def source_point(x: float, y: float) -> np.ndarray:
    return np.asarray(((x - 108.0) * SCALE, (79.0 - y) * SCALE), dtype=float)


def arc_through_three(start: np.ndarray, middle: np.ndarray, end: np.ndarray, count: int) -> np.ndarray:
    matrix = 2.0 * np.asarray((middle - start, end - start))
    rhs = np.asarray(
        (
            np.dot(middle, middle) - np.dot(start, start),
            np.dot(end, end) - np.dot(start, start),
        )
    )
    center = np.linalg.solve(matrix, rhs)
    angles = np.arctan2(
        np.asarray((start[1], middle[1], end[1])) - center[1],
        np.asarray((start[0], middle[0], end[0])) - center[0],
    )
    ccw_end = (angles[2] - angles[0]) % (2.0 * np.pi)
    ccw_middle = (angles[1] - angles[0]) % (2.0 * np.pi)
    delta = ccw_end if ccw_middle <= ccw_end else -((angles[0] - angles[2]) % (2.0 * np.pi))
    theta = angles[0] + np.linspace(0.0, delta, count)
    radius = np.linalg.norm(start - center)
    return center + radius * np.column_stack((np.cos(theta), np.sin(theta)))


def cubic_bezier(start: np.ndarray, control_1: np.ndarray, control_2: np.ndarray, end: np.ndarray, count: int) -> np.ndarray:
    t = np.linspace(0.0, 1.0, count)[:, None]
    return (
        (1.0 - t) ** 3 * start
        + 3.0 * (1.0 - t) ** 2 * t * control_1
        + 3.0 * (1.0 - t) * t**2 * control_2
        + t**3 * end
    )


def source_profile_outline() -> np.ndarray:
    root_left = source_point(97.8, 75.6)
    crown = source_point(107.075, 66.325)
    root_right = source_point(116.35, 75.6)
    distal_tip = source_point(116.35, 105.52)
    control_1 = source_point(103.25, 99.6)
    control_2 = source_point(97.8, 90.8)
    shoulder = arc_through_three(root_left, crown, root_right, 100)
    trailing_line = np.linspace(root_right, distal_tip, 90)
    return_curve = cubic_bezier(distal_tip, control_1, control_2, root_left, 150)
    return np.vstack((shoulder[:-1], trailing_line[:-1], return_curve[:-1]))


def convex_hull_2d(points: np.ndarray) -> np.ndarray:
    unique = np.unique(np.round(points, 6), axis=0)
    ordered = unique[np.lexsort((unique[:, 1], unique[:, 0]))]

    def cross(origin: np.ndarray, first: np.ndarray, second: np.ndarray) -> float:
        vector_a = first - origin
        vector_b = second - origin
        return float(vector_a[0] * vector_b[1] - vector_a[1] * vector_b[0])

    lower: list[np.ndarray] = []
    for point in ordered:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], point) <= 0.0:
            lower.pop()
        lower.append(point)
    upper: list[np.ndarray] = []
    for point in ordered[::-1]:
        while len(upper) >= 2 and cross(upper[-2], upper[-1], point) <= 0.0:
            upper.pop()
        upper.append(point)
    return np.asarray(lower[:-1] + upper[:-1])


def canonical_wing_outline() -> np.ndarray:
    loaded = tm.load_mesh(ROOT / "work" / "wing.stl", process=False)
    if not isinstance(loaded, tm.Trimesh):
        raise TypeError("work/wing.stl did not load as a mesh")
    hull = convex_hull_2d(np.asarray(loaded.vertices[:, :2], dtype=float))
    center = (hull.min(axis=0) + hull.max(axis=0)) / 2.0
    # The print-layout STL was rotated 180 degrees around Y. Mirror X back so
    # the study shows the assembled visible-face orientation.
    return np.column_stack((-(hull[:, 0] - center[0]), hull[:, 1] - center[1]))


def smoothstep(value: np.ndarray | float) -> np.ndarray:
    clipped = np.clip(value, 0.0, 1.0)
    return clipped * clipped * (3.0 - 2.0 * clipped)


def wrap_distance(value: np.ndarray, pitch: np.ndarray | float) -> np.ndarray:
    return (np.mod(value / pitch + 0.5, 1.0) - 0.5) * pitch


def build_domain(outline: np.ndarray) -> dict[str, np.ndarray]:
    x_axis = np.arange(outline[:, 0].min(), outline[:, 0].max() + GRID_STEP * 0.5, GRID_STEP)
    y_axis = np.arange(outline[:, 1].min(), outline[:, 1].max() + GRID_STEP * 0.5, GRID_STEP)
    x, y = np.meshgrid(x_axis, y_axis, indexing="xy")
    mask = MplPath(outline, closed=True).contains_points(np.column_stack((x.ravel(), y.ravel()))).reshape(x.shape)

    centerline = np.full(len(y_axis), np.nan)
    half_width = np.full(len(y_axis), np.nan)
    for row in range(len(y_axis)):
        columns = np.flatnonzero(mask[row])
        if len(columns) >= 2:
            left = x_axis[columns[0]]
            right = x_axis[columns[-1]]
            centerline[row] = (left + right) / 2.0
            half_width[row] = (right - left) / 2.0
    valid = np.flatnonzero(np.isfinite(centerline))
    centerline = np.interp(np.arange(len(y_axis)), valid, centerline[valid])
    half_width = np.interp(np.arange(len(y_axis)), valid, half_width[valid])
    half_width = np.maximum(half_width, GRID_STEP)

    center_2d = centerline[:, None]
    width_2d = half_width[:, None]
    u = (x - center_2d) / width_2d
    down = y_axis.max() - y
    down_norm = down / (y_axis.max() - y_axis.min())
    soft_sweep = 0.42 * np.sin(2.0 * np.pi * down / 29.0) + 0.12 * np.sin(
        2.0 * np.pi * down / 12.5 + 0.4
    )
    down_t = x - soft_sweep

    # Broad cross-wing layer edges bow gently instead of aiming every mark at
    # a common origin. This is the requested down-wing feather-row structure:
    # repeated overlapping bands, with D-like grain running inside them.
    layer_coordinate = (
        down
        + 1.15 * u**2
        + 0.45 * u
        + 0.18 * np.sin(2.0 * np.pi * down / 24.0)
    )
    layer_pitch = 6.2
    layer_distance = np.abs(wrap_distance(layer_coordinate, layer_pitch))
    layer_edge = np.exp(-((layer_distance / 0.82) ** 4))
    layer_phase = np.mod(layer_coordinate, layer_pitch) / layer_pitch
    approximate_edge_distance = np.maximum(0.0, (1.0 - np.abs(u)) * width_2d)
    edge_fade = smoothstep((approximate_edge_distance - 0.65) / 1.15)

    source_outline = source_profile_outline()
    source_center = (source_outline.min(axis=0) + source_outline.max(axis=0)) / 2.0
    pivot = source_point(107.075, 75.6) - source_center
    pivot_distance = np.hypot(x - pivot[0], y - pivot[1])
    pivot_fade = smoothstep((pivot_distance - 2.2) / 2.0)
    context_fade = edge_fade * (0.38 + 0.62 * pivot_fade)
    a_zone = np.clip(0.20 + 0.80 * layer_edge, 0.0, 1.0)
    layer_strength = 0.38 + 0.62 * smoothstep((down - 3.0) / 15.0)
    c_layers = (
        (0.08 + 0.92 * layer_phase**1.42)
        * layer_strength
        * (0.86 + 0.14 * np.cos(np.pi * np.clip(u, -1.0, 1.0)))
    )
    macro = (
        0.085
        * context_fade
        * np.clip(1.0 - u**2, 0.0, 1.0)
        * np.sin(np.pi * np.clip(down_norm, 0.0, 1.0))
    )

    return {
        "x": x,
        "y": y,
        "mask": mask,
        "u": u,
        "v": down_norm,
        "raw_s": 0.22 * x - 0.975 * y,
        "raw_t": 0.975 * x + 0.22 * y,
        "down_s": down,
        "down_t": down_t,
        "context_fade": context_fade,
        "a_zone": a_zone,
        "c_layers": np.where(mask, c_layers, 0.0),
        "macro": np.where(mask, macro, 0.0),
        "outline": outline,
    }


def d_flow(s: np.ndarray, t: np.ndarray, pitch_scale: np.ndarray | float = 1.0) -> np.ndarray:
    pitch = 0.98 * pitch_scale
    wander = 0.23 * np.sin(2.0 * np.pi * s / 11.2) + 0.07 * np.sin(2.0 * np.pi * s / 4.8 + 0.4)
    distance = wrap_distance(t - wander, pitch)
    ridge = np.exp(-((distance / 0.205) ** 4))
    longitudinal = 0.88 + 0.12 * np.sin(2.0 * np.pi * s / 7.0 + 0.35 * np.sin(t / 2.7))
    return ridge * longitudinal


def a_barbs(s: np.ndarray, t: np.ndarray) -> np.ndarray:
    pitch = 0.90
    row = np.floor(t / pitch)
    phase = np.mod(s + 0.47 * row, 3.55)
    support = phase <= 3.05
    progress = np.clip(phase / 3.05, 0.0, 1.0)
    width = 0.205 * (1.0 - 0.34 * progress)
    distance = wrap_distance(t - 0.08 * np.sin(2.0 * np.pi * s / 8.0), pitch)
    cross = np.exp(-((distance / np.maximum(width, 0.08)) ** 4))
    ends = np.sin(np.pi * progress) ** 0.40
    return np.where(support, cross * ends, 0.0)


def c_shingles(s: np.ndarray, t: np.ndarray, mask: np.ndarray) -> np.ndarray:
    height = np.zeros_like(s)
    s_min = float(np.nanmin(s[mask])) - 5.0
    s_max = float(np.nanmax(s[mask])) + 5.0
    t_min = float(np.nanmin(t[mask])) - 4.0
    t_max = float(np.nanmax(t[mask])) + 4.0
    for row_index, top_s in enumerate(np.arange(s_min, s_max, 2.75)):
        offset = 1.75 if row_index % 2 else 0.0
        for center_t in np.arange(t_min + offset, t_max, 3.5):
            progress = (s - top_s) / 5.0
            clipped = np.clip(progress, 0.0, 1.0)
            half_width = 1.72 * (0.96 - 0.73 * clipped + 0.08 * np.sin(np.pi * clipped))
            inside = (progress >= 0.0) & (progress <= 1.0) & (np.abs(t - center_t) <= half_width)
            across = np.clip(1.0 - ((t - center_t) / np.maximum(half_width, 0.01)) ** 2, 0.0, 1.0) ** 0.64
            rise = (0.12 + 0.88 * clipped**1.35) * across
            height = np.maximum(height, np.where(inside, rise, 0.0))
    return np.where(mask, height, 0.0)


def normalized(pattern: np.ndarray, mask: np.ndarray) -> np.ndarray:
    scale = float(np.nanpercentile(pattern[mask], 99.7))
    if scale <= 1e-9:
        return np.zeros_like(pattern)
    return np.where(mask, np.clip(pattern / scale, 0.0, 1.0), 0.0)


def make_pattern_sets(domain: dict[str, np.ndarray]) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:
    mask = domain["mask"].astype(bool)
    raw = {
        "A": normalized(a_barbs(domain["raw_s"], domain["raw_t"]), mask),
        "C": normalized(c_shingles(domain["raw_s"], domain["raw_t"], mask), mask),
        "D": normalized(d_flow(domain["raw_s"], domain["raw_t"]), mask),
    }
    width_factor = 1.0 + 0.06 * np.clip(np.abs(domain["u"]), 0.0, 1.0)
    context = {
        "A": normalized(
            a_barbs(domain["down_s"], domain["down_t"])
            * domain["context_fade"]
            * domain["a_zone"],
            mask,
        ),
        "C": normalized(
            domain["c_layers"] * domain["context_fade"],
            mask,
        ),
        "D": normalized(
            d_flow(domain["down_s"], domain["down_t"], width_factor)
            * domain["context_fade"],
            mask,
        ),
    }
    return raw, context


def mixed_relief(patterns: dict[str, np.ndarray], mix: MixSpec, mask: np.ndarray) -> np.ndarray:
    weights = np.asarray((mix.a, mix.c, mix.d), dtype=float) / 100.0
    components = np.stack((patterns["A"], patterns["C"], patterns["D"]), axis=0)
    weighted = components * weights[:, None, None]
    average = weighted.sum(axis=0)
    maximum = weighted.max(axis=0) / max(float(weights.max()), 1e-6)
    texture = 0.66 * average + 0.34 * maximum
    texture = normalized(texture, mask)
    return MAX_MIX_RELIEF * texture


def build_variants(domain: dict[str, np.ndarray], raw: dict[str, np.ndarray], context: dict[str, np.ndarray]) -> list[Variant]:
    mask = domain["mask"].astype(bool)
    zero = np.zeros_like(domain["x"])
    variants = [
        Variant("P0", "Plain", "untextured control", "control", None, zero, zero),
        Variant("A0", "A only", "uniform micro-barbs", "control", None, 0.38 * raw["A"], zero),
        Variant("C0", "C only", "uniform contour shingles", "control", None, 0.55 * raw["C"], zero),
        Variant("D0", "D only", "uniform wind-combed flow", "control", None, 0.33 * raw["D"], zero),
    ]
    for mix in MIXES:
        variants.append(
            Variant(
                f"R{mix.index:02d}",
                f"R{mix.index:02d}",
                mix.weight_label,
                "raw",
                mix,
                mixed_relief(raw, mix, mask),
                zero,
            )
        )
    for mix in MIXES:
        variants.append(
            Variant(
                f"K{mix.index:02d}",
                f"K{mix.index:02d}",
                mix.weight_label,
                "curvature",
                mix,
                mixed_relief(context, mix, mask),
                domain["macro"],
            )
        )
    if len(variants) != 36:
        raise AssertionError(len(variants))
    return variants


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    path = Path("C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf")
    return ImageFont.truetype(str(path), size) if path.exists() else ImageFont.load_default()


def shaded_wing(
    variant: Variant,
    domain: dict[str, np.ndarray],
    width: int,
    height: int,
) -> Image.Image:
    mask = domain["mask"].astype(bool)
    cmap = LinearSegmentedColormap.from_list(
        "wing-yellow",
        ["#6A4A00", "#BC7D00", "#F3B900", "#FFD84A", "#FFF0A5"],
    )
    surface = variant.relief + variant.macro
    light = LightSource(azdeg=318, altdeg=27)
    shaded = light.shade(surface, cmap=cmap, vert_exag=5.6, blend_mode="soft")
    rgba = np.uint8(np.clip(shaded, 0.0, 1.0) * 255)
    rgba[:, :, 3] = np.where(mask, 255, 0).astype(np.uint8)
    image = Image.fromarray(np.flipud(rgba), "RGBA")

    alpha = image.getchannel("A")
    stroke = alpha.filter(ImageFilter.MaxFilter(7))
    stroke_layer = Image.new("RGBA", image.size, "#8D6500")
    stroke_layer.putalpha(Image.fromarray(np.maximum(np.asarray(stroke, dtype=np.int16) - np.asarray(alpha, dtype=np.int16), 0).astype(np.uint8)))
    composite = Image.alpha_composite(stroke_layer, image)
    scale = min(width / composite.width, height / composite.height)
    resized = (
        max(1, int(round(composite.width * scale))),
        max(1, int(round(composite.height * scale))),
    )
    return composite.resize(resized, Image.Resampling.LANCZOS)


def draw_variant_cell(
    canvas: Image.Image,
    draw: ImageDraw.ImageDraw,
    variant: Variant,
    domain: dict[str, np.ndarray],
    left: int,
    top: int,
    cell_width: int,
    cell_height: int,
    *,
    compact: bool,
) -> None:
    background = "#F4F1E9"
    draw.rounded_rectangle(
        (left + 5, top + 5, left + cell_width - 5, top + cell_height - 5),
        radius=15,
        fill=background,
        outline="#D2C7AA",
        width=2,
    )
    title_size = 22 if compact else 30
    subtitle_size = 15 if compact else 19
    draw.text((left + 18, top + 15), variant.title, fill="#17333B", font=font(title_size, True))
    draw.text((left + 18, top + 49 if compact else top + 58), variant.subtitle, fill="#53666C", font=font(subtitle_size))
    image_top = top + (83 if compact else 104)
    wing = shaded_wing(
        variant,
        domain,
        cell_width - 36,
        cell_height - (101 if compact else 130),
    )
    x = left + (cell_width - wing.width) // 2
    y = image_top + max(0, (top + cell_height - 16 - image_top - wing.height) // 2)
    canvas.alpha_composite(wing, (x, y))


def render_sheet(
    variants: list[Variant],
    domain: dict[str, np.ndarray],
    *,
    columns: int,
    title: str,
    subtitle: str,
    path: Path,
    compact: bool,
) -> None:
    rows = int(np.ceil(len(variants) / columns))
    cell_width = 530 if compact else 730
    cell_height = 570 if compact else 870
    margin = 42
    header = 125 if compact else 145
    footer = 58
    canvas = Image.new(
        "RGBA",
        (2 * margin + columns * cell_width, header + rows * cell_height + footer),
        "#ECE8DE",
    )
    draw = ImageDraw.Draw(canvas)
    draw.text((margin, 18), title, fill="#17333B", font=font(34 if compact else 40, True))
    draw.text((margin, 66 if compact else 74), subtitle, fill="#53666C", font=font(18 if compact else 21))
    for index, variant in enumerate(variants):
        row, column = divmod(index, columns)
        draw_variant_cell(
            canvas,
            draw,
            variant,
            domain,
            margin + column * cell_width,
            header + row * cell_height,
            cell_width,
            cell_height,
            compact=compact,
        )
    draw.text(
        (canvas.width // 2, canvas.height - 30),
        "Geometry-derived relief study on the canonical wing silhouette • conceptual only • no wing STL changed",
        anchor="mm",
        fill="#8A3A18",
        font=font(17, True),
    )
    canvas.convert("RGB").save(path, quality=95)


def write_manifest(variants: list[Variant], domain: dict[str, np.ndarray]) -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    with (DATA / "manifest.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("id", "group", "A_percent", "C_percent", "D_percent", "context_aware", "max_relief_mm"))
        for variant in variants:
            if variant.mix is None:
                weights = {
                    "P0": (0, 0, 0),
                    "A0": (100, 0, 0),
                    "C0": (0, 100, 0),
                    "D0": (0, 0, 100),
                }[variant.key]
            else:
                weights = (variant.mix.a, variant.mix.c, variant.mix.d)
            writer.writerow(
                (
                    variant.key,
                    variant.group,
                    *weights,
                    variant.group == "curvature",
                    f"{float(variant.relief.max()):.3f}",
                )
            )

    outline = domain["outline"]
    report = [
        "Canary wing A/C/D texture permutation study",
        "",
        f"variant count: {len(variants)} (4 controls + 16 raw blends + 16 paired down-wing structured blends)",
        f"canonical work/wing.stl projected extent: {np.ptp(outline[:, 0]):.3f} x {np.ptp(outline[:, 1]):.3f} mm",
        f"sampling pitch: {GRID_STEP:.3f} mm",
        f"mixed texture relief cap: {MAX_MIX_RELIEF:.3f} mm (provisional)",
        "R-series: fixed/global pattern coordinates clipped to the wing outline.",
        "K-series: identical A/C/D weights arranged as gently bowed, overlapping feather rows progressing down the wing.",
        "K-series keeps D grain inside the rows, uses A mainly to break selected row edges, and turns C into broad overlap ramps rather than teardrop scales.",
        "",
        "This is a geometry-derived height-field visualization, not a printable wing revision.",
        "No canonical wing mesh, pivot hardware, bearing, fit, or kinematics were changed.",
        "Not checked: watertight textured-wing export, supported print orientation, minimum ridge width after slicing, motion clearance, tactile result, or physical appearance.",
    ]
    (DATA / "validation.txt").write_text("\n".join(report) + "\n", encoding="utf-8", newline="\n")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    outline = canonical_wing_outline()
    domain = build_domain(outline)
    raw, context = make_pattern_sets(domain)
    variants = build_variants(domain, raw, context)
    write_manifest(variants, domain)

    render_sheet(
        variants,
        domain,
        columns=6,
        title="36 WING-SHAPED A / C / D TEXTURE PERMUTATIONS",
        subtitle="P/A/C/D controls • R01–R16 raw mixes • K01–K16 same weights in soft down-wing feather layers",
        path=OUT / "wing-texture-36-index.png",
        compact=True,
    )
    render_sheet(
        [variant for variant in variants if variant.group == "raw"],
        domain,
        columns=4,
        title="RAW MIXES — FIXED GLOBAL TEXTURE FIELD",
        subtitle="A/C/D patterns are mixed before clipping; direction and density do not react to the wing shape.",
        path=OUT / "wing-texture-raw-16.png",
        compact=False,
    )
    render_sheet(
        [variant for variant in variants if variant.group == "curvature"],
        domain,
        columns=4,
        title="DOWN-WING FEATHER STRUCTURE — MATCHED WEIGHTS",
        subtitle="Each K option matches its R number, then bends into nested layers: D inside, A at selected breaks, C as soft overlap.",
        path=OUT / "wing-texture-curvature-16.png",
        compact=False,
    )
    print(f"wrote {len(variants)} variants")
    for name in ("wing-texture-36-index.png", "wing-texture-raw-16.png", "wing-texture-curvature-16.png"):
        print(OUT / name)


if __name__ == "__main__":
    main()
