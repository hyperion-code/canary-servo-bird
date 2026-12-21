# Current servo and enclosure redesign brief

This brief began with the user's request after the archived two-piece moving-wing
release. The later foot-axis correction below is the active motion direction;
the original coupled interpretation remains here as design history.

## Active foot-axis correction

- Keep the archived bird at its approximately 80 mm scale; it may overhang the
  enclosure.
- Put the servo/body rotation axis at the geometric center of the Ø105 mm
  circular base and through the bird's active local foot point `(-1, -42.6)`.
  This moves the pivot 0.30 mm closer to the lower body than the prior
  `(-1, -42.9)` checkpoint without relaxing the wing-clearance rule.
- Rigidly drive the **body** at that foot axis.
- Make the archived body geometry, hidden integral web, pivot rod/shaft, and
  short hollow peg one continuous printable driven solid. Do not introduce a
  detachable body-to-carrier attachment.
- Keep the **wing** separate and free on the rebuilt round shoulder bearing at
  the original shoulder axis,
  retained axially with deliberate no-clamp running clearance.
- Enlarge the complete visible wing outline uniformly by 8% about the unchanged
  shoulder center without scaling its shaft, boss, or bearing hardware.
- Use a plain, flat Ø6.0 × 1.2 mm hollow peg on the rotation axis from `z=0.6`
  to `z=1.8`, with an open Ø4.3 mm screw-head/driver tunnel and 0.85 mm radial
  wall. Carry
  body torque through the hidden integral web between the centered shaft and
  lower body. The former long stem, toe arcs, decorative nub, button,
  counterbore, and pick notch are superseded.
- Keep the peg axially short and prove that the complete integral
  body-drive solid does not touch the enlarged free wing anywhere in the
  modeled travel.

See [`Foot-pivot-revision.md`](Foot-pivot-revision.md) for the corrected
kinematics, current provisional dimensions, renders, and checks.

## Active retention and direct-drive interpretation

1. The current wing can fall out when the bayonet key aligns with its insertion
   slot. Remove that failure mode.
2. Remove the active wing key, lug, and body keyway completely. Use a circular
   Ø7 mm shaft in a circular Ø7.6 mm bore, with a blind Ø2.9 mm
   thread-engaging center pilot in the receiving wing. Retain it with a
   separate Ø14 × 2.4 mm circular part having a distinct Ø3.4 mm
   pass-through, provisional Ø6.4→Ø3.4 × 1.5 mm countersink, and
   provisional Ø6.2 mm-head / Ø3.0 mm-shank flat-head screw envelope.
   The retainer bottoms on the extended shaft while preserving a 0.55 mm body
   gap; it must not clamp the free bearing or transmit servo torque.
3. Remove the separate cup, plastic adapter, horn proxy, and bearing block. Run
   the integral Ø7 mm body shaft directly in a reinforced Ø7.6 mm bore in the
   enclosure top, with a 0.20 mm root-flange running gap.
4. Couple the body directly to a provisional 20-tooth Ø4.8/Ø4.2 mm SG90 spline
   envelope with 0.12 mm nominal profile clearance. The spline socket, actual
   screw, and fit remain provisional until the selected SG90 is measured.
5. Insert the included short servo screw from the bird/front side through the
   Ø4.3 mm straight tunnel. Its provisional Ø4.0 mm head must bear at
   `z=-2.60` on the 0.80 mm printed land immediately above the spline; only the
   Ø2.0 mm shank passes through the distinct Ø2.2 mm body clearance bore and
   threads into the servo output. Preserve the modeled 0.30 mm tip clearance.
6. Leave the Ø4.3 mm front head/driver tunnel open through the short peg. Do not
   add a separate cap, locating counterbore, interference plug, toe arc, or decorative
   top feature. The generated 61-pose sweep must preserve at least 0.50 mm
   clearance; the current exact BRep minimum is 10.028 mm and complete-body
   overlap is zero. A zero AABB screening value is inconclusive, not contact.
7. Keep the direct drive/support path mechanically independent of the circular
   free-wing retainer so a slightly tilted wing still receives no axial load or
   servo torque.

## Circular enclosure

- Mount the completed bird mechanism to a flat Ø105 mm visible face whose only
  opening is the centered Ø7.6 mm drive/support bore.
- Keep the Ø14 mm reinforcement buried beneath the visible face and preserve
  the 0.20 mm moving-flange gap. Do not restore the former raised pads,
  rear-face recess, or top-face vent slots.
- Route provisional SEN0678 airflow through three concealed 2.2 × 8 mm
  perimeter-wall slots. Keep the USB-C opening on the enclosure side.
- Mount the mechanism and electronics to the top half.
- Make the bottom a circular insert seated in a recess in the top half, retained
  by four recessed screw holes arranged around the enclosure.
- Holes intended to receive screw threads are modestly undersized; holes that
  only pass a screw are modestly oversized. These offsets are provisional until
  the actual screws, plastic, print orientation, and printer are tested.

## Electronics and wiring

- SG90 servo.
- Teensy 4.0.
- DFRobot Gravity STCC4 CO2 Sensor, SKU `SEN0678`; its PCB is 32 × 22 mm, while
  populated height, connector/cable exit, and clamp locations still require
  measurement.
- Short USB micro-to-USB-C adapter, with the USB-C end glued flush to the side.
- Use traditional header/Dupont wires rather than soldered interconnects.
- Reserve reasonable space below the Teensy for connector bodies, wire exit,
  and bend radius.
- The Teensy mounting method is open for design exploration.

## Wall mounting

- Add two keyhole-style screw slots to the removable bottom plate for a
  drywall-screw mounting option.
- Add shallow guide outlines for two adhesive command strips as an alternative.
  Keep the adhesive faces essentially flat and keep both mounting systems clear
  of the four enclosure screws.
- Keyhole and strip dimensions are provisional until the actual drywall screw
  heads and command-strip SKU are measured.

## Required design communication

Every 3D-model change must include a visualization. Initial work should show
quick concept renders before detailed CAD is treated as final. Any dimensions
not supplied above or present in the archived model must be labeled provisional.
