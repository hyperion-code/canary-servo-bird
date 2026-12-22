# Canary: printable bird with a moving wing

An 80 mm printable canary with a separate wing that pivots along the side of
the body. This repository preserves the complete original release, source
scripts, validation artifacts, conversation history, and the active brief for
the next servo-driven revision.

![Two positions of the Canary wing](outputs/Canary%20-%20Wing%20Motion.png)

## Current MG996R fit study

[CAD sections and fit notes](outputs/concepts/README.md) · [Six-part neutral plate](outputs/concepts/mg996r-inspection.3mf)

## Previous SG90 checkpoint

- **Archived release:** two printable parts with a bayonet-style wing pivot.
- **Known issue:** the wing is intentionally removable when its key aligns with
  the insertion slot, so it can fall out at that angle.
- **Current concept:** a keyless round wing shaft with a separate countersunk
  screw retainer, a direct SG90-to-body spline connection, and a Ø105 mm
  circular electronics enclosure with an integrated radial-support bore.
- **Active revision:** rotate one continuous printable body-drive solid about
  local foot point `(-1, -42.6)` at base center. The archived body geometry,
  hidden integral web, pivot rod/shaft, and short hollow peg are fused rather than joined by
  a detachable carrier. This places the pivot 0.30 mm closer to the lower body
  than the prior `(-1, -42.9)` checkpoint. The active exterior feature is a
  plain, flat Ø6.0 × 1.2 mm peg at `z=0.6..1.8` with an open Ø4.3 mm screw-head
  and driver tunnel and 0.85 mm radial wall. The former long stem, toe arcs,
  decorative nub, button, counterbore, and pick notch are removed. The separate
  wing remains free on a keyless Ø7 shaft in a circular Ø7.6 bore; its visible
  outline is enlarged 8% without scaling that bearing interface.
- **Wing retention:** a blind Ø2.9 mm receiving pilot accepts a flat-head screw
  through a separate Ø14 × 2.4 mm retainer with a Ø3.4 mm pass-through and
  provisional Ø6.4→Ø3.4 × 1.5 mm countersink. The retainer bottoms on the
  wing shaft while preserving a 0.55 mm no-clamp body gap. The wing has no lug,
  keyway, flat, or servo-torque path.
- **Direct body drive:** the old cup/adapter/horn/separate-bearing stack is
  removed. The integral Ø7 shaft runs in the reinforced Ø7.6 enclosure-top
  bore and fits directly over a provisional 20-tooth Ø4.8/Ø4.2 SG90 spline.
  The included short servo screw loads from the bird/front side: its provisional
  Ø4.0 mm head passes through the Ø4.3 mm tunnel and bears on a deep local seat
  just 0.90 mm ahead of the spline tip, while only its Ø2.0 mm shank continues
  through the Ø2.2 mm body clearance bore into the servo. Across 61 modeled
  poses, the exact peg/wing BRep distance is at least 10.028 mm and all checked
  overlaps are zero. All fits remain measurement- and coupon-dependent.
- **Clean base face:** the flat Ø105 mm visible face has only its centered
  Ø7.6 mm drive opening. The Ø14 support is buried below the face, the moving
  root flange keeps a 0.20 mm gap, and three concealed 2.2 × 8 mm perimeter
  slots replace the former top-face sensor vents. The USB opening remains on
  the enclosure side.
- The [Bambu inspection plate](outputs/concepts/canary-direct-servo-printable-set.3mf)
  contains five uncolored parts. The prior color-assigned direct-servo package is retained
  only as a historical artifact.
- **Clearance rule:** the short foot pivot must remain outside the larger
  free-wing envelope throughout the provisional ±15° body sweep.
- **Visualization rule:** every 3D-model change must include a geometry-derived
  render or section before it is treated as approved.

The archived release is complete. The servo/enclosure files are validated as a
digital concept checkpoint, not as print-ready production CAD.

## Start here

| Need | Open |
| --- | --- |
| Auto-updating shared visualization gallery | [Live gallery](https://hyperion-code.github.io/canary-servo-bird/) |
| Live branch handoff | [Live status](context/Live-status.md) |
| Ian/Eva collaboration lanes | [Collaboration index](collaboration/README.md) |
| Foot/perch pivot direction | [Foot-pivot revision](context/Foot-pivot-revision.md) |
| Teensy 4.0 firmware | [CO₂ mode at boot, SDA 21 and SCL 22](work/Teensy_STCC4_Servo/Teensy_STCC4_Servo.ino) · [Original handoff](context/Firmware-handoff.md) |
| Servo/enclosure concept renders | [Concept gallery](outputs/concepts/README.md) |
| Current redesign requirements | [Current redesign brief](context/Current-redesign-brief.md) |
| Original request, verbatim | [Current request](context/Current-request-verbatim.md) |
| Context order and document roles | [Context index](context/README.md) |
| Handoff facts and open questions | [Design handoff](context/Design-handoff.md) |
| Agent working constraints | [AGENTS.md](AGENTS.md) |
| Complete prior conversation | [Archived conversation](context/Conversation.md) |
| Original dimensions and verification | [Project notes](context/Project-notes.md) |
| Browser-friendly archive landing page | [START HERE.html](START%20HERE.html) |

## Released model files

- [Bambu Studio print layout](outputs/Canary%20-%20Pivot%20Wing.3mf) — body
  and wing as separate objects. The file contains geometry only; choose the
  appropriate printer, filament, and process settings when opening it.
- [Combined print STL](outputs/Canary%20-%20Print%20Both.stl) — both parts
  arranged on one plate.
- [Assembled STEP](outputs/Canary%20-%20Assembled.step) — two CAD solids in the
  folded position, without a motion constraint.
- [Pivot animation](outputs/Canary%20-%20How%20the%20pivot%20works.gif) —
  insertion, rotation, and retention from three viewpoints.
- Separate meshes: [body](work/body.stl) and [wing](work/wing.stl).

## Archived release dimensions

The assembled bird is approximately **52 × 80 × 16.6 mm**. The source image
provided no physical scale, so the 80 mm height was a design choice.

| Feature | Nominal value |
| --- | ---: |
| Body | 52.05 × 80 × 11.2 mm |
| Wing, including post | 25.55 × 52.37 × 16.15 mm |
| Wing face thickness | 4.8 mm |
| Pivot shaft / body bore | 7.0 / 7.6 mm |
| Radial pivot clearance | 0.30 mm per side |
| Existing key / slot width | 4.6 / 5.4 mm |

See [Project notes](context/Project-notes.md) for the full dimensional table,
test results, and rebuild commands.

## Print and assemble the archived release

1. Print the body with its flat back on the build plate. Print the wing face
   down with its post pointing upward, keeping both parts at the same scale.
2. Turn the wing over, point the wing tip toward the bird's head, and align the
   retaining tab with the narrow slot.
3. Seat the post fully so the tab reaches the round recess behind the body.
4. Swing the wing toward the tail. Returning it to the insertion angle allows
   it to be removed—and is the release behavior targeted by the next revision.

Digital checks found closed meshes and clear sampled motion. Physical fit,
wear, and print quality remain untested.

## Repository layout

```text
.
├── AGENTS.md       project-specific guidance for future agents
├── collaboration/  Ian and Eva handoff lanes for parallel work
├── context/        transcript, briefs, handoff, dimensions, and checks
├── outputs/        released STEP, STL, 3MF, render, and animation
├── reference/      original reference image
├── work/           editable Python/CadQuery sources and working artifacts
├── SHA256SUMS.txt  integrity hashes for every tracked project file except itself
└── START HERE.html offline/browser landing page from the original archive
```

## Reproducibility and integrity

The original parametric source is in `work/bird.py` and `work/pivot.py`; render,
packaging, and joint-check scripts are retained beside it. The recorded original
environment is in [context/environment.txt](context/environment.txt).

`SHA256SUMS.txt` covers every tracked project file except the checksum file
itself. The supplied archive was verified before publication, and the checksum
list was extended for the repository documentation added afterward.

No print job was sent during the original work. Treat all fit claims as digital
checks until confirmed with a physical prototype.
