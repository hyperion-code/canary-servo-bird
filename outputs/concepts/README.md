# Servo/enclosure concept gallery

These are geometry-derived provisional concepts, not print-ready production
CAD. Physical SG90, fastener, printer-fit, SEN0678, USB-adapter, wiring, and
material checks are still required.

## Current inspection views

| View | What it proves digitally | Remaining gate |
| --- | --- | --- |
| [Flush perch and air passages](flush-perch-sensor-air.png) | The perch ends flush with the leg. All three slots reach above the modeled sensor face at z=35 mm. | Keep glue and wires clear and test sensor response after assembly. |
| [Short plain body-drive peg](direct-servo-short-peg.png) | The former long stem, toe arcs, decorative nub, counterbore, loose cap, and pick notch are absent. The body now ends in a flat Ø6.0 × 1.2 mm hollow peg with an open Ø4.3 mm screw-head/driver tunnel. | Measure the SG90 spline, included screw, driver access, and printed wall strength. |
| [Direct-servo screw load path](direct-servo-screw-load-path.png) | The front-loaded Ø4.0 mm head bears at `z=-2.60` on a finite 0.80 mm land just above the spline; only the Ø2.0 mm shank continues into the servo. | Measure the actual screw head, under-head length, tapped depth, driver, and spline output. |
| [Body-drive and free-wing sections](direct-servo-short-peg-section.png) | The body is driven directly at base center while the keyless wing remains a separate, unclamped shoulder part. The 61-pose exact BRep minimum is 10.028 mm with zero complete-body overlap. | Print-test the body web, Ø6.0/Ø4.3 peg wall, stops, wear, and balance. |
| [Clean circular base face](enclosure-clean-face-concept.png) | The flat Ø105 visible face has one exterior opening: the centered Ø7.6 drive bore. The active bird is shown at true height and may overhang the base. | Confirm the exterior aesthetic and physical bird/deck relationship. |
| [Clean-face axial and airflow sections](enclosure-clean-face-section.png) | The Ø14 reinforcement stays buried, the moving root flange retains a 0.20 mm deck gap, and three concealed 2.2 × 8 mm perimeter slots replace the top vents. | Measure SEN0678 populated height, cable exit, airflow needs, and membrane clearance. |
| [Enclosure overview](enclosure-concept-overview.png) | Combines the clean face with the unchanged underside packing study. | Verify all real hardware and assembly access. |
| [Enclosure underside](enclosure-underside-concept.png) | Shows SG90, Teensy/header-wire keepout, SEN0678, USB-C side opening, power keepout, four enclosure fasteners, two drywall keyholes, and two command-strip guides. | Verify hardware envelopes, wall hardware, adhesive SKU, wiring, and retention. |
| [Countersunk round wing pivot](wing-pivot-countersunk-retainer.png) | The archived key/lug/keyway are removed in favor of a round Ø7 shaft, circular Ø7.6 bore, Ø2.9 receiving pilot, Ø3.4 retainer pass-through, and a no-clamp circular retainer. | Select and coupon-test the actual screw, countersink, receiving pilot, and running fit. |
| [Ø110-to-Ø105 packing comparison](enclosure-diameter-comparison.png) | The Ø105 study retains the modeled electronics and Dupont-routing envelopes used by the generator. | Confirm the real components and cable bend radii. |
| [Larger free-wing comparison](larger-wing-before-after.png) | The visible wing profile is 8% larger about its unchanged shoulder center while the pivot hardware remains unscaled. | Physical balance, appearance, and servo-load testing. |

## Current mechanical checkpoint

- The servo axis, Ø7 body shaft, Ø7.6 enclosure support bore, and active bird
  foot point `(-1, -42.6)` are coaxial at the geometric center of the base.
- The archived body, hidden web, rear shaft, and short peg are one printable
  driven solid. The plain peg runs from `z=0.6` to `z=1.8`, is Ø6.0 mm outside,
  and keeps the Ø4.3 mm screw-head/driver tunnel open with 0.85 mm radial wall.
- The screw loads from the bird/front side. Its underside bears 0.90 mm ahead
  of the provisional spline tip on a 0.80 mm printed land; head/body contact is
  zero-distance, head/servo overlap is zero, and the modeled bearing annulus is
  approximately 8.77 mm².
- The enlarged wing remains free on its independent round shoulder bearing.
  The 61-pose ±15° sweep reports an exact 10.028 mm BRep minimum and
  0.000000 mm³ complete-body/wing overlap. A zero AABB screen is inconclusive.
- The enclosure face is a flat Ø105 disc with only the centered Ø7.6 opening.
  There are no raised support pads, visible rear recess, or top-face sensor
  slots. The Ø14 support is internal, and the authored root-flange/deck gap is
  0.20 mm.
- Three concealed 2.2 × 8 mm perimeter slots provide a provisional SEN0678
  airflow path. The flush USB-C wall opening and internal electronics layout
  remain.
- Thread-forming/receiving holes and clearance holes remain distinct: the
  current wing concept uses a Ø2.9 receiving pilot and Ø3.4 pass-through.

## CAD and validation files

- [Bird/body assembly STEP](foot-pivot-concept.step)
- [Integral body-drive STEP](foot-pivot-integral-body-drive.step)
- [Free-wing STEP](foot-pivot-free-wing.step)
- [Foot-pivot validation report](foot-pivot-validation.txt)
- [Enclosure STEP](enclosure-concept.step)
- [Enclosure validation report](enclosure-validation.txt)
- Sources: [`work/foot_pivot_concept.py`](../../work/foot_pivot_concept.py) and
  [`work/enclosure_concept.py`](../../work/enclosure_concept.py)

## Packaging status

Bambu Studio import and display-color assignment are deliberately deferred
until the geometry is improved and approved. The prior six-object colored 3MF,
white-button part, long-peg renders, and padded/recessed-base render are retained
as historical artifacts under
[`context/historical-artifacts/long-peg-and-padded-base/`](../../context/historical-artifacts/long-peg-and-padded-base/).
They are not current print inputs and are outside the live gallery.

The future package builder is already button-free and neutral: it prepares five
separately named geometry objects with no material or color records. Its XML
was checked in memory, but no new 3MF was written or imported in this pass.
