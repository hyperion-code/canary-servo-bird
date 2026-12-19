# Foot/perch pivot revision

Status: **integral body/pivot geometry generated; physical fit and web strength remain provisional**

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
geometric center of the base and the bird's feet. The archived body geometry,
hidden integral web, pivot rod/shaft, and feet are one continuous printable
driven solid that rotates with the servo. There is no detachable
body-to-carrier attachment. The wing stays a separate gravity-referenced,
free-floating part on the original round shoulder bearing and is only retained
axially, with deliberate no-clamp/no-preload clearance.

The active mapping moves local foot point `(-1, -42.9)` onto the Ø105 mm base
and SG90 center at `(0, 0)`. This places the pivot 0.10 mm closer to the lower
body than the prior `(-1, -43)` checkpoint. The visible perch is deliberately
almost end-on: a provisional Ø5.0 × 1.0 mm circular nub with two same-plane
Ø8.0 OD / Ø5.4 ID × 1.0 mm toe arcs. Their front faces are coplanar at
`z=18.15 mm`, so the front view reads as two little feet around a circle rather
than a long projecting rod. A horizontal perch bar, full collars stacked along
the axis, or straight foot tabs are explicitly not the requested geometry.

The visible nub/toes begin at `z=17.15 mm`, 0.537 mm in front of the enlarged
wing's true `z=16.613 mm` forward limit. A hidden Ø5.6 mm stem and provisional
6 mm-wide diagonal integral web continue into the lower body as the same
printed solid. That web keeps the body rigidly driven after lowering the axis
out of the wing silhouette; it does not cross or clamp the separate free-wing
bearing.

The complete visible wing profile is uniformly 8% larger about the unchanged
shoulder center (+16.64% planar face area). Its Ø7 shaft, Ø19.1 boss, 4.8 mm
face thickness, and bearing interface are not scaled. The nub, toes,
body-drive shaft, stationary bearing, SG90 output, and base share one modeled
centerline with 0.000 mm offset.

The revised `-42.9 mm` mapping passes the exact 61-pose ±15° sweep with zero
overlap. Minimum clearance is 0.559 mm for the complete integral foot-drive
geometry and 0.550 mm for the visible nub/toes. The pre-fuse web/body overlap is
39.896 mm³, providing material continuity for the single-solid Boolean. A
second 0.10 mm move to `-42.8 mm` was rejected because it reduces the critical
foot-drive/wing clearance to 0.459 mm, below the 0.50 mm constraint.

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
- Verify the front projection of the coaxial nub is circular and the toe arcs
  occupy the same thin front plane.
- Report the pivot/nub and swept-wing axial extents. Preserve positive axial
  separation, then perform an exact 61-pose integral-body-drive-to-wing BRep
  check across −15° through +15° in 0.5° increments. Require zero overlap and a
  minimum distance of at least 0.50 mm for the foot-drive geometry outside the
  archived body and for the visible nub/toes.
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
- Validate the fused body/pivot as one solid and treat integral-web strength and
  print orientation as unvalidated until physically tested.
