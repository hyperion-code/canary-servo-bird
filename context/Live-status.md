# Live collaboration status

Last updated: **2026-12-20 — flush perch and side vent checkpoint**

## Git state

- Shared branch: `main`
- Parent of this checkpoint: `6daa9237569cb26f11160ff45df90efe541122c8`
- Remote: `hyperion-code/canary-servo-bird`
- Verified concept checkpoints are integrated directly to `main`; draft pull
  requests are not part of the requested workflow.
- The archived release remains traceable in Git history. Do not rewrite or
  delete it when adding concepts.

## Current mechanical direction

- Keep the archived bird at its approximately 80 mm scale; it may overhang the
  enclosure.
- Put the SG90/body rotation axis at the exact geometric center of the circular
  base and translate the bird so its active local foot point `(-1.0, -42.6)`
  lands on that same `(0, 0)` axis. This is 0.30 mm closer to the lower body
  than the prior `(-1.0, -42.9)` checkpoint. The earlier `(-1.0, -28.5)` point
  was too high and lay inside the lower wing envelope.
- The archived **body**, hidden integral web, pivot rod/shaft, and short hollow peg
  are one continuous printable solid geometrically coupled to the servo drive. There is no
  detachable body-to-carrier attachment.
- Keep the **wing** separate and gravity-referenced on the rebuilt round
  bearing at the original shoulder axis. Active geometry removes the archived lug and body keyway:
  it uses a circular Ø7 shaft in a circular Ø7.6 bore. Its retainer must leave
  axial running clearance and must not key, clamp, or transmit servo torque to
  the wing.
- The active exterior feature is a plain, flat Ø6.0 × 1.2 mm hollow peg from
  `z=0.6` to `z=1.8` with an open Ø4.3 mm screw-head/driver tunnel and 0.85 mm
  radial wall.
  The former 16.75 mm stem, toe arcs, decorative nub, front counterbore,
  button, and pick notch are superseded.
- The visible free-wing outline is uniformly 8% larger about its unchanged
  shoulder center (+16.64% face area); its shaft, boss, and bearing hardware are
  not scaled. The short foot pivot must remain outside its complete sweep.
- Keep receiving/thread pilots slightly undersized and mating screw
  pass-throughs slightly oversized. The active wing-retention stack is a blind
  Ø2.9 mm receiving pilot, separate Ø14 × 2.4 mm circular retainer with
  Ø3.4 mm pass-through and provisional Ø6.4→Ø3.4 × 1.5 mm countersink,
  and a provisional Ø6.2 mm-head / Ø3.0 mm-shank flat-head screw. It bottoms
  on the wing shaft while retaining a 0.55 mm no-clamp body gap.
- The old printed cup/adapter/horn/separate-bearing stack is removed. The
  integral Ø7 body shaft runs in the reinforced Ø7.6 enclosure-top bore with a
  0.20 mm root-flange gap and fits directly over a provisional 20-tooth
  Ø4.8/Ø4.2 SG90 spline envelope.
- The included short servo screw loads from the bird/front side. Its provisional
  Ø4.0 mm head passes through the Ø4.3 mm tunnel and bears at `z=-2.60` on a
  0.80 mm printed load land, only 0.90 mm ahead of the spline tip. Its Ø2.0 mm
  shank passes through the Ø2.2 body clearance bore into the servo; modeled
  tip-to-pilot-floor clearance is 0.30 mm. There is no loose cap.

## Short plain-peg / keyless-wing checkpoint

- The foot/pivot remains at local `(-1, -42.6)`, 0.30 mm closer to the lower
  body than the prior `(-1, -42.9)` checkpoint.
- The active free-wing outline is uniformly 8% larger about the unchanged
  shoulder center. Mid-face planar area increases 16.64%; the active pivot is
  rebuilt as an unscaled round Ø7 shaft in a circular Ø7.6 body bore.
- The visible feature is a flat Ø6.0 × 1.2 mm hollow peg with an open Ø4.3 mm
  access bore. Body, hidden web, rear shaft, and peg remain one
  continuous printable driven solid.
- The integral body-drive solid rotates with the servo; the free wing receives
  shoulder translation only and remains at constant absolute angle. No lug,
  keyway, flat, clamp, or torque path remains at the wing. The integral body's
  direct spline socket is the only active servo torque interface.
- The pivot inspection view is
  `wing-pivot-countersunk-retainer.png`: archived keyed geometry versus the
  actual round replacement and an axial section of the Ø2.9/Ø3.4 mm screw
  stack.
- The exact 61-pose sweep from −15° through +15° reports zero drive-core,
  complete-body, and short-peg overlap. The short peg has an exact 10.028 mm
  BRep minimum. Its AABB screen can reach zero where boxes overlap; exact
  geometry proves that is not contact. The fused body/pivot is one valid
  watertight body.
- Actual-joint checks report zero key/pilot/bore refill, zero retainer/body and
  retainer/screw overlap, 0.550 mm retainer/body distance, shaft bottoming, and
  a flush screw-head datum. Physical thread formation and countersink fit remain
  unvalidated.
- The direct-drive inspection sheet is
  `outputs/concepts/direct-servo-short-peg.png`, with a separate axial proof at
  `outputs/concepts/direct-servo-short-peg-section.png` and a magnified
  screw-stack proof at `outputs/concepts/direct-servo-screw-load-path.png`.
  They use the actual generated body, free wing, reinforced top, and
  SG90/screw proxies.

## Superseded published foot-axis checkpoint

The following values describe commit `16a6bbd` and were replaced by the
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
  Teensy/wire envelope, and 3.32 mm at SEN0678. With the `(-1, -42.6)` mapping,
  the unchanged bird intentionally overhangs the disk by 30.07 mm.
- The visible Ø105 mm face is flat and has only the centered Ø7.6 mm drive
  opening. The prior raised support pads, rear-face recess, and top-face slots
  are removed. The Ø14/Ø7.6 support remains buried below the face with a
  0.20 mm moving-flange gap.
- Packaging retains the full 20 mm Teensy/Dupont wire keepout and adds a
  separate 20 × 14 × 10 mm servo-power keepout.
- The DFRobot Gravity STCC4 carrier is `SEN0678`; its official PCB outline is
  32 × 22 × 1.6 mm. Populated height and connector/cable exit still need
  measurement. Three concealed 2.2 × 8 mm perimeter-wall slots now provide the
  provisional airflow path without interrupting the visible face.
- The removable bottom retains four enclosure fasteners, two provisional
  drywall-screw keyholes, and two 18 × 46 mm command-strip placement outlines.
- The USB adapter geometry, exact SG90 spline/output/screw, printed
  fits, and physical component clearances remain provisional.
- The old Ø26 retention coupler is removed; an integral Ø14/Ø7.6 × 3.70 mm
  support is fused into the top and the SG90 is raised 3.15 mm for direct
  engagement. All checked unintended placeholder overlaps are zero. Top and
  bottom STLs are watertight single bodies, and STEP re-import is valid with 20
  solids.
- No Bambu import or display-color assignment was made for this checkpoint.
  The earlier color-assigned direct-servo 3MF is retained only as a historical
  artifact outside the live output gallery.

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

## Remaining physical validation

Before print approval, measure the real USB adapter, populated SEN0678
height/cable exit, SG90 spline/output/included screw, and power-distribution hardware.
Print fit/tolerance coupons for the Ø2.9 mm receiving pilot, Ø3.4 mm
pass-through, countersink/flat-head screw, direct Ø7/Ø7.6 support clearance,
direct spline socket, the Ø6.0/Ø4.3 mm short-peg access wall, and concealed
sensor airflow path.
Validate integral-web strength and print orientation, then confirm actual mass,
balance, acceleration, current draw, stops, physical fits, wear, and fatigue on
the assembled mechanism.
