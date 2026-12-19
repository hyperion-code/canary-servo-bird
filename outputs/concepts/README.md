# Servo/enclosure concept gallery

All files in this folder are **concepts with provisional dimensions** until a
specific fastener, SG90 horn, SEN0678 populated height/cable exit, USB adapter,
printer, and enclosure size are confirmed. Geometry-derived renders should be
preferred over generated concept art.

## Planned views

| View | Purpose | Status |
| --- | --- | --- |
| [Pivot section/detail](pivot-detail.png) | Show screw retention, Ø2.9 mm receiving pilot, Ø3.4 mm mating clearance, counterbore, keyed drive pocket, adapter stop, and no-contact gap | Geometry and export checks passed; physical fit pending |
| [Enclosure underside](enclosure-underside-concept.png) | Show SG90, Teensy/header-wire volume, SEN0678 vent zone, USB-C side opening, screw bosses, two wall keyholes, and two command-strip guides | Geometry/export, envelope checks, and wall-mount separation checks passed; hardware verification pending |
| [Foot-axis motion](foot-pivot-motion.png) | Show the whole bird rotating ±12° about a short hidden feet/perch axis with no long stalk | Five printable meshes and STEP validate; torque, bird attachment, stops, and physical fit pending |
| [Exploded assembly](integrated-exploded.png) | Show assembly order from wing through adapter/horn/servo and top/bottom housing | Complete concept render; real-hardware fit pending |
| [Bird support section](integrated-side-cutaway.png) | Show the hidden recess and independent front supports that prevent rubbing | Complete clearance-intent render; physical validation pending |

## Proposed render legend

- Yellow: archived bird/wing geometry.
- Teal: separate servo adapter.
- Blue: SG90 and horn placeholders.
- Light gray: top and bottom enclosure parts.
- Green: electronics placeholders.
- Orange: required clearance or wire-routing volume.

Every render must state which dimensions are supplied, inherited from the
archived model, or provisional. Source scripts for these views live in `work/`.

## Pivot concept files

- [Annotated pivot detail](pivot-detail.png)
- [Face-on keying at both torque interfaces](pivot-face-key.png)
- [Installed no-rub / no-preload section](pivot-installed-section.png)
- [Exploded render](pivot-exploded.png)
- [Axial section](pivot-section.png)
- [STEP assembly](pivot-concept.step)
- [Validation report](pivot-validation.txt)
- Source: [`work/servo_pivot_concept.py`](../../work/servo_pivot_concept.py)

The pivot view is deliberately a local bearing proxy rather than a replacement
for the full bird model. It validates and communicates the proposed stack before
that mechanism is integrated into the archived bird geometry. A 1.0 mm D-key
now transfers torque from the wing shaft into the drive cup without relying on
the center screw's clamp friction. The short split-finger adapter communicates
provisional ±2° / ±0.25 mm compliance intent, but its stress, fatigue, material,
and physical fit remain unvalidated.

## Enclosure concept files

- [Annotated top and underside overview](enclosure-concept-overview.png)
- [Top / bird-support view](enclosure-top-support-concept.png)
- [Underside electronics view](enclosure-underside-concept.png)
- [STEP assembly](enclosure-concept.step)
- [Validation and overlap report](enclosure-validation.txt)
- Source: [`work/enclosure_concept.py`](../../work/enclosure_concept.py)

The enclosure uses sourced outer envelopes for Teensy 4.0 and SG90, but detailed
mounts still require the exact physical hardware. The SG90's 0.2 mm deck and
0.3 mm bottom envelope gaps are visibility/packaging checks, not recommended
manufacturing clearances. The STCC4 carrier is now identified as DFRobot
SEN0678 (32 × 22 mm PCB), but its populated height/cable exit and the USB
adapter remain unmeasured.

The removable bottom now includes two provisional Ø8 mm-entry/4.2 mm-neck
keyholes and two shallow 18 × 46 mm command-strip placement outlines. They do
not overlap each other or the four Ø3.4 mm enclosure pass-throughs. Actual wall
screws, stand-off, adhesive-strip SKU, and wall-load testing remain unresolved.

## Integrated concept files

- [Combined integrated overview](integrated-overview.png)
- [Full exploded assembly](integrated-exploded.png)
- [Assembled side cutaway](integrated-side-cutaway.png)
- [Referenced-mesh validation report](integrated-validation.txt)
- Source: [`work/integrated_concept.py`](../../work/integrated_concept.py)

The integrated views use the actual archived two-shell bird mesh and the current
pivot/enclosure concept meshes. Exploded spacing is illustrative. These renders
do not add a new integrated collision, thermal, airflow, screw, press-fit, or
physical-print validation claim.

## Foot/perch pivot files

- [Assembled foot-axis concept](foot-pivot-assembled.png)
- [Three-position ±12° motion view](foot-pivot-motion.png)
- [Bearing and fastener half-section](foot-pivot-section.png)
- [Exploded assembly](foot-pivot-exploded.png)
- [STEP assembly](foot-pivot-concept.step)
- [Validation report](foot-pivot-validation.txt)
- Five printable concept STLs: carrier, bearing block, drive cup, adapter, horn
- Source: [`work/foot_pivot_concept.py`](../../work/foot_pivot_concept.py)

This first pass places the axis at `(-1.0, -28.5)` mm in archived bird XY,
uses a 42 × Ø4.5 mm perch and 5.5 mm visible foot links, and assumes the perch
rotates with the bird. The enclosure bearing carries structural load; the SG90
does not. Motor adequacy, printed interfaces, attachment, and stops remain
unvalidated.
