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
5. Put the SG90/body/foot axis at the geometric center of the circular base.
   Use a short coaxial rod with circular foot collars rather than a horizontal
   perch or straight tabs.
6. Support the bird independently at the enclosure top so servo hardware is not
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
- Does `STCC4` refer to a bare sensor or a particular breakout board, and what
  are its exact dimensions and ventilation requirements?
- What are the exact dimensions of the short USB micro-to-USB-C adapter?
- What circular enclosure diameter, thickness, mounting orientation, and screw
  size are desired?
- What drywall screw-head and command-strip SKU should set the final bottom
  keyhole and placement-guide dimensions?
- What wing travel and servo neutral angle are required?

All dimensions introduced while answering these questions should be called out
as provisional until measured or explicitly confirmed.
