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
  visible feet one continuous printable driven solid. Do not introduce a
  detachable body-to-carrier attachment.
- Keep the **wing** separate and free on the rebuilt round shoulder bearing at
  the original shoulder axis,
  retained axially with deliberate no-clamp running clearance.
- Enlarge the complete visible wing outline uniformly by 8% about the unchanged
  shoulder center without scaling its shaft, boss, or bearing hardware.
- Make the visible perch an almost end-on circular nub on the rotation axis,
  with two small same-plane circular toe/claw arcs around it. Carry body torque
  through the hidden integral web between the centered shaft and lower body.
  The active elegant geometry uses a Ø5.0 mm stem, Ø7.6/Ø4.8 mm toe arcs,
  a Ø10.5 mm hub, a 5.0→6.4 mm tapered web, and a Ø10.5 mm root flange.
  A horizontal bar, long stalk, full axial collars, or straight tabs are not
  the requested geometry.
- Keep the nub/pivot axially short and prove that the complete integral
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
5. Preload the included short servo screw through the larger rear spline socket,
   seat the body on the SG90, and tighten it through the Ø3.2 mm front driver
   bore. The body has a distinct Ø2.2 mm screw pass-through; the screw threads
   only into the servo output.
6. Close the front access with a separate removable white button whose
   Ø3.35 × 0.25 mm face sits at `z=17.15`, exactly 1.00 mm behind the
   surrounding yellow foot/nub face at `z=18.15`. Locate it in a provisional
   Ø3.50 mm counterbore with 0.075 mm radial clearance and retain it with a
   Ø3.30 × 0.75 mm interference plug in the Ø3.2 mm driver bore. The remaining
   seat wall is 0.75 mm. A tiny edge pick notch provides removal access. It
   visually covers the recessed screw without contacting or preloading its
   head; fit and removal remain coupon-dependent.
7. Keep the direct drive/support path mechanically independent of the circular
   free-wing retainer so a slightly tilted wing still receives no axial load or
   servo torque.

## Circular enclosure

- Mount the completed bird mechanism to the top half of a circular base.
- Recess the hidden excess bird/pivot features into the top while supporting the
  front of the bird well enough that it cannot touch or rub the base.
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
