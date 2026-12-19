# Live collaboration status

Last updated: **2026-12-19 12:47 CST**

## Git state

- Working branch: `codex/servo-concept-v1`
- Exact base: `0eaee4c15a5840f6092e4648e2f342d13fd76921`
- Remote: `hyperion-code/canary-servo-bird`
- Draft review: [PR #1](https://github.com/hyperion-code/canary-servo-bird/pull/1)
- The archived release on `main` is the immutable reference for this concept
  pass. New CAD and renders belong on this branch until reviewed.

## Active objective

Create quick, geometry-derived concept renders for:

1. a screw-retained coaxial wing pivot that cannot release at a rotation angle;
2. a separate, one-orientation press-fit servo adapter;
3. an SG90 mounted coaxially behind the wing pivot;
4. a circular top/bottom enclosure with bird support, electronics volume,
   header-wire clearance, sensor ventilation, and a flush USB-C side opening.

## Verified inputs

- The complete supplied archive is committed, including the original transcript,
  CadQuery sources, STEP/STL/3MF files, render, animation, and validation logs.
- Existing shaft / bore: 7.0 / 7.6 mm.
- Existing key / slot: 4.6 / 5.4 mm.
- The old joint intentionally has zero pull-out obstruction at its 180-degree
  insertion angle; the failure is inherent to the bayonet design.
- The user-specified axial hole is 2.9 mm. Fastener and counterbore dimensions
  are not yet specified.
- `STCC4` is confirmed as Sensirion's bare 4.0 × 3.0 × 1.17 mm LGA sensor,
  not SCD4x. Bare STCC4 requires reflow mounting, so the no-solder/header-wire
  requirement implies an unidentified carrier or evaluation board. See
  [`Component-dimensions.md`](Component-dimensions.md); do not size a final
  sensor mount to a guessed breakout.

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

## Coordination notes

- Ian requested frequent pushes so Eva and her agents can inspect work in
  parallel.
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

Collect review on the concept renders, identify the exact STCC4 carrier and USB
adapter, measure the actual SG90/horn and header direction, then convert the
approved concept into production-oriented full-bird CAD and a physical fit test.
