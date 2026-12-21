# Design handoff

## Verified facts from the archived model

- Folded assembly envelope: approximately 52.05 × 80.00 × 16.60 mm.
- Body thickness: 11.20 mm.
- Wing face thickness: 4.80 mm.
- Pivot axis is normal to the bird's side profile.
- Current rotating shaft: 7.0 mm diameter.
- Current body bore: 7.6 mm diameter, giving 0.30 mm radial clearance per side.
- Current key and insertion slot are 4.6 mm and 5.4 mm wide.
- The archived validation intentionally reports zero pull-out obstruction at the
  180-degree insertion angle. The reported fall-out is therefore inherent to
  the bayonet design, not an accidental mesh defect.

## Current provisional design direction

This is a starting point for visualization, not approved CAD:

1. The active free-running wing bearing is a keyless Ø7 mm round shaft in a
   circular Ø7.6 mm body bore. The archived lug and body keyway are not present
   in active geometry.
2. Replace alignment-dependent bayonet retention with a coaxial screw: a blind
   Ø2.9 mm receiving pilot in the wing, plus a separate Ø14 × 2.4 mm
   circular retainer with a Ø3.4 mm pass-through, provisional
   Ø6.4→Ø3.4 × 1.5 mm countersink, and provisional Ø6.2 mm-head /
   Ø3.0 mm-shank flat-head screw envelope. The retainer bottoms on the shaft
   and leaves 0.55 mm to the body rather than clamping the bearing.
3. Transmit servo torque to the **body at the foot axis** through the integral
   shaft's direct socket around a provisional 20-tooth Ø4.8/Ø4.2 mm SG90 spline
   envelope. Use 0.12 mm nominal profile clearance in the concept; the actual
   spline must be measured and coupon-tested.
4. Keep the **wing free** on its round shoulder bearing. Its circular retainer
   leaves axial running clearance; no lug, keyway, flat, clamp, or servo-torque
   path crosses that bearing. The direct SG90 socket exists only in the
   integral body shaft.
5. Put the SG90/body/foot axis at the geometric center of the provisional
   Ø105 mm circular base and map the bird's active local foot point
   `(-1, -42.6)` onto it. This is 0.30 mm closer to the lower body than the
   prior `(-1, -42.9)` checkpoint.
6. Use a plain, flat Ø6.0 × 3.0 mm hollow peg from `z=0.6` to `z=3.6`, with an
   open Ø4.3 mm screw-head/driver tunnel and 0.85 mm radial wall. The archived
   body geometry, hidden diagonal integral web, pivot rod/shaft, and peg form one continuous
   printable driven solid. The former long stem, toe arcs, decorative nub,
   button, counterbore, and pick notch are superseded. There is no detachable
   body-to-carrier attachment.
7. Enlarge the visible free-wing profile uniformly by 8% about the unchanged
   shoulder center (+16.64% planar face area) without scaling its pivot hardware.
   Keep the short driven foot pivot outside the wing's full modeled sweep.
8. Run the integral Ø7 mm shaft in the reinforced Ø7.6 mm enclosure-top bore so
   servo hardware is not the sole radial support. Preserve the 0.20 mm moving
   flange/stationary-top gap. Keep the flat Ø105 mm visible face clear except
   for the centered bore; the Ø14 support remains buried below it.
9. Insert the included short servo screw from the bird/front side. Its
   provisional Ø4.0 mm head passes through the Ø4.3 mm straight tunnel and
   bears at `z=-2.60` on a finite 0.80 mm load land just above the spline. Only
   its Ø2.0 mm shank passes through the body's Ø2.2 mm clearance bore into the
   servo output. Leave that access open through the short peg; do not add a
   separate cap, locating counterbore, interference plug, or decorative top feature.
10. Remove the former three raised face pads, rear-face recess, and top vents.
    Route provisional SEN0678 airflow through three concealed 2.2 × 8 mm
    perimeter-wall slots and retain the USB-C side opening.

## Open questions that must remain visible in renders

- The Ø2.9 mm feature is now treated as the receiving thread pilot. Confirm
  whether it will be printed undersize for direct thread forming or tapped
  after printing, and validate it with the selected material/process.
- What exact oversized clearance diameter should the mating retainer use after
  a physical coupon test? The current M3-scale concept value is Ø3.4 mm.
- Does the selected physical flat-head screw match the provisional Ø6.2 mm
  head, Ø3.0 mm shank, and Ø6.4→Ø3.4 × 1.5 mm printed countersink?
- What are the actual SG90 spline form, output height, included-screw dimensions,
  and required driver diameter for the selected physical servo?
- Does the Ø6.0/Ø4.3 mm short-peg wall print reliably in the selected material,
  orientation, and process while retaining screwdriver access?
- Measure the identified DFRobot SEN0678 carrier's populated height,
  Gravity-connector/cable exit, mounting features, and required airflow space.
- What are the exact dimensions of the short USB micro-to-USB-C adapter?
- The current packaging checkpoint is Ø105 × 40 mm. Confirm that envelope after
  measuring the hardware, and select the final mounting orientation and screw
  size.
- What drywall screw-head and command-strip SKU should set the final bottom
  keyhole and placement-guide dimensions?
- What wing travel and servo neutral angle are required?
- What print orientation and local web thickness provide adequate strength for
  the integral body/shaft transition?
- Do the three concealed perimeter slots provide enough SEN0678 airflow without
  admitting unacceptable dust or weakening the wall?
- Bambu import and display-color assignment are deliberately deferred until the
  improved geometry is approved; the earlier colored 3MF is historical.

All dimensions introduced while answering these questions should be called out
as provisional until measured or explicitly confirmed.
