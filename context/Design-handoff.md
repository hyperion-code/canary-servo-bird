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

1. Preserve a round free-running bearing between the wing shaft and body.
2. Replace the alignment-dependent bayonet retention with a coaxial,
   screw-retained feature using the requested Ø2.9 mm receiving pilot, a
   separately oversized mating clearance bore, and a counterbore on the
   retainer side.
3. Transmit servo torque to the **body at the foot axis** through a separate,
   one-orientation adapter and non-radially-symmetric drive pocket rather than
   relying on screw friction.
4. Keep the **wing free** on its original round shoulder bearing. Its round
   retainer leaves axial running clearance; no D-key, clamp, or servo torque
   path crosses that bearing.
5. Put the SG90/body/foot axis at the geometric center of the provisional
   Ø105 mm circular base and map the bird's active local foot point
   `(-1, -42.9)` onto it. This is 0.10 mm closer to the lower body than the
   prior `(-1, -43)` checkpoint.
6. Use a Ø5 × 1 mm almost end-on circular nub with two same-plane Ø8/Ø5.4 ×
   1 mm toe arcs rather than a horizontal perch, long stalk, full axial collars,
   or straight tabs. The archived body geometry, hidden diagonal integral web,
   pivot rod/shaft, and feet form one continuous printable driven solid. There
   is no detachable body-to-carrier attachment.
7. Enlarge the visible free-wing profile uniformly by 8% about the unchanged
   shoulder center (+16.64% planar face area) without scaling its pivot hardware.
   Keep the short driven foot pivot outside the wing's full modeled sweep.
8. Support the bird independently at the enclosure top so servo hardware is not
   the structural support and the visible bird cannot rub the base.

## Open questions that must remain visible in renders

- The Ø2.9 mm feature is now treated as the receiving thread pilot. Confirm
  whether it will be printed undersize for direct thread forming or tapped
  after printing, and validate it with the selected material/process.
- What exact oversized clearance diameter should the mating retainer use after
  a physical coupon test? The current M3-scale concept value is Ø3.4 mm.
- What screw head diameter and depth should set the counterbore?
- Which SG90 horn and hole pattern will be used?
- What exact press-fit allowance, material, printer, and process are intended?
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

All dimensions introduced while answering these questions should be called out
as provisional until measured or explicitly confirmed.
