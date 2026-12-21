# Foot/perch pivot revision

Status: **front-loaded local screw-seat integral body and keyless wing retainer pass digital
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
hidden integral web, pivot rod/shaft, and short hollow peg are one continuous printable
driven solid that rotates with the servo. There is no detachable
body-to-carrier attachment. The wing stays a separate gravity-referenced,
free-floating part on the rebuilt round bearing at the original shoulder axis
and is only retained
axially, with deliberate no-clamp/no-preload clearance.

The active mapping moves local foot point `(-1, -42.6)` onto the Ø105 mm base
and SG90 center at `(0, 0)`. This places the pivot 0.30 mm closer to the lower
body than the prior `(-1, -42.9)` checkpoint. The active exterior feature is a
plain, flat Ø6.0 × 1.2 mm hollow peg from `z=0.6` to `z=1.8`. Its Ø4.3 mm
screw-head/driver tunnel remains open, leaving 0.85 mm of radial wall. The
former 16.75 mm stem, toe arcs, decorative nub, button, front counterbore, interference plug,
and pick notch are removed. The hidden hub, diagonal web, root flange, rear
shaft, and peg remain fused into the lower body as one printable solid and do
not cross or clamp the separate free-wing bearing.

The complete visible wing profile is uniformly 8% larger about the unchanged
shoulder center (+16.64% planar face area). Its active interface is an unscaled,
fully circular Ø7 shaft in a circular Ø7.6 body bore; the archived bayonet lug
and body keyway are removed from the active geometry. The short peg, integral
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
included short servo screw loads from the bird/front side. Its provisional
Ø4.0 mm head passes through the Ø4.3 mm straight tunnel and its underside bears
at `z=-2.60`, 0.90 mm ahead of the spline tip, on a finite 0.80 mm printed land.
Only its Ø2.0 mm shank passes through the Ø2.2 mm body clearance bore and
threads into the servo output; its modeled tip-to-pilot-floor clearance is
0.30 mm.
The bore is intentionally left open; there is no loose access-cover print or
decorative front hardware. The generated inspection sheets are
`outputs/concepts/direct-servo-short-peg.png`,
`outputs/concepts/direct-servo-short-peg-section.png`, and the magnified load
path proof `outputs/concepts/direct-servo-screw-load-path.png`.

The updated `-42.6 mm` geometry passes the exact 61-pose sweep from −15°
through +15°: maximum drive-core, complete-body, and short-peg overlaps are
all 0.000000 mm³. The short peg has an exact 10.028 mm BRep minimum; the AABB
screen reaches zero where its boxes overlap, which is inconclusive rather than
contact. The fused body/pivot is one valid watertight solid. The body/deck gap
is 0.200 mm, minimum nominal spline-socket wall is 0.98 mm, and the Ø6.0/Ø4.3
mm front access leaves 0.85 mm radial wall. These are
digital checks, not physical strength or fit approval.

The prior wing-axis servo concept remains in the repository as traceable design
history. This corrected revision is separate source and output rather than a
silent overwrite of the earlier renders.

## Superseded first pass

The `4674d7e` render used a horizontal bar and carried the wing rigidly with the
body. Both choices are incorrect and are retained only in Git history. The
replacement shows body motion and independent wing motion explicitly.

## Design checks required

- Report the foot-axis location and the short peg's axial length.
- Verify the foot, base-center, bearing, body drive, and servo axes are coaxial
  with zero modeled offset.
- For each motion pose, rotate the body about the foot axis, move the shoulder
  pivot with the body, and keep the free wing's absolute/gravity-referenced
  angle independent. Report shoulder alignment and body/wing collision checks.
- Show the wing retainer's axial running gap and confirm no lug, keyway, flat,
  clamp, or servo-torque path crosses the free shoulder bearing.
- Verify the coaxial peg has a flat annular face and contains no toe arc,
  counterbore, cap, or decorative top feature.
- Report the short-peg and swept-wing extents, then perform an exact 61-pose
  integral-body-drive-to-wing BRep
  check across −15° through +15° in 0.5° increments. Require zero overlap and a
  minimum distance of at least 0.50 mm for the foot-drive geometry outside the
  archived body and for the short peg.
- Compare the short connection qualitatively with the long-stalk reference;
  do not claim motor adequacy without mass, center-of-mass, acceleration, and
  duty-cycle data.
- Show at least an overview and a side/section view that exposes the axis and
  hidden drive interface.
- Verify that the Ø4.0 mm provisional included-screw head can enter from the
  bird/front side through the Ø4.3 mm tunnel, bear on the local load land with
  no servo collision, and leave only its shank in the Ø2.2 mm pass-through.
- Verify the open Ø4.3 mm insertion/driver path remains usable through the
  Ø6.0 mm peg and that its 0.85 mm radial wall survives the chosen print
  orientation.
- Check exported solids, mesh watertightness, intended contacts, and clearances.
- Use separate named dimensions for undersized thread-receiving pilots and
  oversized screw pass-through holes. Preserve the Ø2.9 mm receiving pilot;
  use Ø3.4 mm as the provisional mating clearance until coupon-tested. Also
  verify the provisional Ø6.4→Ø3.4 × 1.5 mm countersink and matching
  Ø6.2 mm-head / Ø3.0 mm-shank flat-head screw with the selected hardware.
- Mark actual SG90 spline/output/screw/driver dimensions, torque, direct-socket
  fit, access-wall strength, wear, and real-world balance as unvalidated until measured
  or physically tested.
- Validate the fused body/pivot as one solid and treat integral-web strength and
  print orientation as unvalidated until physically tested.
