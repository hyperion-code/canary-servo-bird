# Current servo and enclosure redesign brief

This brief began with the user's request after the archived two-piece moving-wing
release. The later foot-axis correction below is the active motion direction;
the original coupled interpretation remains here as design history.

## Active foot-axis correction

- Keep the archived bird at its approximately 80 mm scale; it may overhang the
  enclosure.
- Put the servo/body rotation axis at the geometric center of the Ø105 mm
  circular base and through the bird's active local foot point `(-1, -42.9)`.
  This moves the pivot 0.10 mm closer to the lower body than the prior
  `(-1, -43)` checkpoint without relaxing the wing-clearance rule.
- Rigidly drive the **body** at that foot axis.
- Make the archived body geometry, hidden integral web, pivot rod/shaft, and
  visible feet one continuous printable driven solid. Do not introduce a
  detachable body-to-carrier attachment.
- Keep the **wing** separate and free on its original round shoulder bearing,
  retained axially with deliberate no-clamp running clearance.
- Enlarge the complete visible wing outline uniformly by 8% about the unchanged
  shoulder center without scaling its shaft, boss, or bearing hardware.
- Make the visible perch an almost end-on circular nub on the rotation axis,
  with two small same-plane circular toe/claw arcs around it. Carry body torque
  through the hidden integral web between the centered shaft and lower body.
  A horizontal bar, long stalk, full axial collars, or straight tabs are not
  the requested geometry.
- Keep the nub/pivot axially short and prove that the complete integral
  body-drive solid does not touch the enlarged free wing anywhere in the
  modeled travel.

See [`Foot-pivot-revision.md`](Foot-pivot-revision.md) for the corrected
kinematics, current provisional dimensions, renders, and checks.

## Original retention/coupling request

1. The current wing can fall out when the bayonet key aligns with its insertion
   slot. Remove that failure mode.
2. Replace the key with a part of the same general axial form, revolved about the
   pivot axis, with a 2.9 mm thread-engaging center pilot in the receiving wing
   and a counterbore on the key side. A mating part that the screw merely passes
   through uses a separate, slightly oversized clearance bore; do not reuse the
   pilot diameter for both functions.
3. Provide enough surrounding geometry for a non-radially-symmetric pocket that
   accepts a separate plastic adapter connected to an SG90 servo horn. In the
   corrected mechanism this drives the body at the foot axis, not the wing.
4. Intended assembly sequence:
   - screw the wing/pivot into place;
   - screw the servo horn to the SG90;
   - screw the horn to the separate plastic adapter;
   - press-fit the one-orientation adapter into the body-side foot-drive pocket.
5. The body-drive adapter and the free-wing retainer remain mechanically
   independent so the adapter cannot add axial load or friction to the wing,
   including when the wing is slightly tilted.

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
