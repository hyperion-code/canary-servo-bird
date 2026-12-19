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
- Make the archived body geometry, hidden integral web, pivot rod/shaft, nub,
  and feet one continuous printable driven solid; do not create a detachable
  body-to-carrier attachment.
- Keep the **wing** as a separate free-floating shoulder part. Retain it axially
  with a screw/washer feature that leaves deliberate running clearance; do not
  key, clamp, or drive the wing with the servo.
- Keep the visible connection short to reduce servo load and make the form read
  as a bird perched on a stick, not a bird on a long stalk.
- Make the circular enclosure a little smaller by repacking its internals while
  preserving practical component and wire clearances.
- Make the visible free-wing face slightly larger without scaling its pivot
  hardware, and keep the foot pivot out of the wing's full swept volume.
- Make the perch an almost end-on circular nub running front-to-back on the
  rotation axis, with two small same-plane circular toe/claw arcs wrapped
  concentrically around it. Its end must be circular in the bird-facing view;
  do not use a long stalk, horizontal bar, full axial collars, or straight tabs.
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
- Ian clarified that the bird body and pivot rod are one continuous piece that
  connects to the servo through the body-drive stack. The active CAD work now
  fuses the archived body, hidden web, shaft, nub, and toe arcs into one
  printable driven solid while preserving the separate free wing. The new
  geometry-derived continuity view is `foot-pivot-integral-body.png`.
- The active foot feature is a provisional Ø5.0 × 1.0 mm almost end-on circular
  nub plus two same-plane Ø8.0 OD / Ø5.4 ID × 1.0 mm toe arcs. The visible plane
  spans `z=17.15–18.15 mm`, 0.537 mm ahead of the enlarged wing's true front.
  A hidden 6 mm-wide diagonal integral web continues from the centered shaft
  into the lower body as the same solid; it does not cross the free shoulder
  bearing.
- Ian asked for the pivot a little closer to the bird body and for the feet to
  be rendered explicitly. The active local foot point is now `(-1, -42.9)`, a
  0.10 mm move toward the lower body from `(-1, -43)`. A dedicated true-scale
  before/after, front, and oblique body-context feet render is published. The
  coordinated foot/wing/enclosure checks pass.
- The archived bird remains at its approximately 80 mm scale and may overhang
  the base. The enclosure is now repacked to Ø105 × 40 mm; the bird is
  translated only. The active foot mapping moves local `(-1, -42.9)` to
  base center and intentionally overhangs the disk by 30.37 mm.
- The Ø105 package retains the full 20 mm Dupont keepout and separate
  20 × 14 × 10 mm servo-power keepout. Minimum modeled inner-wall margins are
  3.00 mm at the bosses, 3.29 mm at Teensy/wires, and 3.32 mm at SEN0678. All
  checked unintended overlaps are zero; top/bottom STLs are watertight single
  bodies and STEP re-import has 21 valid solids.
- The larger free-wing checkpoint uniformly expands the complete visible
  outline by 8% about its unchanged shoulder center (+16.64% planar face area)
  while leaving the Ø7 shaft, Ø19.1 boss, 4.8 mm face thickness, and bearing
  interface unchanged. It uses no notch, relief, or forced wing angle.
- The earlier `(-1, -28.5)` point and Ø110 foot-pivot proxy are superseded. The
  active `(-1, -42.9)` foot axis, Ø105 base proxy, short nub/toes, and larger
  free wing are integrated. A fail-closed 61-pose exact BRep sweep from −15°
  through +15° reports 0.000000 mm³ maximum overlap, 0.559 mm foot-drive
  minimum clearance, and 0.550 mm visible-nub/toe minimum clearance.
- The removable bottom now has two Ø8-entry/4.2-neck keyholes and two shallow
  18 × 46 mm command-strip guides, all clear of its four enclosure fasteners.
- The enclosure sensor envelope now uses the official 32 × 22 × 1.6 mm SEN0678
  PCB outline; populated height and connector/cable exit remain unmeasured.
- The public GitHub Pages gallery is enabled from `main:/docs`; it shows
  canonical, Ian-lane, and Eva-lane images and refresh from `main` about every
  90 seconds.
- The live gallery now omits the superseded `pivot-*` and `integrated-*`
  rigid-wing/horizontal-perch renders; those remain recoverable in Git history.
- Still provisional: actual SG90 horn/spline and torque, integral-web strength
  and print orientation, stops, print fits, wall hardware, command-strip SKU,
  USB adapter, servo power hardware, and physical testing.
