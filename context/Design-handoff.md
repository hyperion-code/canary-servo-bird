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
3. Transmit servo torque to the **body at the foot axis** through a separate,
   one-orientation adapter and non-radially-symmetric drive pocket rather than
   relying on screw friction.
4. Keep the **wing free** on its round shoulder bearing. Its circular retainer
   leaves axial running clearance; no lug, keyway, flat, clamp, or servo-torque
   path crosses that bearing. The one-orientation non-round interface exists
   only in the separate servo/body drive stack.
5. Put the SG90/body/foot axis at the geometric center of the provisional
   Ø105 mm circular base and map the bird's active local foot point
   `(-1, -42.6)` onto it. This is 0.30 mm closer to the lower body than the
   prior `(-1, -42.9)` checkpoint.
6. Use a Ø5 × 1 mm almost end-on circular nub on a Ø5.0 mm stem with two
   same-plane Ø7.6/Ø4.8 mm toe arcs rather than a horizontal perch, long
   stalk, full axial collars, or straight tabs. Blend it into a Ø10.5 mm hub
   through a 5.0→6.4 mm tapered web and a Ø16.5 mm root flange. The archived
   body geometry, hidden diagonal integral web,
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
- Does the selected physical flat-head screw match the provisional Ø6.2 mm
  head, Ø3.0 mm shank, and Ø6.4→Ø3.4 × 1.5 mm printed countersink?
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
