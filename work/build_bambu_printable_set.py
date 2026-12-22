"""Build a deterministic neutral 3MF for the active Canary parts.

The file is a standards-based 3MF rather than a Bambu machine/process preset.
Each printable part remains a separately named object with no material or color
assignment. Geometry is translated onto one 256 mm square plate; the source
STLs are not modified. This script does not open or control Bambu Studio.
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import io
from pathlib import Path
import zipfile
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape, quoteattr

import numpy as np
import trimesh


ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "outputs" / "concepts"
OUTPUT = SOURCE / "canary-direct-servo-printable-set.3mf"
PLATE_SIZE_MM = 256.0

CORE_NS = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
RELS_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
MODEL_REL = "http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"
CONTENT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"


@dataclass(frozen=True)
class Part:
    filename: str
    object_name: str
    plate_center_xy: tuple[float, float]


PARTS = (
    Part("enclosure-top-concept.stl", "Enclosure top - clean face and buried support", (62.0, 62.0)),
    Part("enclosure-bottom-concept.stl", "Enclosure bottom", (190.0, 62.0)),
    Part("foot-pivot-integral-body-drive.stl", "Bird body - integral direct SG90 shaft and short peg", (38.0, 183.0)),
    Part("foot-pivot-free-wing.stl", "Free wing - enlarged full profile", (92.0, 170.0)),
    Part("foot-pivot-wing-retainer.stl", "Free wing countersunk retainer", (96.0, 215.0)),
)


def number(value: float) -> str:
    text = f"{value:.6f}".rstrip("0").rstrip(".")
    return "0" if text in {"-0", ""} else text


def load_and_place(part: Part) -> trimesh.Trimesh:
    path = SOURCE / part.filename
    if not path.is_file():
        raise FileNotFoundError(path)
    loaded = trimesh.load_mesh(path, process=True)
    if isinstance(loaded, trimesh.Scene):
        loaded = trimesh.util.concatenate(tuple(loaded.geometry.values()))
    if not isinstance(loaded, trimesh.Trimesh):
        raise TypeError((path, type(loaded)))
    loaded.process(validate=True)
    if not loaded.is_watertight or not loaded.is_volume or loaded.body_count != 1:
        raise AssertionError(
            (part.object_name, loaded.is_watertight, loaded.is_volume, loaded.body_count)
        )
    center = (loaded.bounds[0, :2] + loaded.bounds[1, :2]) / 2
    translation = np.asarray(
        (
            part.plate_center_xy[0] - center[0],
            part.plate_center_xy[1] - center[1],
            -loaded.bounds[0, 2],
        ),
        dtype=float,
    )
    loaded.apply_translation(translation)
    if loaded.bounds[0, 0] < 0 or loaded.bounds[0, 1] < 0 or loaded.bounds[0, 2] < -1e-6:
        raise AssertionError((part.object_name, loaded.bounds))
    if loaded.bounds[1, 0] > PLATE_SIZE_MM or loaded.bounds[1, 1] > PLATE_SIZE_MM:
        raise AssertionError((part.object_name, loaded.bounds, PLATE_SIZE_MM))
    return loaded


def assert_xy_separation(meshes: list[trimesh.Trimesh]) -> None:
    for first_index, first in enumerate(meshes):
        for second_index in range(first_index + 1, len(meshes)):
            second = meshes[second_index]
            overlap_x = min(first.bounds[1, 0], second.bounds[1, 0]) - max(
                first.bounds[0, 0], second.bounds[0, 0]
            )
            overlap_y = min(first.bounds[1, 1], second.bounds[1, 1]) - max(
                first.bounds[0, 1], second.bounds[0, 1]
            )
            if overlap_x > 0 and overlap_y > 0:
                # Round shells nested diagonally can have overlapping boxes.
                # Prove separation by projecting every vertex onto the line of centers.
                direction = second.bounds[:,:2].mean(axis=0)-first.bounds[:,:2].mean(axis=0)
                if np.linalg.norm(direction)>0:
                    axis = direction / np.linalg.norm(direction)
                    if (second.vertices[:,:2] @ axis).min() - (first.vertices[:,:2] @ axis).max() >= 3:
                        continue
                raise AssertionError(
                    (
                        "plate XY overlap",
                        PARTS[first_index].object_name,
                        PARTS[second_index].object_name,
                        overlap_x,
                        overlap_y,
                    )
                )


def model_xml(meshes: list[trimesh.Trimesh]) -> bytes:
    stream = io.StringIO()
    stream.write('<?xml version="1.0" encoding="UTF-8"?>\n')
    stream.write(
        f'<model unit="millimeter" xml:lang="en-US" '
        f'xmlns={quoteattr(CORE_NS)}>\n'
    )
    stream.write('  <metadata name="Title">Canary direct-servo printable set</metadata>\n')
    stream.write(f'  <metadata name="Description">{len(meshes)} active printable parts with no color or material assignments; all hardware and electronics omitted.</metadata>\n')
    stream.write("  <resources>\n")

    for object_id, (part, mesh) in enumerate(zip(PARTS, meshes, strict=True), start=1):
        stream.write(
            f'    <object id="{object_id}" type="model" '
            f'name={quoteattr(part.object_name)}>\n'
        )
        stream.write("      <mesh>\n        <vertices>\n")
        for x, y, z in mesh.vertices:
            stream.write(
                f'          <vertex x="{number(float(x))}" y="{number(float(y))}" '
                f'z="{number(float(z))}"/>\n'
            )
        stream.write("        </vertices>\n        <triangles>\n")
        for v1, v2, v3 in mesh.faces:
            stream.write(f'          <triangle v1="{v1}" v2="{v2}" v3="{v3}"/>\n')
        stream.write("        </triangles>\n      </mesh>\n    </object>\n")

    stream.write("  </resources>\n  <build>\n")
    for object_id in range(1, 1 + len(PARTS)):
        stream.write(f'    <item objectid="{object_id}"/>\n')
    stream.write("  </build>\n</model>\n")
    return stream.getvalue().encode("utf-8")


def content_types_xml() -> bytes:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<Types xmlns="{CONTENT_NS}">\n'
        '  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
        '  <Override PartName="/3D/3dmodel.model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
        "</Types>\n"
    ).encode("utf-8")


def relationships_xml() -> bytes:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<Relationships xmlns="{RELS_NS}">\n'
        f'  <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="{MODEL_REL}"/>\n'
        "</Relationships>\n"
    ).encode("utf-8")


def write_deterministic_zip(entries: dict[str, bytes]) -> None:
    with zipfile.ZipFile(OUTPUT, mode="w") as archive:
        for name in sorted(entries):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, entries[name], compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def validate_package(meshes: list[trimesh.Trimesh]) -> str:
    with zipfile.ZipFile(OUTPUT) as archive:
        expected_names = {"[Content_Types].xml", "_rels/.rels", "3D/3dmodel.model"}
        if set(archive.namelist()) != expected_names or archive.testzip() is not None:
            raise AssertionError((archive.namelist(), archive.testzip()))
        root = ET.fromstring(archive.read("3D/3dmodel.model"))
    ns = {"m": CORE_NS}
    objects = root.findall("./m:resources/m:object", ns)
    items = root.findall("./m:build/m:item", ns)
    bases = root.findall("./m:resources/m:basematerials/m:base", ns)
    if len(objects) != len(PARTS) or len(items) != len(PARTS) or bases:
        raise AssertionError((len(objects), len(items), len(bases)))
    names = [item.attrib.get("name") for item in objects]
    if names != [part.object_name for part in PARTS]:
        raise AssertionError(names)
    triangle_counts = [len(mesh.faces) for mesh in meshes]
    xml_triangle_counts = [len(item.findall("./m:mesh/m:triangles/m:triangle", ns)) for item in objects]
    if triangle_counts != xml_triangle_counts:
        raise AssertionError((triangle_counts, xml_triangle_counts))
    return hashlib.sha256(OUTPUT.read_bytes()).hexdigest()


def main() -> None:
    meshes = [load_and_place(part) for part in PARTS]
    assert_xy_separation(meshes)
    entries = {
        "[Content_Types].xml": content_types_xml(),
        "_rels/.rels": relationships_xml(),
        "3D/3dmodel.model": model_xml(meshes),
    }
    write_deterministic_zip(entries)
    digest = validate_package(meshes)
    print(f"wrote {OUTPUT}")
    print(f"objects={len(PARTS)} materials=0 plate={PLATE_SIZE_MM:.0f} mm")
    for part, mesh in zip(PARTS, meshes, strict=True):
        bounds = mesh.bounds
        print(
            f"- {part.object_name}: triangles={len(mesh.faces)}; "
            f"xy=({bounds[0, 0]:.2f},{bounds[0, 1]:.2f})..({bounds[1, 0]:.2f},{bounds[1, 1]:.2f}); "
            f"z={bounds[0, 2]:.2f}..{bounds[1, 2]:.2f}"
        )
    print(f"sha256={digest}")


if __name__ == "__main__":
    main()
