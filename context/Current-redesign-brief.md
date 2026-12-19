# Current servo and enclosure redesign brief

This brief records the user's current request after the archived two-piece
moving-wing release. It is the active design direction; the older transcript and
project notes remain historical context.

## Wing pivot and servo coupling

1. The current wing can fall out when the bayonet key aligns with its insertion
   slot. Remove that failure mode.
2. Replace the key with a part of the same general axial form, revolved about the
   pivot axis, with a 2.9 mm center hole and a counterbore on the key side.
3. Provide enough surrounding geometry for a non-radially-symmetric pocket that
   accepts a separate plastic adapter connected to an SG90 servo horn.
4. Intended assembly sequence:
   - screw the wing/pivot into place;
   - screw the servo horn to the SG90;
   - screw the horn to the separate plastic adapter;
   - press-fit the one-orientation adapter into the bird-side drive pocket.
5. The adapter must bottom out before the wing-retaining feature so it does not
   add axial load or friction, including when the wing is slightly tilted.

## Circular enclosure

- Mount the completed bird mechanism to the top half of a circular base.
- Recess the hidden excess bird/pivot features into the top while supporting the
  front of the bird well enough that it cannot touch or rub the base.
- Mount the mechanism and electronics to the top half.
- Make the bottom a circular insert seated in a recess in the top half, retained
  by four recessed screw holes arranged around the enclosure.

## Electronics and wiring

- SG90 servo.
- Teensy 4.0.
- `STCC4` CO2 sensor; the exact module or breakout remains to be identified.
- Short USB micro-to-USB-C adapter, with the USB-C end glued flush to the side.
- Use traditional header/Dupont wires rather than soldered interconnects.
- Reserve reasonable space below the Teensy for connector bodies, wire exit,
  and bend radius.
- The Teensy mounting method is open for design exploration.

## Required design communication

Every 3D-model change must include a visualization. Initial work should show
quick concept renders before detailed CAD is treated as final. Any dimensions
not supplied above or present in the archived model must be labeled provisional.
