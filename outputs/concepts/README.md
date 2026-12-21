# Servo/enclosure concept gallery

These are geometry-derived provisional concepts, not print-ready production
CAD. Physical SG90, fastener, printer-fit, SEN0678, USB-adapter, wiring, and
material checks are still required.

## Active MG996R inspection

[Section views](mg996r-fit.png) · [Assembly STEP](mg996r-assembly.step) · [Neutral 3MF](mg996r-inspection.3mf) · [Checks](mg996r-validation.txt)

Run `work/mg996r.py` as a standalone script. Use only the mg996r-prefixed outputs together.
The Ø116 × 50.8 mm housing keeps the motor axis centered. Four M3 × 10 screws
enter from the rear through the ears into integral top posts. Remove the back
to service them. The bird installs from the front with the drive screw and then
the separate recessed cap. Test the nominal line fit before fitting the cap.

The KEAcvise MG996R study uses the [TowerPro family envelope](https://towerpro.com.tw/product/mg996r/)
of 40.7 × 19.7 × 42.9 mm. Verify 49 × 10 mm hole spacing, 10 mm shaft offset,
ear height, 25T Ø6 spline, M3 × 7 center screw, usable thread depth and case
clearance on the actual unit. Test a socket coupon before loading the bird.
Use a separately regulated servo supply with common ground and verify peak current.

Slide the Teensy along the guides toward the adapter. Dry-fit the full stack
before gluing the adapter shoulder to the inside pad. The assumed adapter spans
18 mm from PCB edge to the flat, with a 9 × 3.4 mm nose in a 9.6 × 4 mm opening.
Verify insertion depth, plug shell clearance and wire bends. The sensor and power
volumes are placement studies. Keep the three air paths free of wiring and glue.
Check supports and print orientation before slicing.

## Previous SG90 inspection views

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

The [neutral inspection plate](canary-direct-servo-printable-set.3mf) includes
the flush perch and raised side slots. The prior six-object colored 3MF,
white-button part, long-peg renders, and padded/recessed-base render are retained
as historical artifacts under
[`context/historical-artifacts/long-peg-and-padded-base/`](../../context/historical-artifacts/long-peg-and-padded-base/).
They are not current print inputs and are outside the live gallery.

The package contains five separate objects without material or color records.
Review orientation and supports before slicing.
