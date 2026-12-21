# Servo/enclosure concept gallery

All files in this folder are **concepts with provisional dimensions** until a
specific fastener, SG90 spline/output/screw, SEN0678 populated height/cable exit, USB adapter,
printer, and enclosure size are confirmed. Geometry-derived renders should be
preferred over generated concept art.

## Planned views

| View | Purpose | Status |
| --- | --- | --- |
| [Enclosure underside](enclosure-underside-concept.png) | Show SG90, Teensy/header-wire volume, SEN0678 vent zone, USB-C side opening, screw bosses, two wall keyholes, and two command-strip guides | Geometry/export, envelope checks, and wall-mount separation checks passed; hardware verification pending |
| [Enclosure diameter comparison](enclosure-diameter-comparison.png) | Compare the previous Ø110 layout with the repacked Ø105 layout using the same electronics and cable envelopes | Ø105 preserves at least 3.00 mm modeled inner-wall margin; physical hardware pending |
| [Larger free wing](larger-wing-before-after.png) | Compare the archived wing with the full outline enlarged 8% about its unchanged shoulder center | Face area +16.64%; active shaft is rebuilt round and unscaled |
| [Foot-axis motion](foot-pivot-motion.png) | Show the body rotating ±12° about the centered true-foot axis while the larger separate wing stays gravity-referenced | 61-pose closer-axis sweep passed with zero overlap; physical torque, stops, and fit pending |
| [Feet in body context](foot-pivot-feet-on-bird.png) | Show the actual lower body with the central circular nub and two toe arcs | Geometry-derived true-scale crop; physical appearance pending |
| [Integral body and pivot](foot-pivot-integral-body.png) | Show that the archived body geometry, hidden web, pivot shaft, nub, and feet are one continuous printable driven solid while the wing remains separate | Geometry-derived single-solid continuity view; web strength, print orientation, and physical fit pending |
| [Elegant closer foot pivot](foot-pivot-elegant-closer.png) | Compare the `-42.9` and `-42.6` foot axes and expose the slimmer rounded hub/web/toe integration | Geometry-derived view; 61-pose clearance and one-solid checks passed |
| [Countersunk round wing pivot](wing-pivot-countersunk-retainer.png) | Compare the archived key with the active keyless round shaft and show the countersunk screw stack in axial section | Actual-BRep checks passed; screw/countersink and printed fit still require a hardware coupon |
| [Direct SG90 body drive](direct-servo-body-button-cap.png) | Inspect the direct spline socket, included short screw, reinforced top bore, front tool access, and white button recessed 1.00 mm below the yellow foot/nub face | Generated BReps pass nominal geometry checks; actual SG90/screw/driver and printed fits require measurement/coupons |
| [Color-assigned Bambu printable set](canary-direct-servo-printable-set.3mf) | Open the six current printable parts as separate named objects with warm-white enclosure, yellow body, gold wing, gray retainer, and white access button | Standards-based 3MF; colors are display assignments, not a printer/process preset |

## Proposed render legend

- Yellow: archived bird/wing geometry.
- White: removable front driver-access button, recessed below the yellow face.
- Blue: SG90 placeholder and provisional direct spline.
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
keepout, and 3.32 mm at the SEN0678 envelope. The unscaled 80 mm bird's active
local `(-1, -42.6)` foot point lands at the exact base/SG90 center and
intentionally overhangs the Ø105 disk by 30.07 mm. All three repositioned
support probes retain 100% projected body-footprint coverage. The old Ø26
retention coupler is removed. An integral Ø14 outer / Ø7.6 bore × 3.70 mm
support is fused into the top, and the SG90 is raised 3.15 mm for direct output
engagement while retaining 0.15 mm body-to-support gap.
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
- [Elegant closer-axis comparison](foot-pivot-elegant-closer.png)
- [Keyless countersunk wing-pivot comparison/section](wing-pivot-countersunk-retainer.png)
- [Integral body/pivot continuity](foot-pivot-integral-body.png)
- [Direct SG90 body drive and white button](direct-servo-body-button-cap.png)
- [Three-position ±12° motion view](foot-pivot-motion.png)
- [Bearing and fastener half-section](foot-pivot-section.png)
- [Exploded assembly](foot-pivot-exploded.png)
- [STEP assembly](foot-pivot-concept.step)
- [Validation report](foot-pivot-validation.txt)
- Four active printable concept STLs: integral body-drive, free wing, wing
  retainer, and removable white button cap
- [Six-object color-assigned 3MF](canary-direct-servo-printable-set.3mf), also
  including the enclosure top and bottom; deterministic builder:
  [`work/build_bambu_printable_set.py`](../../work/build_bambu_printable_set.py)
- Source: [`work/foot_pivot_concept.py`](../../work/foot_pivot_concept.py)

`foot-pivot-carrier.stl` is retained only as the superseded pre-union reference
from the prior checkpoint. It is not a current printable part; use
`foot-pivot-integral-body-drive.stl` for the continuous body/pivot concept.

This active pass translates local foot point `(-1.0, -42.6)` mm to the exact
center of the Ø105 mm base and SG90 axis, placing the pivot 0.30 mm closer to
the lower body than the prior `(-1.0, -42.9)` checkpoint. The archived body
geometry, hidden diagonal integral web, pivot rod/shaft, and feet are one
continuous printable driven solid; the separate wing receives only shoulder
translation and stays at a constant gravity-referenced angle. The visible perch
is a provisional Ø5.0 × 1.0 mm circular nub on a Ø5.0 mm stem with two
same-plane Ø7.6 OD / Ø4.8 ID × 1.0 mm toe arcs. A Ø10.5 mm hidden hub,
5.0→6.4 mm tapered web, and Ø10.5 mm root flange make the transition slimmer
and more rounded while preserving one continuous driven solid.

The wing joint is also rebuilt rather than carrying the archived bayonet: a
circular Ø7 shaft runs in a circular Ø7.6 body bore and contains a blind Ø2.9
mm receiving pilot. A separate Ø14 × 2.4 mm circular retainer uses a Ø3.4 mm
pass-through, provisional Ø6.4→Ø3.4 × 1.5 mm countersink, and provisional
Ø6.2 mm-head / Ø3.0 mm-shank flat-head screw. It bottoms on the shaft and
leaves 0.55 mm to the body. No lug, keyway, flat, clamp, or servo-torque path
remains at the wing.

The old body-drive cup, separate adapter, horn proxy, and separate bearing
block are removed. The integral Ø7 mm body shaft runs directly in the
reinforced Ø7.6 mm enclosure-top bore with a 0.20 mm root-flange running gap.
Its rear socket uses a provisional 20-tooth Ø4.8/Ø4.2 mm SG90 spline envelope
with 0.12 mm nominal profile clearance. The included short servo screw is
preloaded through the larger rear socket, passes through a Ø2.2 mm body bore,
and is tightened into the servo through the Ø3.2 mm front driver bore. A
separate removable white button uses a Ø3.35 × 0.25 mm visible face at
`z=17.15`, exactly 1.00 mm behind the yellow foot/nub face at `z=18.15`. A
provisional Ø3.50 mm counterbore locates it with 0.075 mm radial clearance, and
a Ø3.30 × 0.75 mm interference plug engages the Ø3.20 mm driver bore while
leaving 0.75 mm of stem wall at the seat. A tiny edge pick notch provides
removal access. It closes the access without preloading the screw; seat, plug,
and removal fits remain coupon-dependent.

The updated exact sweep checks 61 body poses from −15° through +15° in 0.5°
steps. Maximum drive-core, complete integral-body, and visible-foot overlap are
all 0.000000 mm³; minimum clearances are 0.559 mm for the complete drive core
and 0.550 mm for the visible nub/toes. The recessed white button independently
has 0.000000 mm³ overlap and 1.165 mm minimum wing clearance. The fused body/pivot is one valid
watertight solid with 47.028 mm³ pre-union web/body seam overlap, and the STEP
re-import contains 9 valid solids. The reinforced enclosure-top bore carries
radial load so the SG90 output is not the sole support. Motor
adequacy, integral-web strength, print orientation, printed interfaces, stops,
wear, and physical fit remain unvalidated.

## Larger free-wing files

- [Archived-versus-larger comparison](larger-wing-before-after.png)
- [Body-drive/free-wing motion clearance](larger-wing-motion-clearance.png)
- [Printable concept STL](larger-wing-free-concept.stl)
- [Concept STEP](larger-wing-free-concept.step)
- [Validation report](larger-wing-validation.txt)
- Source: [`work/larger_wing_concept.py`](../../work/larger_wing_concept.py)

The whole visible profile is scaled 1.08× around the unchanged shoulder center,
raising its planar face area from 1042.631 to 1216.131 mm² (+16.64%). The active
pivot hardware is not scaled: it is rebuilt as a round Ø7 shaft and Ø19.1 boss
with a blind Ø2.9 mm pilot in a circular Ø7.6 body bore. The archived lug and
body keyway are absent. No notch, slot, relief, or forced wing angle is used;
the closer-axis cross-check reports zero overlap and 0.559 mm minimum compact-
nub distance across 61 poses.
