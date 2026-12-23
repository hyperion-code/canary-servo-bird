"""Check the face sleeve STL, Bambu project and its re-sliced G-code.

Pass the path to plate_1.gcode. Add --sheet after the Blender render.
The project uses one centered sleeve, linear moves and relative extrusion.
"""
from collections import defaultdict
import json
from pathlib import Path
import re
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile

import numpy as np
import shapely as sh
import trimesh

BASE = Path(__file__).resolve().parents[1]/"outputs"/"concepts"/"Canary-91-USB-Face"
TMP = Path(tempfile.gettempdir())/"canary-usb-face"


def check_models():
    stl = trimesh.load_mesh(BASE.with_suffix(".stl"))
    with zipfile.ZipFile(BASE.with_suffix(".3mf")) as archive:
        config = json.loads(archive.read("Metadata/project_settings.config"))
        assert config["printer_model"] == "Bambu Lab P1S" and config["layer_height"] == "0.1"
        assert config["wall_generator"] == "arachne" and config["enable_support"] == "1"
        # The Studio GUI falls back to its system preset for unmarked keys.
        overrides = set(config["different_settings_to_system"][0].split(";"))
        assert {"layer_height", "min_bead_width", "min_feature_size", "wall_generator",
                "outer_wall_line_width", "enable_support", "support_type"} <= overrides
        obj = ET.fromstring(archive.read("3D/Objects/object_1.model"))
        vertices = [[float(v.get(k)) for k in "xyz"] for v in obj.findall(".//{*}vertex")]
        faces = [[int(t.get(k)) for k in ("v1","v2","v3")] for t in obj.findall(".//{*}triangle")]
        packed = trimesh.Trimesh(vertices, faces)
    for mesh in (stl, packed):
        assert mesh.is_volume and mesh.is_watertight and mesh.is_winding_consistent
        assert mesh.body_count == 1 and mesh.euler_number == 0
        assert np.allclose(mesh.extents, [28,12.35,18], atol=.001)
        assert abs(mesh.volume/2367.0659 - 1) < .001
    assert abs(packed.volume-stl.volume) < .01 and abs(stl.bounds[0,2]) < .001
    print(f"STL and 3MF volumes {stl.volume:.3f}, {packed.volume:.3f} mm³")


def check_paths(file):
    layers = defaultdict(list)
    supports = []
    z = x = y = width = 0
    feature = ""
    for line in Path(file).read_text(encoding="utf8").splitlines():
        if line.startswith("; Z_HEIGHT:"):
            z = float(line.split()[-1])
        if line.startswith("; LINE_WIDTH:"):
            width = float(line.split()[-1])
        if line.startswith("; FEATURE:"):
            feature = line[11:]
        if not line.startswith(("G1 ", "G2 ", "G3 ")):
            continue
        move = {k:float(v) for k,v in re.findall(r"([EXY])(-?[.\d]+)", line.split(";")[0])}
        xx, yy = move.get("X",x), move.get("Y",y)
        if z >= 13.5 and move.get("E",0) > 0 and (xx,yy) != (x,y):
            assert line.startswith("G1 ")
            if feature.startswith("Support"):
                supports.append(z)
            else:
                # The center of the capsule is 2.625 mm below the box center.
                layers[z].append((x-128,y-123.375,xx-128,yy-123.375,width))
        x, y = xx, yy
    assert max(supports) == 17.4
    assert sorted(layers) == [i/10 for i in range(135,181)]
    for z, lines in layers.items():
        # Buffer each commanded centerline by its extrusion radius. The model
        # alone must surround the opening on every layer, even without supports.
        paths = sh.union_all([sh.LineString([(x,y),(xx,yy)]).buffer(w/2, quad_segs=6)
                              for x,y,xx,yy,w in lines])
        holes = [sh.Polygon(r) for p in sh.get_parts(paths) for r in p.interiors
                 if sh.Polygon(r).contains(sh.Point(0,0))]
        assert len(holes) == 1, z
        target = [4.5,1.7] if z > 17.6 else [5.63,3.13]
        assert np.allclose(holes[0].bounds, [-target[0],-target[1],*target], atol=.09), z
        if 16.5 <= z <= 17.6:
            # One pass across each thin span. Catch omitted and doubled paths.
            passes = defaultdict(list)
            for x,y,xx,yy,w in lines:
                if x*xx < 0:
                    passes["top" if y>0 else "bottom"].append(w)
                if y*yy < 0:
                    passes["right" if x>0 else "left"].append(w)
            assert len(passes) == 4 and all(len(p)==1 and .19 < p[0] < .21
                                            for p in passes.values()), (z,passes)
    print("46 closed profiles, four single-bead spans, four 0.10 mm face layers")
    return layers[17.2]


def sheet(paths):
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    ink, green = "#173d45", "#116c69"
    fig = plt.figure(figsize=(16,9.6), facecolor="#faf9f4", dpi=125)

    def panel(x,y,w,h,render=None):
        ax = fig.add_axes([x/1600,1-(y+h)/960,w/1600,h/960])
        ax.axis("off")
        if render:
            ax.imshow(plt.imread(TMP/(render+".png")))
        return ax

    def label(x,y,text,size=13,weight="normal",color=ink,align="left"):
        fig.text(x/1600, 1-y/960, text, va="top", ha=align, size=size, color=color,
                 weight=weight, linespacing=1.45)

    label(52,32,"CANARY     /     91 MM HOUSING     /     USB2",11,"bold",green)
    label(52,60,"USB-C sleeve with a flush cover",27,"bold")
    label(1548,73,"0.40 mm face    /    9.0 × 3.4 mm opening",15,"bold",green,"right")
    fig.add_artist(Line2D([.0325,.9675],[.862,.862],color="#bdcdca",lw=1))
    panel(52,164,784,588,"loose")
    panel(876,164,672,336,"before")
    panel(876,552,672,336,"after")
    label(876,512,"Previous sleeve    /    Adapter body visible",13,"bold")
    label(876,901,"New sleeve    /    Only the socket shows",13,"bold",green)
    ax = panel(52,782,240,142)
    ax.set(aspect="equal",xlim=(-6.1,6.1),ylim=(-3.6,3.6))
    for x,y,xx,yy,w in paths:
        edge = sh.LineString([(x,y),(xx,yy)]).buffer(w/2)
        ax.fill(*edge.exterior.xy, fc=green, ec="none")
    label(317,778,"One extrusion between each pair of pegs",14,"bold",green)
    label(317,813,"P1S slice at 17.2 mm, supports hidden.\n"
                  "0.14 mm CAD walls print as 0.20 mm lines.",12)
    label(317,878,"Insert the adapter from inside. Check the actual\n"
                  "socket and cable before gluing. Socket shown is schematic.",11)
    fig.savefig(BASE.with_suffix(".png"))


if __name__ == "__main__":
    check_models()
    paths = check_paths(sys.argv[1])
    if "--sheet" in sys.argv:
        sheet(paths)
