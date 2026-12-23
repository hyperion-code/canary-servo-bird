"""One-piece insert for the closed Canary-91-USB2 port. Dimensions in mm.

Run with CadQuery and trimesh. The STEP is at the assembly datum.
The STL rests on the wide, inboard face with the four corner tabs pointing up.
"""
from itertools import product
from math import sqrt
from pathlib import Path
import tempfile
import sys

import cadquery as cq
import trimesh

OUT = Path(__file__).resolve().parents[1] / "outputs" / "concepts"
NAME = "Canary-91-USB-Insert"
TMP = Path(tempfile.gettempdir()) / "canary-91-usb-insert"
# Local origin on the flat of the housing, +Y toward the Teensy, -Z toward cover.
FACE = sqrt(45.5**2 - 8**2)
ORIGIN = (0, -FACE, -53.82)
WIDTH, HEIGHT, REACH = 11., 6., 24.
RADIUS = 3.0  # Unmeasured end shape. R3 gives semicircular ends.
SLOT_W, SLOT_H = 11.8, 6.8
BODY_GAP, SLOT_GAP = .13, .15
RECESS, BACK = .12, 5.92
RING_BOTTOM, RING_TOP = -3.55, 4.80
TAB_END = .50  # Truncate each taper before it becomes a knife edge.


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1-x0, y1-y0, z1-z0, (x0, y0, z0))


def rounded(w, h, r, start, end, z=0):
    wp = cq.Workplane("XZ", origin=(0, start, z))
    if abs(2*r-h) < 1e-7:
        return wp.slot2D(w, h).extrude(start-end).val()
    return wp.rect(w, h).extrude(start-end).edges("|Y").fillet(r).val()


def build(back=BACK, flange=None):
    bore = rounded(WIDTH+2*BODY_GAP, HEIGHT+2*BODY_GAP, RADIUS+BODY_GAP, -1, back+1)
    # The curved upper shoulder stops against the actual ID. Relieve the
    # lower shoulder by 0.20 radially and 0.25 above the R41 cover ledge.
    ring = rounded(14.4, RING_TOP-RING_BOTTOM, .75, 0, back, (RING_TOP+RING_BOTTOM)/2)
    def core(r, z):
        return cq.Solid.makeCylinder(r, 12, (0, FACE, z))
    ring = ring.intersect(core(43.2, -1.43).fuse(core(40.8, -5))).clean()
    if flange is not None:
        ring = ring.fuse(flange)
    # Only the corners have room for a reliable extrusion. The solid behind
    # them covers the narrow gaps on the flats without obstructing the plug.
    a, b = SLOT_W/2-SLOT_GAP, SLOT_H/2-SLOT_GAP
    r = RADIUS+BODY_GAP
    x0, z0 = WIDTH/2-RADIUS, HEIGHT/2-RADIUS
    x = x0 + sqrt(r*r-(b-TAB_END-z0)**2)
    z = z0 + sqrt(r*r-(a-TAB_END-x0)**2)
    stock = rounded(2*a, 2*b, .35, RECESS, back)
    tabs = [stock.intersect(box(*sorted((i*x, i*6)), 0, back+1,
                                *sorted((j*z, j*4)))) for i,j in product((-1,1), repeat=2)]
    insert = ring.fuse(*tabs).cut(bore).clean()
    assert len(insert.Solids()) == 1 and insert.isValid()
    assert abs(-RING_BOTTOM-HEIGHT/2-BODY_GAP-.42) < 1e-6
    return insert


def local(name, dz=0):
    return cq.importers.importStep(str(OUT / (name+".step"))).val().translate((0, FACE, dz-ORIGIN[2]))


def check(a, b, minimum, label):
    overlap, gap = a.intersect(b).Volume(), a.distance(b)
    assert overlap < 1e-6 and gap >= minimum-1e-5, (label, overlap, gap)
    print(f"{label:<26} clearance {gap:.3f} mm   overlap {overlap:.6f} mm³")
    return gap


def check_fit(part, shell, cover, adapter, slide):
    assert check(part, shell, 0, "housing stop") < 1e-5
    check(part, cover, .13, "cover")
    check(part, adapter, BODY_GAP, "adapter")
    check(adapter, shell, .4, "adapter to shell")
    # A wide plug overmold can reach the original mating plane.
    plug = box(-6.5, 6.5, -14, 0, -3.25, 3.25)
    check(part, plug, RECESS, "plug")
    check(shell, plug, 0, "plug to shell")
    # A full-length extrusion checks every position on the insertion path.
    check(part, rounded(WIDTH, HEIGHT, RADIUS, -REACH, REACH), BODY_GAP, "adapter insertion")
    # Lower through the open back, then slide toward the port. The shoulder
    # lies inside the ID and moves away from it on retraction. Check the full
    # swept envelope of the four tabs independently of the stop.
    check(shell, rounded(SLOT_W-2*SLOT_GAP, SLOT_H-2*SLOT_GAP, .35,
                         RECESS, slide+part.BoundingBox().ymax),
          SLOT_GAP, "tab insertion")
    check(shell, part.translate((0, slide, 0)), .5, "start of slide")


def validate(part, shell, cover, adapter):
    check_fit(part, shell, cover, adapter, 5)
    check(shell, box(-7.2, 7.2, 5.12, 5+BACK, -18, RING_TOP), .5, "through open back")
    # The closed back face is the bed contact. Every tab must project
    # entirely onto this face for support-free printing.
    base = max(part.Faces(), key=lambda f: f.Center().y)
    assert abs(base.Center().y-BACK) < 1e-6 and len(base.innerWires()) == 1
    shadow = cq.Solid.extrudeLinear(base.outerWire(), base.innerWires(), (0,-BACK,0))
    assert part.cut(shadow).Volume() < 1e-6


def export(part, name=NAME, back=BACK):
    step, stl = (OUT / (name+ext) for ext in (".step", ".stl"))
    cq.exporters.export(part.translate(ORIGIN), str(step))
    readback = local(name)
    assert readback.isValid() and len(readback.Solids()) == 1
    # Use adaptive integration for the curved sides of the flared version.
    assert abs(readback.Volume(tol=1e-7)-part.Volume(tol=1e-7)) < 1e-5
    bed = part.rotate((0,0,0), (1,0,0), -90).translate((0,0,back))
    cq.exporters.export(bed, str(stl), tolerance=.003, angularTolerance=.04)
    m = trimesh.load_mesh(stl)
    assert m.is_volume and m.is_watertight and m.is_winding_consistent and m.body_count == 1
    assert abs(m.volume/part.Volume()-1) < .001
    assert abs(m.bounds[0,2]) < .0001 and abs(m.extents[2]-(back-RECESS)) < .0001
    print(f"STEP {part.Volume():.3f} mm³, STL {m.volume:.3f} mm³, bed XYZ {m.extents}")


def render_meshes(part, shell, cover, adapter):
    # The socket details only identify the port in the illustration. They
    # have no role in the mating envelope, clearance checks or part files.
    TMP.mkdir(exist_ok=True)
    opening = rounded(9.2, 3.6, 1.8, -.2, 6)
    liner = rounded(9.1, 3.5, 1.75, .06, 6).cut(rounded(8.65, 3.05, 1.525, -.2, 7))
    tongue = rounded(6.7, .65, .25, .68, 6.1)
    for key, obj in (("insert",part), ("shell",shell), ("cover",cover),
                     ("body",adapter.cut(opening)), ("liner",liner), ("tongue",tongue)):
        cq.exporters.export(obj, str(TMP/(key+".stl")), tolerance=.004, angularTolerance=.04)


def sheet():
    """Lay out the three Blender renders from mg996r_usb_insert_view.py."""
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    ink, green = "#173d45", "#176d6b"
    fig = plt.figure(figsize=(16, 9.6), facecolor="#faf9f4", dpi=120)

    def panel(name, x, y, w, h):
        ax = fig.add_axes([x/1600, 1-(y+h)/960, w/1600, h/960])
        ax.imshow(plt.imread(TMP/(name+".png")))
        ax.axis("off")

    def label(x, y, text, size=13, color=ink, weight="normal", align="left"):
        fig.text(x/1600, 1-y/960, text, va="top", ha=align, size=size, color=color,
                 weight=weight, linespacing=1.45)

    label(52, 32, "CANARY     /     91 MM HOUSING     /     USB2", 11, green, "bold")
    label(52, 61, "USB-C corner insert", 29, weight="bold")
    label(1548, 68, "11.8 × 6.8 mm slot    /    11 × 6 mm adapter", 15, align="right")
    fig.add_artist(Line2D([.0325,.9675],[.862,.862],color="#bdcdca",lw=1))
    panel("loose", 52, 164, 784, 588)
    panel("before", 876, 164, 672, 336)
    panel("after", 876, 552, 672, 336)
    label(52, 777, "One piece   /   Print flat with tabs up", 17, weight="bold")
    label(52, 819, "Seat the ring inside the shell with the thin edge toward the rear cover.\n"
          "Slide the adapter in from outside and test the cable before bonding.", 13)
    label(52, 906, "Assumed R3 ends. Verify the curve and printed fit on the actual adapter.", 12, green)
    label(876, 512, "Before    /    Open corners", 13, weight="bold")
    label(876, 901, "Installed    /    Gold shows the four recessed tabs", 13, weight="bold")
    fig.savefig(OUT / (NAME+".png"))


def main():
    part = build()
    shell = local("Canary-91-USB2")
    cover = local("Canary-91-Cover", -59.7)
    adapter = rounded(WIDTH, HEIGHT, RADIUS, 0, REACH)
    validate(part, shell, cover, adapter)
    export(part)
    render_meshes(part, shell, cover, adapter)


if __name__ == "__main__":
    if "--sheet" in sys.argv:
        sheet()
    else:
        main()
