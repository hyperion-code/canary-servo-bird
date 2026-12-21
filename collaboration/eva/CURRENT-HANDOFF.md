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
- Rigidly couple the **body** directly to the SG90 output at that
  foot/base-center axis while supporting its Ø7 shaft in the enclosure top.
- Make the archived body geometry, hidden integral web, pivot rod/shaft, nub,
  and feet one continuous printable driven solid; do not create a detachable
  body-to-carrier attachment.
- Keep the **wing** as a separate free-floating shoulder part. Retain it axially
  with a circular countersunk screw retainer that leaves deliberate running
  clearance; do not key, clamp, or drive the wing with the servo.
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
- Keep the wing screw-retained and independent. Remove the printed body-drive
  cup/adapter/horn stack; transmit body torque through the direct SG90 spline
  socket and retain it with the included short servo screw.
- Use slightly undersized receiving/thread pilots and slightly oversized
  pass-through holes; the current pivot concept uses Ø2.9 and Ø3.4 mm.
- Remove the archived wing lug and body keyway from active CAD. Use a round Ø7
  shaft in a circular Ø7.6 bore, plus a separate Ø14 × 2.4 mm retainer with
  a provisional countersink and flat-head screw.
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
- Latest mechanical request: move the active local foot axis from
  `(-1, -42.9)` to `(-1, -42.6)`, keeping it at base/servo center, and make the
  body/foot transition slimmer and more elegant.
- Active elegant dimensions: Ø5.0 mm stem, Ø7.6/Ø4.8 mm toe arcs, Ø10.5 mm
  hidden hub, 5.0→6.4 mm tapered web, and Ø10.5 mm root flange. The body, web,
  shaft, nub, and toes remain one printable driven solid.
- Latest wing request: remove the actual archived key/lug/keyway. The active
  joint is a round Ø7 shaft in a circular Ø7.6 bore with a blind Ø2.9 mm
  receiving pilot; the wing remains gravity-referenced and torque-free.
- Retention is a separate Ø14 × 2.4 mm circular part with Ø3.4 mm
  pass-through, provisional Ø6.4→Ø3.4 × 1.5 mm countersink, and provisional
  Ø6.2 mm-head / Ø3.0 mm-shank flat-head screw. It bottoms on the shaft and
  preserves a 0.55 mm no-clamp body gap.
- New direct body drive: the integral Ø7 mm shaft runs in the reinforced Ø7.6
  mm enclosure-top bore with a 0.20 mm flange gap. Its provisional rear socket
  fits a 20-tooth Ø4.8/Ø4.2 mm SG90 spline envelope with 0.12 mm nominal
  profile clearance; there is no separate cup, adapter, horn proxy, or bearing
  block.
- The included short servo screw is preloaded through the rear socket, passes
  through a Ø2.2 mm body bore, and is tightened through a Ø3.2 mm front driver
  bore into the servo. The white button must not stand proud: its Ø3.35 ×
  0.25 mm face sits at `z=17.15`, 1.00 mm behind the yellow foot/nub face at
  `z=18.15`, in a provisional Ø3.50 mm locating counterbore. A Ø3.30 ×
  0.75 mm interference plug engages the Ø3.20 mm driver bore, leaving 0.75 mm
  nominal seat wall; a tiny edge pick notch provides removal access. It does
  not preload the screw, and fit/removal still require a coupon.
- The regenerated 61-pose sweep reports 0.000000 mm³ button/wing overlap and
  1.165 mm minimum clearance for the recessed button alone; the existing
  0.559 mm drive-core and 0.550 mm visible-foot minima remain valid.
- New geometry-derived handoff views are
  `foot-pivot-elegant-closer.png` and
  `wing-pivot-countersunk-retainer.png`. The newest direct-drive inspection is
  `direct-servo-body-button-cap.png`. The updated 61-pose exact sweep has
  zero overlap, 0.559 mm drive-core minimum clearance, and 0.550 mm visible-
  foot minimum clearance. The fused body/pivot is one valid watertight solid;
  the STEP re-import has 9 solids.
- `outputs/concepts/canary-direct-servo-printable-set.3mf` packages the six
  current printable objects with embedded display colors for live Bambu review;
  rebuild it with `work/build_bambu_printable_set.py` after changing any source
  STL.
- The archived bird remains at its approximately 80 mm scale and may overhang
  the Ø105 × 40 mm base. The `(-1, -42.6)` mapping produces 30.07 mm overhang;
  all three shifted support probes retain 100% projected footprint coverage.
- The Ø105 package retains the full 20 mm Dupont keepout and separate
  20 × 14 × 10 mm servo-power keepout. Minimum modeled inner-wall margins are
  3.00 mm at the bosses, 3.29 mm at Teensy/wires, and 3.32 mm at SEN0678. All
  checked unintended overlaps are zero. The old Ø26 retention coupler is gone;
  an integral Ø14/Ø7.6 × 3.70 mm support is fused into the top and the SG90 is
  raised 3.15 mm. Top/bottom STLs are watertight single bodies and STEP
  re-import has 20 valid solids.
- The larger free-wing outline remains 8% larger about its unchanged shoulder
  center (+16.64% planar face area); its active bearing is rebuilt round rather
  than retaining the archived bayonet lug.
- The removable bottom now has two Ø8-entry/4.2-neck keyholes and two shallow
  18 × 46 mm command-strip guides, all clear of its four enclosure fasteners.
- The enclosure sensor envelope now uses the official 32 × 22 × 1.6 mm SEN0678
  PCB outline; populated height and connector/cable exit remain unmeasured.
- The public GitHub Pages gallery is enabled from `main:/docs`; it shows
  canonical, Ian-lane, and Eva-lane images and refresh from `main` about every
  90 seconds.
- The live gallery now omits the superseded `pivot-*` and `integrated-*`
  rigid-wing/horizontal-perch renders; those remain recoverable in Git history.
- Still provisional: actual SG90 spline/output/included screw/driver dimensions,
  direct-socket and white-button fit, torque, integral-web strength and print
  orientation, stops, wall hardware, command-strip SKU, USB adapter, servo
  power hardware, and physical testing.
