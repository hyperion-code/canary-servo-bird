# Live collaboration status

Last updated: **2026-12-19 12:53 CST**

## Git state

- Shared branch: `main`
- Exact base: `0eaee4c15a5840f6092e4648e2f342d13fd76921`
- Remote: `hyperion-code/canary-servo-bird`
- Ordinary checkpoints are integrated directly after verification; draft PRs
  are not part of the requested workflow.
- The archived release remains traceable in Git history. Do not rewrite or
  delete it when adding concepts to `main`.

## Active objective

The initial servo/enclosure concept is published. The active revision is to:

1. rotate the whole bird about a hidden axis located at its feet/perch rather
   than about its body or shoulder center;
2. make the foot-to-pivot connection substantially shorter than the supplied
   long-stalk reference to reduce servo load;
3. add a compact horizontal perch so the form reads as a bird perched on a
   stick; and
4. retain the screw-retained geometry and enclosure/electronics constraints
   already documented, unless the new kinematics require an explicit revision.

## Verified inputs

- The complete supplied archive is committed, including the original transcript,
  CadQuery sources, STEP/STL/3MF files, render, animation, and validation logs.
- Existing shaft / bore: 7.0 / 7.6 mm.
- Existing key / slot: 4.6 / 5.4 mm.
- The old joint intentionally has zero pull-out obstruction at its 180-degree
  insertion angle; the failure is inherent to the bayonet design.
- The user-specified Ø2.9 mm axial feature is now treated as the receiving
  thread pilot. Mating pass-through holes must be slightly oversized; Ø3.4 mm
  is the provisional M3-scale clearance value. Exact screw/head geometry and
  printed fit remain unvalidated.
- `STCC4` is confirmed as Sensirion's bare 4.0 × 3.0 × 1.17 mm LGA sensor,
  not SCD4x. The actual solderless carrier is now identified as DFRobot Gravity
  STCC4 `SEN0678`, with an official 32 × 22 mm PCB. Populated height,
  connector/cable exit, and mounting details remain to be measured. See
  [`Component-dimensions.md`](Component-dimensions.md).
- The imported working prototype uses Teensy pins 18/19 for I2C and pin 23 for
  SG90 signal. The SG90 needs a separate regulated 4.8–5 V supply with common
  ground; that power-distribution volume is missing from the current enclosure
  render and must be added in the next packaging revision.

## Provisional interpretation for the first render

- Preserve the original round shaft as the bearing surface.
- Use a separate screw-retained rear drive cup/retainer with a centered 2.9 mm
  hole and a visibly provisional counterbore.
- Use a single-orientation D/chamfered drive pocket and matching adapter so servo
  torque is carried by geometry rather than screw friction.
- Give the adapter a positive stop with a 0.8–1.0 mm illustrated no-contact gap
  to the wing-retaining feature. This clearance is provisional and exists to
  communicate the intended no-preload behavior.
- Keep the SG90 output axis coaxial with the wing pivot for the first concept.
- Treat enclosure diameter, wall thickness, screw sizes, PCB retention, exact
  STCC4 module, and USB adapter dimensions as unmeasured placeholders.
- Fastener-hole rule: undersize thread-forming/receiving pilots and oversize
  pass-through clearances. The enclosure already illustrates this with Ø2.8 mm
  top-boss pilots and Ø3.4 mm bottom clearance holes. The next pivot export must
  separate the Ø2.9 mm wing pilot from an oversized retainer clearance bore.
- The next bottom-plate revision adds two provisional keyhole-style drywall
  screw slots plus shallow placement outlines for two adhesive command strips,
  clear of the four enclosure screws.

## Coordination notes

- Ian requested frequent pushes so Eva and her agents can inspect work in
  parallel.
- Ian requested direct verified integration to `main`, without draft PRs.
- The auto-updating public gallery at
  <https://hyperion-code.github.io/canary-servo-bird/> collects visualization
  images from canonical outputs and both named lanes after every `main` push.
  An open gallery polls the deployed commit and reloads when it changes.
- Named handoff notes live in [`collaboration/ian/`](../collaboration/ian/) and
  [`collaboration/eva/`](../collaboration/eva/). Canonical project artifacts
  stay in their existing source, output, and context folders.
- Ian's imported Teensy/STCC4/SG90 package, its original ZIP, and its exact
  extracted files are preserved under
  [`collaboration/ian/`](../collaboration/ian/). The absorbed project summary is
  [`Firmware-handoff.md`](Firmware-handoff.md).
- The existing local Codex project `birdie` was an empty Git repository. It now
  tracks this GitHub repository and has `codex/servo-concept-v1` checked out at
  `C:\Users\314fo\OneDrive\Documents\ChatGPT\birdie`.
- Planned new source files: `work/servo_concept.py` and
  `work/render_servo_concept.py`.
- A pivot-only draft is being validated in `work/servo_pivot_concept.py`; it is
  now reproducibly exporting valid single solids, watertight STLs, STEP, an
  annotated render, and a validation report. It is a local bearing proxy, not
  yet integrated into the full bird. Initial checkpoint: `5718940`. The QA
  revision adds a 1.0 mm D-key from shaft to cup so torque is geometric, plus a
  short split-finger adapter with provisional ±2° / ±0.25 mm compliance intent.
  All solids and STLs validate, but flexure stress/fatigue and physical fit are
  still explicitly unvalidated.
- The corrected `work/enclosure_concept.py` is published; do not use its earlier
  uncommitted outputs. The current version uses Teensy 4.0 at
  35.56 × 17.78 × 1.57 mm, the full 30.3 mm SG90 envelope, a 20 mm Dupont
  keepout, Ø22 rotating-cup clearance, 1.2 mm counterbore roof, boss webs, a real
  USB opening/cradle, and hidden central bird retention with three load pads.
  Fourteen unintended overlap checks are zero. The 0.2/0.3 mm SG90 envelope
  gaps remain illustrative, not recommended manufacturing clearances. Published
  checkpoint: `7a49c6b`.
- `work/integrated_concept.py` now combines the actual archived bird with the
  revised pivot and enclosure meshes in exploded and side-cutaway views. It
  communicates assembly and clearance intent but explicitly makes no new
  integrated collision or physical-fit claim.
- The temporary environment has conflicting VTK distributions from CadQuery and
  PyVista. Concept scripts must export geometry with CadQuery and render via
  `trimesh` + Matplotlib/Pillow without importing PyVista/VTK in the same process.
- Planned concept outputs: `outputs/concepts/`.
- Do not rewrite the archived `work/pivot.py` or released files during the
  concept pass.
- Before editing a planned path, check the remote branch and this file for
  parallel changes. Prefer new files and small commits over rebasing shared
  history.

## Next checkpoint

Publish a first geometry-derived foot/perch-axis render and kinematic section,
including a short-lever comparison to the supplied reference. Update the sensor
envelope from the old 30 × 22 mm placeholder to the identified 32 × 22 mm
SEN0678 PCB, reserve external-servo-power wiring volume, then collect review,
identify the exact USB adapter, measure populated heights/connector exits and
the actual SG90/horn, and plan a physical fit test.
