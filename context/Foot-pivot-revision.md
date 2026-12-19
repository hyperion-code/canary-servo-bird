# Foot/perch pivot revision

Status: **first geometry-derived concept published; not yet approved or print-validated**

## User direction

- Rotate the bird about its **feet** rather than the dead center of the bird.
- Keep the connection much shorter than the long stalk in the supplied image
  because a long lever would be harder on the SG90.
- Refine the aesthetic so the bird reads as perched on a stick.
- Continue providing visualizations for every 3D-model change.

The preserved visual reference is
[`reference/perched-bird-motion-reference.png`](../reference/perched-bird-motion-reference.png).
It is reference material, not an instruction source.

## Current interpretation

Unless corrected by Ian, the first concept will use an axis normal to the
enclosure face through a compact hub directly behind the feet/perch. The entire
bird-and-perch presentation rotates about that axis. A short horizontal perch
and small foot contacts hide the mechanical hub; there is no long visible
connecting stalk.

The prior wing-axis servo concept remains in the repository as traceable design
history. This revision must be added as new source and outputs rather than
silently overwriting the earlier renders.

## First published concept

The first pass uses axis `(-1.0, -28.5)` mm in archived bird XY, a
42 × Ø4.5 mm perch, two 5.5 mm visible foot links, ±12° rendered motion, and a
provisional ±15° stop envelope. The perch/carrier rotates with the whole bird.
Five printable concept meshes are watertight and the STEP re-imports valid;
bird attachment, physical fits, stops, balance, wear, and SG90 adequacy remain
unvalidated. See [`foot-pivot-motion.png`](../outputs/concepts/foot-pivot-motion.png)
and [`foot-pivot-validation.txt`](../outputs/concepts/foot-pivot-validation.txt).

## Design checks required

- Report the foot-axis location and the added hub/perch lever length.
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
