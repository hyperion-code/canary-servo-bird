# Current handoff for Eva

## Ian asked for

- Put the servo axis at the geometric center of the circular base and position
  the bird so that same coaxial line crosses the bird at its feet.
- Rigidly key the **body** to the servo drive at that foot/base-center axis.
- Keep the **wing** as a separate free-floating shoulder part. Retain it axially
  with a screw/washer feature that leaves deliberate running clearance; do not
  key, clamp, or drive the wing with the servo.
- Keep the visible connection short to reduce servo load and make the form read
  as a bird perched on a stick, not a bird on a long stalk.
- Run the short stick front-to-back on the rotation axis, so its end is circular
  in the front view where the bird is visible; do not use a horizontal bar.
- Keep the wing screw-retained; use a non-radially-symmetric drive adapter so
  torque is geometric and the adapter cannot be inserted in multiple rotations.
- Use slightly undersized receiving/thread pilots and slightly oversized
  pass-through holes; the current pivot concept uses Ø2.9 and Ø3.4 mm.
- Add two drywall-screw keyholes and two command-strip placement guides to the
  removable bottom plate.
- Package an SG90, Teensy 4.0, DFRobot SEN0678, header-wire routing, separate
  regulated servo-power wiring, and a flush side USB-C adapter in the circular
  enclosure.
- Include an inspectable visualization with every 3D-model change.
- Integrate verified checkpoints directly to `main`, without draft PRs, and
  push frequently so both lanes stay synchronized.

## What is changing now

- The first horizontal-perch/rigid-wing render is superseded. A corrected
  assembled/motion/section/exploded set is being generated with the body driven,
  the wing gravity-referenced and free, an end-on circular stick, and the motor
  axis exactly at base center.
- The removable bottom now has two Ø8-entry/4.2-neck keyholes and two shallow
  18 × 46 mm command-strip guides, all clear of its four enclosure fasteners.
- The enclosure sensor envelope now uses the official 32 × 22 × 1.6 mm SEN0678
  PCB outline; populated height and connector/cable exit remain unmeasured.
- The public GitHub Pages gallery is enabled from `main:/docs`; it shows
  canonical, Ian-lane, and Eva-lane images and refresh from `main` about every
  90 seconds.
- Still provisional: actual SG90 horn/spline and torque, bird-to-carrier
  attachment, stops, print fits, wall hardware, command-strip SKU, USB adapter,
  servo power hardware, and physical testing.
