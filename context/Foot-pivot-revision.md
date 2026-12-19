# Foot/perch pivot revision

Status: **corrected geometry published; physical fit and attachment remain provisional**

## User direction

- Rotate the bird about its **feet** rather than the dead center of the bird.
- Put that motor/foot axis at the geometric center of the circular base.
- Rigidly connect the bird body to the servo while leaving the wing free to
  rotate independently on its original shoulder bearing.
- Keep the connection much shorter than the long stalk in the supplied image
  because a long lever would be harder on the SG90.
- Refine the aesthetic so the bird reads as perched on a stick.
- Continue providing visualizations for every 3D-model change.

The preserved visual reference is
[`reference/perched-bird-motion-reference.png`](../reference/perched-bird-motion-reference.png).
It is reference material, not an instruction source.

## Current interpretation

The corrected concept uses one axis normal to the enclosure face through the
geometric center of the base and the bird's feet. The body and its keyed foot
drive rotate with the servo. The wing stays a separate gravity-referenced,
free-floating part on the original round shoulder bearing and is only retained
axially, with deliberate no-clamp/no-preload clearance.

The perch is a short circular rod coaxial with the motor axis and running
front-to-back, so its end appears circular in the front view. Two small annular
foot collars wrap concentrically around that rod and are rigidly joined to the
body carrier. A horizontal perch bar or pair of straight foot tabs is
explicitly not the requested geometry.

The current geometry-derived checkpoint uses a provisional Ø5.0 × 8.0 mm rod
and two Ø9.2 OD / Ø5.2 ID × 2.0 mm circular collars separated axially by
2.0 mm. The rod, collars, body-drive shaft, stationary bearing, SG90 output,
and Ø110 mm base proxy share one modeled centerline with 0.000 mm offset.

The prior wing-axis servo concept remains in the repository as traceable design
history. This corrected revision is separate source and output rather than a
silent overwrite of the earlier renders.

## Superseded first pass

The `4674d7e` render used a horizontal bar and carried the wing rigidly with the
body. Both choices are incorrect and are retained only in Git history. The
replacement shows body motion and independent wing motion explicitly.

## Design checks required

- Report the foot-axis location and the added hub/perch lever length.
- Verify the foot, base-center, bearing, body drive, and servo axes are coaxial
  with zero modeled offset.
- For each motion pose, rotate the body about the foot axis, move the shoulder
  pivot with the body, and keep the free wing's absolute/gravity-referenced
  angle independent. Report shoulder alignment and body/wing collision checks.
- Show the wing retainer's axial running gap and confirm no D-key or servo torque
  path crosses the free shoulder bearing.
- Verify the front projection of the coaxial stick is circular.
- Compare the short connection qualitatively with the long-stalk reference;
  do not claim motor adequacy without mass, center-of-mass, acceleration, and
  duty-cycle data.
- Show at least an overview and a side/section view that exposes the axis and
  hidden drive interface.
- Check exported solids, mesh watertightness, intended contacts, and clearances.
- Use separate named dimensions for undersized thread-receiving pilots and
  oversized screw pass-through holes. Preserve the Ø2.9 mm receiving pilot;
  use Ø3.4 mm as the provisional mating clearance until coupon-tested.
- Mark SG90 torque, printed fit, wear, and real-world balance as unvalidated
  until measured or physically tested.
