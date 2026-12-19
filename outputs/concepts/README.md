# Servo/enclosure concept gallery

All files in this folder are **concepts with provisional dimensions** until a
specific fastener, SG90 horn, SEN0678 populated height/cable exit, USB adapter,
printer, and enclosure size are confirmed. Geometry-derived renders should be
preferred over generated concept art.

## Planned views

| View | Purpose | Status |
| --- | --- | --- |
| [Enclosure underside](enclosure-underside-concept.png) | Show SG90, Teensy/header-wire volume, SEN0678 vent zone, USB-C side opening, screw bosses, two wall keyholes, and two command-strip guides | Geometry/export, envelope checks, and wall-mount separation checks passed; hardware verification pending |
| [Enclosure diameter comparison](enclosure-diameter-comparison.png) | Compare the previous Ø110 layout with the repacked Ø105 layout using the same electronics and cable envelopes | Ø105 preserves at least 3.00 mm modeled inner-wall margin; physical hardware pending |
| [Larger free wing](larger-wing-before-after.png) | Compare the archived wing with the full outline enlarged 8% about its unchanged shoulder center | Face area +16.64%; shaft, boss, and bearing hardware unchanged |
| [Foot-axis motion](foot-pivot-motion.png) | Show the body rotating ±12° about the centered true-foot axis while the larger separate wing stays gravity-referenced | Dense 61-pose interference check and exports validate; torque, integral-web strength, stops, and physical fit pending |
| [Feet in body context](foot-pivot-feet-on-bird.png) | Show the actual lower body with the central circular nub and two toe arcs, including the 0.10 mm closer before/after | Geometry-derived true-scale crop; physical appearance pending |
| [Integral body and pivot](foot-pivot-integral-body.png) | Show that the archived body geometry, hidden web, pivot shaft, nub, and feet are one continuous printable driven solid while the wing remains separate | Geometry-derived single-solid continuity view; web strength, print orientation, and physical fit pending |

## Proposed render legend

- Yellow: archived bird/wing geometry.
- Teal: separate servo adapter.
- Blue: SG90 and horn placeholders.
- Light gray: top and bottom enclosure parts.
- Green: electronics placeholders.
- Orange: required clearance or wire-routing volume.

Every render must state which dimensions are supplied, inherited from the
archived model, or provisional. Source scripts for these views live in `work/`.

## Superseded shoulder-drive pivot files

These files preserve the first shoulder-drive interpretation for traceability,
but they are not the current body-drive/free-wing direction and are omitted
from the live gallery.

- [Annotated pivot detail](pivot-detail.png)
- [Face-on keying at both torque interfaces](pivot-face-key.png)
- [Installed no-rub / no-preload section](pivot-installed-section.png)
- [Exploded render](pivot-exploded.png)
- [Axial section](pivot-section.png)
- [STEP assembly](pivot-concept.step)
- [Validation report](pivot-validation.txt)
- Source: [`work/servo_pivot_concept.py`](../../work/servo_pivot_concept.py)

This historical local proxy put a 1.0 mm D-key between the wing shaft and drive
cup. That torque path is now explicitly rejected: the current design drives the
body at the foot axis and leaves the wing free. The files remain only to show
how the earlier interpretation evolved; none of their fit or compliance claims
apply to the corrected mechanism.

## Enclosure concept files

- [Annotated top and underside overview](enclosure-concept-overview.png)
- [Ø110-to-Ø105 diameter comparison](enclosure-diameter-comparison.png)
- [Top / bird-support view](enclosure-top-support-concept.png)
- [Underside electronics view](enclosure-underside-concept.png)
- [STEP assembly](enclosure-concept.step)
- [Validation and overlap report](enclosure-validation.txt)
- Source: [`work/enclosure_concept.py`](../../work/enclosure_concept.py)

The repacked enclosure is Ø105 × 40 mm, down from Ø110 without shrinking the
electronics or cable keepouts. Moving the Teensy/wire volume inward, moving the
four screw bosses to an Ø85 mm pitch circle, using a provisional Ø7.4 mm boss,
and shifting the command-strip guides inward preserves modeled inner-wall
margins of 3.00 mm at the bosses, 3.29 mm at the full 20 mm Dupont/header
keepout, and 3.32 mm at the SEN0678 envelope. The unscaled 80 mm bird is
translated so its active local foot point `(-1, -42.9)` lands at the
exact base/SG90 center and intentionally overhangs the smaller disk by
30.37 mm. Three repositioned support probes each have 100% projected body
footprint coverage. The SG90 retains 2.00 mm bottom and 2.50 mm deck clearance.
These remain envelope checks, not recommended manufacturing fits.

The source retains the actual Teensy 4.0 dimensions of 35.56 × 17.78 × 1.57 mm
and reports its rotated axis-aligned box separately. The STCC4 carrier is the
DFRobot SEN0678 (32 × 22 mm PCB), but its populated height/cable exit and the
USB adapter remain unmeasured. A separate provisional 20 × 14 × 10 mm
servo-power input/distribution keepout is reserved.

The removable bottom now includes two provisional Ø8 mm-entry/4.2 mm-neck
keyholes and two shallow 18 × 46 mm command-strip placement outlines. They do
not overlap each other or the four Ø3.4 mm enclosure pass-throughs. Actual wall
screws, stand-off, adhesive-strip SKU, and wall-load testing remain unresolved.

## Superseded first-pass integrated files

These views combine the earlier shoulder-drive interpretation and enclosure.
They remain available for historical comparison but are not current and are
omitted from the live gallery.

- [Combined integrated overview](integrated-overview.png)
- [Full exploded assembly](integrated-exploded.png)
- [Assembled side cutaway](integrated-side-cutaway.png)
- [Referenced-mesh validation report](integrated-validation.txt)
- Source: [`work/integrated_concept.py`](../../work/integrated_concept.py)

The historical integrated views use the actual archived two-shell bird mesh and
the earlier shoulder-drive pivot/enclosure meshes. Exploded spacing is
illustrative. These renders do not represent the corrected body-drive/free-wing
mechanism and add no collision, thermal, airflow, screw, press-fit, or
physical-print validation claim.

## Foot/perch pivot files

- [Assembled foot-axis concept](foot-pivot-assembled.png)
- [Circular nub/toe close-up](foot-pivot-feet-closeup.png)
- [Feet in actual lower-body context](foot-pivot-feet-on-bird.png)
- [Integral body/pivot continuity](foot-pivot-integral-body.png)
- [Three-position ±12° motion view](foot-pivot-motion.png)
- [Bearing and fastener half-section](foot-pivot-section.png)
- [Exploded assembly](foot-pivot-exploded.png)
- [STEP assembly](foot-pivot-concept.step)
- [Validation report](foot-pivot-validation.txt)
- Six printable concept STLs: integral body-drive, bearing block, drive cup,
  adapter, horn, and wing retainer
- Source: [`work/foot_pivot_concept.py`](../../work/foot_pivot_concept.py)

`foot-pivot-carrier.stl` is retained only as the superseded pre-union reference
from the prior checkpoint. It is not a current printable part; use
`foot-pivot-integral-body-drive.stl` for the continuous body/pivot concept.

This corrected pass translates local foot point `(-1.0, -42.9)` mm to the exact
center of the Ø105 mm base and SG90 axis, placing the pivot 0.10 mm closer to
the lower body than the prior `(-1.0, -43.0)` checkpoint. The archived body
geometry, hidden diagonal integral web, pivot rod/shaft, and feet are one
continuous printable driven solid; the separate wing receives only shoulder
translation and stays at a constant gravity-referenced angle. The visible perch
is a provisional
Ø5.0 × 1.0 mm circular nub with two same-plane Ø8.0 OD / Ø5.4 ID × 1.0 mm toe
arcs. Its `z=17.15–18.15 mm` plane begins 0.537 mm ahead of the larger wing's
true `z=16.613 mm` front limit, so it reads as little feet around a circle
rather than a projecting stalk.

All seven modeled axis references have 0.000 mm offset. The integral foot-drive
geometry outside the archived body and the visible foot feature were checked
against the larger free wing at 61 body poses from −15° through +15°. Both
maximum overlap values are 0.000000 mm³; minimum clearances are 0.559 mm for
the foot-drive geometry and 0.550 mm for the visible nub/toes. At −12°, 0°, and
+12°, shoulder error and body/wing intersection are zero; the wing retainer
leaves a provisional 0.55 mm no-clamp gap. The enclosure bearing carries
structural load; the SG90 does not. Motor adequacy, integral-web strength,
print orientation, printed interfaces, stops, wear, and physical fit remain
unvalidated.

## Larger free-wing files

- [Archived-versus-larger comparison](larger-wing-before-after.png)
- [Body-drive/free-wing motion clearance](larger-wing-motion-clearance.png)
- [Printable concept STL](larger-wing-free-concept.stl)
- [Concept STEP](larger-wing-free-concept.step)
- [Validation report](larger-wing-validation.txt)
- Source: [`work/larger_wing_concept.py`](../../work/larger_wing_concept.py)

The whole visible profile is scaled 1.08× around the unchanged shoulder center,
raising its planar face area from 1042.631 to 1216.131 mm² (+16.64%). The Ø7
shaft, Ø19.1 boss, 4.8 mm face thickness, lug, retainer axis, and body bearing
remain unchanged. The standalone cross-check reports zero body/wing and compact
nub/wing overlap across the same 61-pose ±15° sweep, with 0.559 mm minimum
compact-nub distance. No notch, slot, relief, or forced wing angle is used.
