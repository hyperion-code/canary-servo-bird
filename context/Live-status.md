# Live collaboration status

Last updated: **2026-12-19 14:50 CST**

## Git state

- Shared branch: `main`
- Parent of the active checkpoint: `50f2ed2713182ca186f40748b9dc662c877d18e3`
- Remote: `hyperion-code/canary-servo-bird`
- Verified concept checkpoints are integrated directly to `main`; draft pull
  requests are not part of the requested workflow.
- The archived release remains traceable in Git history. Do not rewrite or
  delete it when adding concepts.

## Current mechanical direction

- Keep the archived bird at its approximately 80 mm scale; it may overhang the
  enclosure.
- Put the SG90/body rotation axis at the exact geometric center of the circular
  base and translate the bird so its corrected true-foot point `(-1.0, -43.0)`
  lands on that same `(0, 0)` axis. The earlier `(-1.0, -28.5)` point was too
  high and lay inside the lower wing envelope.
- Rigidly key the **body** and circular-foot carrier to the servo drive.
- Keep the **wing** separate and gravity-referenced on the original round
  shoulder bearing. Its retainer must leave axial running clearance and must
  not key, clamp, or transmit servo torque to the wing.
- The perch is a short circular rod along the rotation axis, not a horizontal
  bar. Two small circular foot collars/claws wrap concentrically around it;
  straight foot tabs are superseded.
- Keep receiving/thread pilots slightly undersized and mating screw
  pass-throughs slightly oversized. The current provisional pivot pair is
  Ø2.9 / Ø3.4 mm.

## Superseded published foot-axis checkpoint

The following values describe commit `16a6bbd` and are being replaced by the
true-foot/larger-wing pass. They remain listed only so parallel agents do not
mistake those files for the active geometry.

- Generator: `work/foot_pivot_concept.py`
- Renders: assembled, three-position motion, dual axial section, and exploded
  views under `outputs/concepts/`.
- Rod: provisional Ø5.0 × 8.0 mm, front-to-back on the exact motor axis.
- Feet: two provisional Ø9.2 OD / Ø5.2 ID × 2.0 mm annular collars with
  2.0 mm clear axial separation.
- Modeled base proxy: Ø110 mm; the bird is intentionally not scaled to fit it.
- Seven referenced centerlines report 0.000 mm offset.
- At body angles −12°, 0°, and +12°, shoulder-center error and body/wing
  intersection are both zero. The wing absolute angle remains 0°.
- The free-wing retainer has a provisional 0.55 mm no-clamp axial gap and no
  D-key at the shoulder.
- Six printable STLs are valid single watertight bodies; STEP re-import is
  valid with 12 solids.
- Still unvalidated: body-to-carrier attachment, real screw fit, stops, SG90
  torque/current, wear, balance, fatigue, and physical print fit.

## Compact enclosure checkpoint

- Published outer envelope is now Ø105 × 40 mm with the drive axis at `(0, 0)`.
  The 5 mm reduction comes from moving the Teensy/wire envelope inward,
  repacking the four bosses on an Ø85 mm pitch circle, and shifting the
  command-strip guides—not from shrinking component or cable keepouts.
- Minimum modeled inner-wall margins are 3.00 mm at the bosses, 3.29 mm at the
  Teensy/wire envelope, and 3.32 mm at SEN0678. With the corrected true-foot
  mapping, the unchanged bird intentionally overhangs the disk by 30.47 mm.
- The three top support pads were repositioned to follow the translated body;
  each probe has 100% projected archived-body footprint coverage in the digital
  check.
- Packaging retains the full 20 mm Teensy/Dupont wire keepout and adds a
  separate 20 × 14 × 10 mm servo-power keepout.
- The DFRobot Gravity STCC4 carrier is `SEN0678`; its official PCB outline is
  32 × 22 × 1.6 mm. Populated height and connector/cable exit still need
  measurement.
- The removable bottom retains four enclosure fasteners, two provisional
  drywall-screw keyholes, and two 18 × 46 mm command-strip placement outlines.
- The USB adapter geometry, exact SG90 horn/spline, screw hardware, printed
  fits, and physical component clearances remain provisional.
- All checked unintended placeholder overlaps are zero. Top and bottom STLs are
  watertight single bodies, and STEP re-import is valid with 21 solids.

## Electronics and firmware context

- Imported firmware uses Teensy pins 18/19 for I2C and pin 23 for SG90 signal.
- The SG90 requires a separate regulated 4.8–5 V supply with common ground; do
  not power it from a Teensy GPIO or the 3.3 V rail.
- Wiring uses removable header/Dupont leads, so routing and bend volume below
  the Teensy is a hard packaging requirement.
- The original handoff ZIP and exact extracted files are preserved under
  `collaboration/ian/`; the absorbed summary is `context/Firmware-handoff.md`.

## Collaboration

- Ian requested frequent, small pushes so Eva and her agents can inspect and
  merge current work.
- `collaboration/eva/CURRENT-HANDOFF.md` is updated with short high-level task
  and active-work bullets for each checkpoint.
- The public gallery is
  <https://hyperion-code.github.io/canary-servo-bird/>. It reads images from
  canonical outputs and both named collaboration lanes and polls the public
  `main` tree for updates.
- Superseded `outputs/concepts/pivot-*` and `integrated-*` render families are
  excluded from the live gallery so the earlier rigid-wing/horizontal-perch
  interpretation is not presented as current; their files remain in Git and
  their full prior state remains in history.
- Canonical CAD, renders, requirements, and validation stay in `work/`,
  `outputs/`, and `context/`; named lanes carry coordination notes rather than
  duplicate canonical artifacts.
- Concept export uses CadQuery. Rendering uses `trimesh` plus
  Matplotlib/Pillow to avoid conflicting VTK distributions in the temporary
  environment.

## Next checkpoint

Integrate the corrected foot-axis/body-drive/free-wing assembly with the Ø105
enclosure, enlarge the free wing slightly without scaling its pivot hardware,
and shorten/reshape the circular foot feature so a dense motion sweep proves it
cannot contact the wing. Before print approval, measure the real USB adapter, populated
SEN0678 height/cable exit, SG90/horn, selected screws, and power-distribution
hardware, and plan fit/tolerance coupons.
