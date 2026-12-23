"""Flanged USB-C sleeve for Canary-91-USB2. All dimensions in mm.

Use the short insert's local axes. Y starts at the USB face and increases
toward the PCB. Z increases away from the removable bottom plate.
"""
from math import sqrt
from pathlib import Path
import sys
import tempfile

import cadquery as cq
import trimesh

import mg996r_usb_insert as port

NAME = "Canary-91-USB-Sleeve"
TMP = Path(tempfile.gettempdir()) / "canary-91-usb-sleeve"
DEPTH = 18.0
ID_RADIUS = 43.2
WIDTH = 28.0
BOTTOM, TOP = -1.43, 8.8  # Stay 0.25 above the R41 cover ledge.
SHOULDER, NECK = 5.8, 15.6
SLIDE = 5.5


def flange():
    # Both wings follow the cylindrical inside wall, including beyond the
    # narrow port flat. Taper into the sleeve to build the flare tabs-up.
    def profile(y, width, top, radius):
        plane = cq.Workplane("XZ", origin=(0, y, (top+BOTTOM)/2))
        wire = plane.rect(width, top-BOTTOM).val()
        return wire.fillet2D(radius, wire.Vertices())

    wide = profile(SHOULDER, WIDTH, TOP, 1.8)
    neck = profile(NECK, 13.6, 4.4, .8)
    pad = cq.Solid.extrudeLinear(wide, [], (0,-SHOULDER,0))
    taper = cq.Solid.makeLoft([wide, neck], ruled=True)
    wall = cq.Solid.makeCylinder(ID_RADIUS, 20, (0, port.FACE, -5))
    return pad.fuse(taper).intersect(wall).clean()


def mating_face(part, shell):
    """Face common to both R43.2 surfaces. Excludes the port opening and tabs."""
    def inner_wall(obj):
        return [f for f in obj.Faces() if f.geomType() == "CYLINDER"
                and abs(f._geomAdaptor().Cylinder().Radius()-ID_RADIUS) < 1e-5]
    faces = [face for f in inner_wall(part) for g in inner_wall(shell)
             for face in f.intersect(g).Faces()]
    assert len(faces) == 1
    return faces[0]


def validate(part, shell, cover, adapter):
    port.check_fit(part, shell, cover, adapter, SLIDE)
    # Conservative swept boxes for the drop through the rear opening. From
    # there the rearward relief and cylindrical stop approach the wall
    # monotonically. Only the four tabs cross into the rectangular port.
    front = port.FACE - ID_RADIUS
    for half, y0, end, high in [(7.2, port.RECESS, DEPTH, port.RING_TOP),
                                 (WIDTH/2, front, NECK, TOP)]:
        swept = port.box(-half, half, y0+SLIDE, end+SLIDE, -18, high)
        port.check(shell, swept, .5, "through open back")
    # The new sleeve leaves the last 6 mm of the adapter free. This tests
    # the connector plane only, independently of the Teensy board length.
    plane = port.box(-15,15,port.REACH,port.REACH+1,-5,12)
    port.check(part, plane, 6, "PCB end of adapter")
    old = port.local(port.NAME)
    assert old.cut(part).Volume() < 1e-5
    before, after = (mating_face(p, shell).Area() for p in (old, part))
    assert abs(before-32.78) < .01 and after > 230
    print(f"Curved seating area {before:.2f} -> {after:.2f} mm² ({after/before:.2f}x)")
    edge_thickness = SHOULDER - (port.FACE - sqrt(ID_RADIUS**2 - (WIDTH/2)**2))
    assert edge_thickness > 1.6
    print(f"Minimum shoulder depth {edge_thickness:.3f} mm")


def check_stl():
    mesh = trimesh.load_mesh(port.OUT/(NAME+".stl"))
    # With the inboard end on the bed, only the first layer may face
    # straight down. Limit every other downward slope to 45° from vertical.
    off_bed = mesh.triangles[:,:,2].max(axis=1) > 1e-4
    down = mesh.face_normals[off_bed,2].min()
    print(f"Lowest off-bed normal Z {down:.4f}")
    assert down >= -sqrt(.5)-.001


def render_meshes(part, shell, cover, adapter):
    TMP.mkdir(exist_ok=True)
    crop = port.box(-22,22,-5,34,-7,15)
    old = port.local(port.NAME)
    # Offset the single-face highlights by 20 microns to avoid z-fighting
    # in the illustration. They are never added to the printable part.
    for name, obj in [("shell",shell.intersect(crop)), ("cover",cover.intersect(crop)),
                      ("body",adapter), ("sleeve",part), ("short",old),
                      ("new_area",mating_face(part,shell).translate((0,-.02,0))),
                      ("old_area",mating_face(old,shell).translate((0,-.02,0)))]:
        cq.exporters.export(obj, str(TMP/(name+".stl")), tolerance=.003, angularTolerance=.04)


def sheet(part, shell, cover, adapter):
    """Two CAD renders and the axial section of the installed STEP."""
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    ink, green, paper = "#173d45", "#116c69", "#faf9f4"
    fig = plt.figure(figsize=(16, 9.6), facecolor=paper, dpi=130)

    def panel(x, y, w, h):
        ax = fig.add_axes([x/1600, 1-(y+h)/960, w/1600, h/960])
        ax.axis("off")
        return ax

    def label(x, y, text, size=13, weight="normal", color=ink, align="left"):
        fig.text(x/1600, 1-y/960, text, va="top", ha=align, size=size, color=color,
                 weight=weight, linespacing=1.45)

    old, new = (mating_face(p, shell).Area() for p in (port.local(port.NAME),part))
    label(52, 32, "CANARY     /     91 MM HOUSING     /     USB2", 11, "bold", green)
    label(52, 60, "Flanged USB-C sleeve", 28, "bold")
    label(1548, 72, f"{new/old:.1f}× the original glue area", 16, "bold", green, "right")
    fig.add_artist(Line2D([.0325,.9675],[.862,.862],color="#bdcdca",lw=1))
    panel(52, 164, 784, 588).imshow(plt.imread(TMP/"inside.png"))
    label(52, 777, "Inside the base    /    28 mm curved flange", 17, "bold")
    label(52, 818, "The sleeve extends 18 mm from the port face, leaving 6 mm of the\n"
                   "adapter exposed at the board end. The front opening is unchanged.")
    label(52, 902, "Provisional fit    /    Dry-fit the adapter and cover before gluing.", 12, "bold", green)

    panel(876, 164, 672, 336).imshow(plt.imread(TMP/"surfaces.png"))
    label(1004, 190, f"Original   {old:.0f} mm²", 12, "bold", ink, "center")
    label(1334, 190, f"Flanged   {new:.0f} mm²", 12, "bold", ink, "center")
    label(876, 512, "Teal shows where the flange meets the inside wall.", 13, "bold", green)

    ax = panel(876, 563, 672, 320)
    ax.set(aspect="equal", xlim=(-6.5,32.35), ylim=(-6.6,11.9))
    for solid, color in [(shell, "#c6d4d3"), (cover, "#aabfbd"), (part, "#f7ad30"),
                         (adapter, "#294951")]:
        section = cq.Workplane("YZ").add(solid).section()
        for wire in section.wires().vals():
            points, _ = wire.sample(.002)
            ax.fill([p.y for p in points], [p.z for p in points], color=color, ec=ink, lw=.6)
    face = port.FACE - ID_RADIUS
    ax.plot([face,face], [port.SLOT_H/2,TOP], color="#009781", lw=3)
    ax.text(12, 0, "USB-C adapter", color="white", ha="center", va="center", size=13, weight="bold")
    ax.text(12, -4.8, "Bottom plate", ha="center", va="center", size=10, color=ink, weight="bold")
    ax.text(6.6, 5.1, "Sleeve", ha="center", va="center", size=11, weight="bold", color=ink)
    for x, z in [(0,4.2), (DEPTH,5), (port.REACH,3.2)]:
        ax.plot([x,x], [z,10.2], color=ink, lw=.7, ls="--")
    for x0, x1 in [(0, DEPTH), (DEPTH, port.REACH)]:
        ax.annotate("", (x0,10.2), (x1,10.2), arrowprops=dict(
            arrowstyle="<->", color=ink, lw=1, shrinkA=0, shrinkB=0))
        ax.text((x0+x1)/2, 11.15, f"{x1-x0:g} mm", ha="center", va="center",
                color=ink, size=12, weight="bold")
    ax.text(27.2, 1, "To board", ha="center", va="bottom", size=11, color=ink, weight="bold")
    ax.annotate("", (30,0), (24.6,0), arrowprops=dict(arrowstyle="->", color=ink, lw=1.2))
    label(876, 902, "Center section    /    24 mm adapter, assumed R3 ends", 12, "bold", green)
    fig.savefig(port.OUT/(NAME+".png"))


def main():
    shell = port.local("Canary-91-USB2")
    cover = port.local("Canary-91-Cover", -59.7)
    adapter = port.rounded(port.WIDTH, port.HEIGHT, port.RADIUS, 0, port.REACH)
    if "--sheet" in sys.argv:
        sheet(port.local(NAME), shell, cover, adapter)
        return
    part = port.build(DEPTH, flange())
    validate(part, shell, cover, adapter)
    port.export(part, NAME, DEPTH)
    check_stl()
    render_meshes(part, shell, cover, adapter)


if __name__ == "__main__":
    main()
