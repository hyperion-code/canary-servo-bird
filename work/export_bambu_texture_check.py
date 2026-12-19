"""Export selected texture studies on cropped copies of the real wing.

The diagnostic pieces preserve the canonical wing's visible face and rounded
edge. They retain only the rounded shoulder plus 5 mm of the straight side and
only the front 4.08 mm of depth, removing both the long distal wing and the
pivot hardware. The pieces are rotated texture-up for Bambu inspection.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.path import Path as MplPath
from scipy.ndimage import distance_transform_edt
import trimesh as tm

import wing_texture_permutations as study


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "work" / "wing-texture-bambu-check"
SOURCE = ROOT / "work" / "wing.stl"

# Print-layout measurements from the canonical wing mesh.
WING_CENTER_X = 30.6
SHOULDER_STRAIGHT_Y = 13.4088
STRAIGHT_EXTENSION = 5.0
PLAN_CUT_Y = SHOULDER_STRAIGHT_Y - STRAIGHT_EXTENSION
DEPTH_CUT_Z = 4.08
SKIN_OVERLAP = 0.05
EDGE_FADE = 1.25
SELECTED = ("C0", "R12", "R16", "K16")


def boundary_loop(mesh: tm.Trimesh, face_mask: np.ndarray) -> np.ndarray:
    """Return the single ordered boundary of a connected selected face patch."""

    selected = mesh.faces[face_mask]
    directed = np.vstack(
        (
            selected[:, (0, 1)],
            selected[:, (1, 2)],
            selected[:, (2, 0)],
        )
    )
    undirected = np.sort(directed, axis=1)
    unique, counts = np.unique(undirected, axis=0, return_counts=True)
    boundary = unique[counts == 1]
    adjacency: dict[int, list[int]] = {}
    for first, second in boundary:
        adjacency.setdefault(int(first), []).append(int(second))
        adjacency.setdefault(int(second), []).append(int(first))
    if not adjacency or any(len(neighbors) != 2 for neighbors in adjacency.values()):
        raise AssertionError("front-face boundary is not one simple loop")

    start = min(adjacency)
    loop = [start]
    previous = -1
    current = start
    while True:
        candidates = adjacency[current]
        following = candidates[0] if candidates[0] != previous else candidates[1]
        if following == start:
            break
        loop.append(following)
        previous, current = current, following
        if len(loop) > len(adjacency):
            raise AssertionError("front-face boundary did not close")
    if len(loop) != len(adjacency):
        raise AssertionError((len(loop), len(adjacency)))
    return mesh.vertices[np.asarray(loop), :2]


def relief_skin_mesh(
    x: np.ndarray,
    y: np.ndarray,
    relief: np.ndarray,
    cell_mask: np.ndarray,
) -> tm.Trimesh:
    """Build a closed relief skin spanning outward -Z to inside +Z."""

    rows, columns = relief.shape
    if cell_mask.shape != (rows - 1, columns - 1):
        raise ValueError((relief.shape, cell_mask.shape))

    vertex_count = rows * columns
    top = np.column_stack((x.ravel(), y.ravel(), (-relief).ravel()))
    bottom = np.column_stack((x.ravel(), y.ravel(), np.full(vertex_count, SKIN_OVERLAP)))
    vertices = np.vstack((top, bottom))
    faces: list[tuple[int, int, int]] = []

    def vertex(row: int, column: int) -> int:
        return row * columns + column

    for row_value, column_value in np.argwhere(cell_mask):
        row = int(row_value)
        column = int(column_value)
        a = vertex(row, column)
        b = vertex(row, column + 1)
        c = vertex(row + 1, column + 1)
        d = vertex(row + 1, column)

        # Low-Z textured surface faces outward toward -Z; the overlapping
        # bottom faces +Z inside the canonical wing cap.
        faces.extend(((a, c, b), (a, d, c)))
        faces.extend(
            (
                (a + vertex_count, b + vertex_count, c + vertex_count),
                (a + vertex_count, c + vertex_count, d + vertex_count),
            )
        )

        boundary_edges: list[tuple[int, int]] = []
        if row == 0 or not cell_mask[row - 1, column]:
            boundary_edges.append((a, b))
        if column == columns - 2 or not cell_mask[row, column + 1]:
            boundary_edges.append((b, c))
        if row == rows - 2 or not cell_mask[row + 1, column]:
            boundary_edges.append((c, d))
        if column == 0 or not cell_mask[row, column - 1]:
            boundary_edges.append((d, a))

        for first, second in boundary_edges:
            faces.extend(
                (
                    (first, second, second + vertex_count),
                    (first, second + vertex_count, first + vertex_count),
                )
            )

    skin = tm.Trimesh(vertices=vertices, faces=np.asarray(faces, dtype=np.int64), process=True)
    skin.remove_unreferenced_vertices()
    if skin.volume < 0:
        skin.invert()
    if not skin.is_watertight or not skin.is_volume:
        raise AssertionError("relief skin is not a watertight volume")
    return skin


def crop_actual_wing(wing: tm.Trimesh) -> tm.Trimesh:
    lower = np.asarray((wing.bounds[0, 0] - 1.0, PLAN_CUT_Y, -1.0))
    upper = np.asarray((wing.bounds[1, 0] + 1.0, wing.bounds[1, 1] + 1.0, DEPTH_CUT_Z))
    crop_box = tm.creation.box(
        extents=upper - lower,
        transform=tm.transformations.translation_matrix((lower + upper) / 2.0),
    )
    cap = tm.boolean.intersection((wing, crop_box), engine="manifold")
    if not isinstance(cap, tm.Trimesh) or not cap.is_watertight or not cap.is_volume:
        raise AssertionError("cropped canonical wing is not one watertight volume")
    return cap


def orient_texture_up(mesh: tm.Trimesh, y_center: float) -> tm.Trimesh:
    result = mesh.copy()
    result.vertices = np.column_stack(
        (
            -(result.vertices[:, 0] - WING_CENTER_X),
            result.vertices[:, 1] - y_center,
            DEPTH_CUT_Z - result.vertices[:, 2],
        )
    )
    result.fix_normals()
    return result


def render_comparison(meshes: dict[str, tm.Trimesh], path: Path) -> None:
    labels = {
        "C0": "C0  •  C only",
        "R12": "R12  •  A25 / C25 / D50",
        "R16": "R16  •  A25 / C35 / D40",
        "K16": "K16  •  same mix, contextual",
    }
    background = "#ECE8DE"
    figure = plt.figure(figsize=(13.5, 9.0), dpi=180, facecolor=background)
    figure.text(
        0.035,
        0.975,
        "ACTUAL-WING SHOULDER SAMPLES — BAMBU CHECK",
        fontsize=20,
        fontweight="bold",
        color="#17333B",
        va="top",
    )
    figure.text(
        0.035,
        0.935,
        "Canonical rounded face + 5 mm straight side; 4.08 mm front cap; texture facing upward.",
        fontsize=10.5,
        color="#53666C",
        va="top",
    )

    for index, key in enumerate(SELECTED, start=1):
        mesh = meshes[key]
        axis = figure.add_subplot(2, 2, index, projection="3d", facecolor=background)
        axis.plot_trisurf(
            mesh.vertices[:, 0],
            mesh.vertices[:, 1],
            mesh.vertices[:, 2],
            triangles=mesh.faces,
            color="#F0B600",
            linewidth=0,
            antialiased=False,
            shade=True,
        )
        center = mesh.bounds.mean(axis=0)
        span = np.asarray((27.5, 20.0, 8.5))
        axis.set_xlim(center[0] - span[0] / 2.0, center[0] + span[0] / 2.0)
        axis.set_ylim(center[1] - span[1] / 2.0, center[1] + span[1] / 2.0)
        axis.set_zlim(0.0, span[2])
        axis.set_box_aspect(span)
        axis.view_init(elev=42, azim=-58)
        axis.set_proj_type("ortho")
        axis.set_axis_off()
        axis.set_title(labels[key], loc="left", fontsize=14, fontweight="bold", color="#17333B", pad=0)

    figure.text(
        0.5,
        0.018,
        "Geometry-derived provisional samples • fuzzy skin off • no canonical wing changed • physical print not yet checked",
        ha="center",
        fontsize=9.2,
        color="#8A3A18",
    )
    figure.subplots_adjust(left=0.02, right=0.98, top=0.89, bottom=0.055, wspace=0.02, hspace=0.10)
    figure.savefig(path, facecolor=figure.get_facecolor())
    plt.close(figure)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    wing = tm.load_mesh(SOURCE, process=True)
    if not isinstance(wing, tm.Trimesh) or not wing.is_watertight:
        raise TypeError("work/wing.stl did not load as one watertight mesh")

    # Exact planar visible face at Z=0. Its boundary is inset from the full
    # rounded silhouette, so relief can fade before the real edge curvature.
    face_vertices = wing.vertices[wing.faces]
    front_faces = (
        (np.max(np.abs(face_vertices[:, :, 2]), axis=1) < 1e-5)
        & (wing.face_normals[:, 2] < -0.99)
    )
    front_loop_stl = boundary_loop(wing, front_faces)
    front_loop_pattern = np.column_stack(
        (-(front_loop_stl[:, 0] - WING_CENTER_X), front_loop_stl[:, 1])
    )

    cap = crop_actual_wing(wing)
    y_center = (PLAN_CUT_Y + float(cap.bounds[1, 1])) / 2.0

    outline = study.canonical_wing_outline()
    domain = study.build_domain(outline)
    raw, context = study.make_pattern_sets(domain)
    variants = {variant.key: variant for variant in study.build_variants(domain, raw, context)}

    points = np.column_stack((domain["x"].ravel(), domain["y"].ravel()))
    planar_mask = MplPath(front_loop_pattern, closed=True).contains_points(points).reshape(domain["x"].shape)
    sample_mask = planar_mask & (domain["y"] >= PLAN_CUT_Y)
    distance = distance_transform_edt(sample_mask) * study.GRID_STEP
    fade = study.smoothstep((distance - study.GRID_STEP) / EDGE_FADE)
    cell_mask = (
        sample_mask[:-1, :-1]
        & sample_mask[:-1, 1:]
        & sample_mask[1:, :-1]
        & sample_mask[1:, 1:]
    )

    report = [
        "Bambu comparison: selected textures on cropped canonical wing samples",
        "selected: C0, R12, R16, K16",
        f"plan crop: retain Y >= {PLAN_CUT_Y:.4f} mm (rounded shoulder plus {STRAIGHT_EXTENSION:.1f} mm straight side)",
        f"depth crop: retain Z <= {DEPTH_CUT_Z:.3f} mm (front curve plus straight wall; pivot removed)",
        f"relief fade before planar-face edge: {EDGE_FADE:.3f} mm",
        "Exports are rotated with the flat cut on the bed and texture facing upward.",
        "Native Bambu fuzzy skin should remain off for this comparison.",
        "",
    ]

    names = {
        "C0": "C0-c-only-actual-wing-sample",
        "R12": "R12-a25-c25-d50-actual-wing-sample",
        "R16": "R16-a25-c35-d40-actual-wing-sample",
        "K16": "K16-a25-c35-d40-context-actual-wing-sample",
    }
    exported: dict[str, tm.Trimesh] = {}
    for key in SELECTED:
        variant = variants[key]
        relief = np.where(sample_mask, (variant.relief + variant.macro) * fade, 0.0)
        skin = relief_skin_mesh(domain["x"], domain["y"], relief, cell_mask)

        # Pattern X is mirrored relative to the print-layout STL.
        skin.vertices[:, 0] = WING_CENTER_X - skin.vertices[:, 0]
        skin.invert()
        combined = tm.boolean.union((cap, skin), engine="manifold")
        if not isinstance(combined, tm.Trimesh):
            raise TypeError(f"{key} boolean union did not return one mesh")
        combined = orient_texture_up(combined, y_center)
        combined.process(validate=True)
        combined.fix_normals()
        if not combined.is_watertight or not combined.is_volume or combined.body_count != 1:
            raise AssertionError(f"{key} is not one watertight volume")

        path = OUT / f"{names[key]}.stl"
        combined.export(path)
        loaded = tm.load_mesh(path, process=True)
        if not isinstance(loaded, tm.Trimesh) or not loaded.is_watertight or not loaded.is_volume:
            raise AssertionError(f"{key} failed STL reload validation")
        exported[key] = loaded
        report.extend(
            (
                f"{key}: {path.relative_to(ROOT).as_posix()}",
                f"  watertight={loaded.is_watertight}, volume={loaded.is_volume}, bodies={loaded.body_count}, winding_consistent={loaded.is_winding_consistent}",
                f"  bounds={loaded.extents[0]:.3f} x {loaded.extents[1]:.3f} x {loaded.extents[2]:.3f} mm; faces={len(loaded.faces)}",
                f"  faded modeled relief max={float(relief.max()):.3f} mm",
            )
        )

    preview_path = ROOT / "collaboration" / "ian" / "wing-texture-bambu-check.png"
    render_comparison(exported, preview_path)

    scene = tm.Scene()
    placements = {
        "C0": (-16.0, 12.0, 0.0),
        "R12": (16.0, 12.0, 0.0),
        "R16": (-16.0, -12.0, 0.0),
        "K16": (16.0, -12.0, 0.0),
    }
    for key in SELECTED:
        scene.add_geometry(
            exported[key],
            geom_name=key,
            node_name=key,
            transform=tm.transformations.translation_matrix(placements[key]),
        )
    project_path = OUT / "C0-R12-R16-K16-actual-wing-samples.3mf"
    scene.export(project_path)
    reloaded_scene = tm.load_scene(project_path)
    if len(reloaded_scene.geometry) != 4:
        raise AssertionError(f"3MF reloaded with {len(reloaded_scene.geometry)} geometries")
    report.extend(("", f"Four-up Bambu import: {project_path.relative_to(ROOT).as_posix()}"))

    report.extend(
        (
            "",
            "No canonical wing geometry was modified.",
            "Not checked: sliced line-width retention, surface finish, tactile result, or physical print.",
        )
    )
    (OUT / "validation.txt").write_text("\n".join(report) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(report))


if __name__ == "__main__":
    main()
