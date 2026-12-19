# Current handoff for Eva

## Ian asked for

- Develop a Bambu-printable surface texture that reads like directed feather
  grain rather than ordinary random fuzzy skin. First compare several styles on
  1 × 1 inch squares before changing the bird.
- Ian selected wind-combed option D as the closest starting language, rejected
  the literal rachis/herringbone option B, and asked for 36 A/C/D studies: four
  controls, 16 raw mixes, and the same 16 mixes organized as softly curved
  feather layers progressing down the wing rather than converging on one root.
- For direct Bambu inspection, Ian selected C-only, R12, R16, and K16 together
  on cropped copies of the actual wing rather than flat coupons. Keep the
  rounded shoulder plus about 5 mm of straight side and remove the backside
  pivot depth so only the visible wing cap remains.
- Put the servo axis at the geometric center of the circular base and position
  the bird so that same coaxial line crosses the bird at its feet.
- Rigidly key the **body** to the servo drive at that foot/base-center axis.
- Keep the **wing** as a separate free-floating shoulder part. Retain it axially
  with a screw/washer feature that leaves deliberate running clearance; do not
  key, clamp, or drive the wing with the servo.
- Keep the visible connection short to reduce servo load and make the form read
  as a bird perched on a stick, not a bird on a long stalk.
- Make the circular enclosure a little smaller by repacking its internals while
  preserving practical component and wire clearances.
- Make the visible free-wing face slightly larger without scaling its pivot
  hardware, and keep the foot pivot out of the wing's full swept volume.
- Make the perch a short circular rod running front-to-back on the rotation
  axis, with two small circular foot collars/claws wrapped concentrically around
  it. Its end must be circular in the bird-facing view; do not use a horizontal
  bar or straight foot tabs.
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

- Four provisional 25.4 × 25.4 mm modeled-relief coupons are ready for style
  selection: swept micro-barbs, rachis/herringbone vanes, overlapping contour
  feathers, and wind-combed flow lines. The bird geometry is unchanged.
- A 36-option follow-up now compares the 16 raw mixes with matched K-series
  down-wing structures on the exact projected silhouette of `work/wing.stl`.
  D supplies fine grain inside each layer, A breaks selected layer edges, and C
  becomes a broad overlap ramp instead of repeating teardrop scales. These are
  visualization-only height fields; no canonical wing mesh has changed.
- C0, R12, R16, and K16 now also exist as four watertight actual-wing shoulder
  samples under `work/wing-texture-bambu-check/`. Each retains Y >= 8.4088 mm
  (the rounded shoulder plus 5 mm of straight side), Z <= 4.08 mm (the visible
  face, rounded edge, and straight wall; no pivot), and is rotated texture-up.
  The four-up 3MF is open in its own Bambu Studio window. These remain
  provisional slicer checks; no physical print or sliced feature-retention
  check has been completed, and `work/wing.stl` is unchanged.
- The local Bambu Studio fuzzy-skin implementation provides random wall-normal
  jitter but no directional parameter and does not texture a flat top face, so
  these first options use explicit watertight surface geometry. Feature scale,
  Bambu slicing, curved-surface mapping, and physical print response remain
  unvalidated.
- The first horizontal-perch/rigid-wing render is superseded. The corrected
  assembled/motion/section/exploded set now has the body driven, the wing
  gravity-referenced and free, and the motor/foot axis exactly at base center.
- The current foot feature is a provisional Ø5.0 × 8.0 mm coaxial rod plus two
  Ø9.2 OD / Ø5.2 ID × 2.0 mm annular foot collars with 2.0 mm clear axial
  separation. Seven center references report 0.000 mm offset; the three motion
  poses report zero shoulder error and zero body/wing intersection.
- The archived bird remains at its approximately 80 mm scale and may overhang
  the base. The enclosure is now repacked to Ø105 × 40 mm; the bird is
  translated only. The corrected true-foot mapping moves local `(-1, -43)` to
  base center and intentionally overhangs the disk by 30.47 mm.
- The Ø105 package retains the full 20 mm Dupont keepout and separate
  20 × 14 × 10 mm servo-power keepout. Minimum modeled inner-wall margins are
  3.00 mm at the bosses, 3.29 mm at Teensy/wires, and 3.32 mm at SEN0678. All
  checked unintended overlaps are zero; top/bottom STLs are watertight single
  bodies and STEP re-import has 21 valid solids.
- Ian next asked for a larger free wing and an even shorter, almost end-on
  circular foot feature that remains clear of the wing throughout travel. The
  earlier `(-1, -28.5)` point was inside the wing envelope, so it is superseded;
  the true-foot `(-1, -43)` axis is the active mapping. Do not treat the current
  Ø110 foot-pivot proxy render as the final integrated base view.
- The removable bottom now has two Ø8-entry/4.2-neck keyholes and two shallow
  18 × 46 mm command-strip guides, all clear of its four enclosure fasteners.
- The enclosure sensor envelope now uses the official 32 × 22 × 1.6 mm SEN0678
  PCB outline; populated height and connector/cable exit remain unmeasured.
- The public GitHub Pages gallery is enabled from `main:/docs`; it shows
  canonical, Ian-lane, and Eva-lane images and refresh from `main` about every
  90 seconds.
- The live gallery now omits the superseded `pivot-*` and `integrated-*`
  rigid-wing/horizontal-perch renders; those remain recoverable in Git history.
- Still provisional: actual SG90 horn/spline and torque, bird-to-carrier
  attachment, stops, print fits, wall hardware, command-strip SKU, USB adapter,
  servo power hardware, and physical testing.
