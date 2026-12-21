# Foot/perch pivot revision

Status: **elegant integral body/pivot and keyless wing retainer pass digital
geometry/export checks; physical fit and web strength remain provisional**

## User direction

- Rotate the bird about its **feet** rather than the dead center of the bird.
- Put that motor/foot axis at the geometric center of the circular base.
- Rigidly connect the bird body to the servo while leaving the wing free to
  rotate independently on the rebuilt round bearing at its shoulder axis.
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
free-floating part on the rebuilt round bearing at the original shoulder axis
and is only retained
axially, with deliberate no-clamp/no-preload clearance.

The active mapping moves local foot point `(-1, -42.6)` onto the Ø105 mm base
and SG90 center at `(0, 0)`. This places the pivot 0.30 mm closer to the lower
body than the prior `(-1, -42.9)` checkpoint. The visible perch is deliberately
almost end-on: a provisional Ø5.0 × 1.0 mm circular nub on a Ø5.0 mm stem,
with two same-plane Ø7.6 OD / Ø4.8 ID × 1.0 mm toe arcs. Their front faces are coplanar at
`z=18.15 mm`, so the front view reads as two little feet around a circle rather
than a long projecting rod. A horizontal perch bar, full collars stacked along
the axis, or straight foot tabs are explicitly not the requested geometry.

The visible nub/toes begin at `z=17.15 mm`. A hidden Ø5.0 mm stem, Ø10.5 mm
hub, 5.0→6.4 mm tapered diagonal web, and Ø10.5 mm root flange continue into
the lower body as the same printed solid. That slimmer, rounded transition keeps
the body rigidly driven after lowering the axis out of the wing silhouette; it
does not cross or clamp the separate free-wing bearing.

The complete visible wing profile is uniformly 8% larger about the unchanged
shoulder center (+16.64% planar face area). Its active interface is an unscaled,
fully circular Ø7 shaft in a circular Ø7.6 body bore; the archived bayonet lug
and body keyway are removed from the active geometry. The nub, toes, integral
body-drive shaft, reinforced enclosure-top support bore, SG90 output, and base
share one modeled centerline with 0.000 mm offset.

Wing retention is now a separate Ø14 × 2.4 mm circular part with a Ø3.4 mm
pass-through and provisional Ø6.4→Ø3.4 × 1.5 mm countersink. A provisional
Ø6.2 mm-head / Ø3.0 mm-shank flat-head screw engages the wing's blind Ø2.9 mm
receiving pilot. The retainer bottoms on the extended wing shaft and leaves a
0.55 mm body gap, so it retains axially without preloading the bearing. No key,
lug, flat, or torque path remains at the wing.

The body drive is now deliberately simple: the old cup, separate plastic
adapter, horn proxy, and separate bearing block are removed. The integral Ø7
mm shaft runs in the reinforced Ø7.6 mm enclosure-top bore with a 0.20 mm
root-flange running gap. Its rear socket fits around a provisional 20-tooth
Ø4.8/Ø4.2 mm SG90 spline envelope with 0.12 mm nominal profile clearance. The
included short servo screw is preloaded through that larger rear socket, passes
through a Ø2.2 mm body bore, and threads only into the servo output. A Ø3.2 mm
front bore admits the driver.

A separate removable white button closes the front driver bore without standing
proud of the bird. Its Ø3.35 × 0.25 mm face sits at `z=17.15`, exactly 1.00 mm
behind the surrounding yellow foot/nub face at `z=18.15`, in a provisional
Ø3.50 mm locating counterbore with 0.075 mm radial clearance. A Ø3.30 ×
0.75 mm interference plug engages the Ø3.20 mm driver bore while leaving
0.75 mm of nominal stem wall at the seat. A tiny edge pick notch provides
removal access. The button visually covers the deeply recessed screw but
neither touches nor preloads its head; seat, interference, and removal remain
coupon-dependent. The generated inspection sheet is
`outputs/concepts/direct-servo-body-button-cap.png`.

The updated `-42.6 mm` geometry passes the exact 61-pose sweep from −15°
through +15°: maximum drive-core, complete-body, and visible-foot overlaps are
all 0.000000 mm³. Minimum drive-core and visible-foot clearances are 0.559 mm
and 0.550 mm. The fused body/pivot is one valid watertight solid with
47.028 mm³ pre-union web/body seam overlap; the assembly STEP re-imports as 9
valid solids. The body/deck gap is 0.200 mm, minimum nominal spline-socket wall
is 0.98 mm, and the front access leaves 0.90 mm radial stem wall. These are
digital checks, not physical strength or fit approval.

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
- Show the wing retainer's axial running gap and confirm no lug, keyway, flat,
  clamp, or servo-torque path crosses the free shoulder bearing.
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
- Verify that the Ø4.0 mm provisional included-screw head can be preloaded
  through the larger rear socket, seats behind the Ø3.2 mm driver bore, and
  threads only into the SG90 output through the Ø2.2 mm body pass-through.
- Verify the recessed Ø3.35 × 0.25 mm white face, Ø3.50 mm locating seat,
  Ø3.30/Ø3.20 mm plug/bore interference, and pick notch remain removable,
  clear the wing, and do not become a screw-preload surface.
- Check exported solids, mesh watertightness, intended contacts, and clearances.
- Use separate named dimensions for undersized thread-receiving pilots and
  oversized screw pass-through holes. Preserve the Ø2.9 mm receiving pilot;
  use Ø3.4 mm as the provisional mating clearance until coupon-tested. Also
  verify the provisional Ø6.4→Ø3.4 × 1.5 mm countersink and matching
  Ø6.2 mm-head / Ø3.0 mm-shank flat-head screw with the selected hardware.
- Mark actual SG90 spline/output/screw/driver dimensions, torque, direct-socket
  fit, button fit, wear, and real-world balance as unvalidated until measured
  or physically tested.
- Validate the fused body/pivot as one solid and treat integral-web strength and
  print orientation as unvalidated until physically tested.
