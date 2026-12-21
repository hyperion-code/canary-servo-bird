# Live collaboration status

Last updated: **2026-12-19 — direct SG90 body-drive checkpoint in progress**

## Git state

- Shared branch: `main`
- Parent of this checkpoint: `6c0951ae2d2c0727c123a716de0f8c8818263328`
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
- The archived **body**, hidden integral web, pivot rod/shaft, and circular feet
  are one continuous printable solid geometrically coupled to the servo drive. There is no
  detachable body-to-carrier attachment.
- Keep the **wing** separate and gravity-referenced on the rebuilt round
  bearing at the original shoulder axis. Active geometry removes the archived lug and body keyway:
  it uses a circular Ø7 shaft in a circular Ø7.6 bore. Its retainer must leave
  axial running clearance and must not key, clamp, or transmit servo torque to
  the wing.
- The visible perch is a Ø5 × 1 mm almost end-on circular nub along the rotation
  axis, with two same-plane Ø7.6/Ø4.8 × 1 mm toe/claw arcs around it. A hidden
  Ø5.0 mm stem, Ø10.5 mm hub, 5.0→6.4 mm tapered web, and Ø10.5 mm root
  flange carry torque through the same printed solid into the lower body. A
  horizontal bar, long stalk, full axial collars, and straight foot tabs are
  superseded.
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
- The included short servo screw is preloaded through the rear spline socket,
  passes through a Ø2.2 body bore, and is tightened through a Ø3.2 front driver
  bore into the servo output. A separate removable white button uses a
  Ø3.35 × 0.25 mm visible face located 1.00 mm behind the surrounding yellow
  foot/nub face, a provisional Ø3.50 mm locating counterbore, and a Ø3.30 ×
  0.75 mm interference plug in the Ø3.20 mm driver bore. The seat leaves
  0.75 mm nominal stem wall; a tiny edge pick notch provides removal access.
  It closes the access without preloading the screw, and its fit/removal remain
  coupon-dependent.

## Elegant closer-axis / keyless-wing checkpoint

- The foot/pivot is moving 0.30 mm closer to the lower body, from local
  `(-1, -42.9)` to `(-1, -42.6)`. The intended geometry-derived comparison is
  `foot-pivot-elegant-closer.png`.
- The active free-wing outline is uniformly 8% larger about the unchanged
  shoulder center. Mid-face planar area increases 16.64%; the active pivot is
  rebuilt as an unscaled round Ø7 shaft in a circular Ø7.6 body bore.
- The visible foot feature is a Ø5 × 1 mm end-on nub with two same-plane
  Ø7.6/Ø4.8 × 1 mm toe arcs. A hidden Ø5.0 mm stem, Ø10.5 mm hub,
  5.0→6.4 mm tapered web, and Ø10.5 mm root flange make the centered transition
  slimmer and more rounded. Body, web, shaft, nub, and toes remain one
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
  complete-body, and visible-foot overlap. Minimum clearances are 0.559 mm for
  the drive core and 0.550 mm for the visible nub/toes. The pre-union web/body
  seam is 47.028 mm³; the fused body/pivot is one valid watertight body and the
  STEP re-import contains 9 valid solids.
- Actual-joint checks report zero key/pilot/bore refill, zero retainer/body and
  retainer/screw overlap, 0.550 mm retainer/body distance, shaft bottoming, and
  a flush screw-head datum. Physical thread formation and countersink fit remain
  unvalidated.
- The direct-drive inspection sheet is
  `outputs/concepts/direct-servo-body-button-cap.png`. It uses the actual
  generated body, reinforced top, SG90/screw proxies, and white button in true
  section, exploded, and bird-facing views.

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
  the unchanged bird intentionally overhangs the disk by 30.07 mm; all three
  repositioned support probes retain 100% projected footprint coverage.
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
- The USB adapter geometry, exact SG90 spline/output/screw, printed
  fits, and physical component clearances remain provisional.
- The old Ø26 retention coupler is removed; an integral Ø14/Ø7.6 × 3.70 mm
  support is fused into the top and the SG90 is raised 3.15 mm for direct
  engagement. All checked unintended placeholder overlaps are zero. Top and
  bottom STLs are watertight single bodies, and STEP re-import is valid with 20
  solids.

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
direct spline socket, recessed Ø3.50 mm white-button seat, Ø3.30/Ø3.20 mm
interference plug, and pick-notch removal access.
Validate integral-web strength and print orientation, then confirm actual mass,
balance, acceleration, current draw, stops, physical fits, wear, and fatigue on
the assembled mechanism.
