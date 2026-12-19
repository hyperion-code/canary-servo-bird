# Servo/enclosure concept gallery

All files in this folder are **concepts with provisional dimensions** until a
specific fastener, SG90 horn, STCC4 module, USB adapter, printer, and enclosure
size are confirmed. Geometry-derived renders should be preferred over generated
concept art.

## Planned views

| View | Purpose | Status |
| --- | --- | --- |
| [Pivot section/detail](pivot-detail.png) | Show screw retention, Ø2.9 mm receiving pilot, Ø3.4 mm mating clearance, counterbore, keyed drive pocket, adapter stop, and no-contact gap | Geometry and export checks passed; physical fit pending |
| [Enclosure underside](enclosure-underside-concept.png) | Show SG90, Teensy/header-wire volume, sensor vent zone, USB-C side opening, and screw bosses | Geometry/export and 14 zero-overlap checks passed; hardware verification pending |
| [Exploded assembly](integrated-exploded.png) | Show assembly order from wing through adapter/horn/servo and top/bottom housing | Complete concept render; real-hardware fit pending |
| [Bird support section](integrated-side-cutaway.png) | Show the hidden recess and independent front supports that prevent rubbing | Complete clearance-intent render; physical validation pending |

## Proposed render legend

- Yellow: archived bird/wing geometry.
- Teal: separate servo adapter.
- Blue: SG90 and horn placeholders.
- Light gray: top and bottom enclosure parts.
- Green: electronics placeholders.
- Orange: required clearance or wire-routing volume.

Every render must state which dimensions are supplied, inherited from the
archived model, or provisional. Source scripts for these views live in `work/`.

## Pivot concept files

- [Annotated pivot detail](pivot-detail.png)
- [Face-on keying at both torque interfaces](pivot-face-key.png)
- [Installed no-rub / no-preload section](pivot-installed-section.png)
- [Exploded render](pivot-exploded.png)
- [Axial section](pivot-section.png)
- [STEP assembly](pivot-concept.step)
- [Validation report](pivot-validation.txt)
- Source: [`work/servo_pivot_concept.py`](../../work/servo_pivot_concept.py)

The pivot view is deliberately a local bearing proxy rather than a replacement
for the full bird model. It validates and communicates the proposed stack before
that mechanism is integrated into the archived bird geometry. A 1.0 mm D-key
now transfers torque from the wing shaft into the drive cup without relying on
the center screw's clamp friction. The short split-finger adapter communicates
provisional ±2° / ±0.25 mm compliance intent, but its stress, fatigue, material,
and physical fit remain unvalidated.

## Enclosure concept files

- [Annotated top and underside overview](enclosure-concept-overview.png)
- [Top / bird-support view](enclosure-top-support-concept.png)
- [Underside electronics view](enclosure-underside-concept.png)
- [STEP assembly](enclosure-concept.step)
- [Validation and overlap report](enclosure-validation.txt)
- Source: [`work/enclosure_concept.py`](../../work/enclosure_concept.py)

The enclosure uses sourced outer envelopes for Teensy 4.0 and SG90, but detailed
mounts still require the exact physical hardware. The SG90's 0.2 mm deck and
0.3 mm bottom envelope gaps are visibility/packaging checks, not recommended
manufacturing clearances. The STCC4 carrier is now identified as DFRobot
SEN0678 (32 × 22 mm PCB), but its populated height/cable exit and the USB
adapter remain unmeasured.

## Integrated concept files

- [Combined integrated overview](integrated-overview.png)
- [Full exploded assembly](integrated-exploded.png)
- [Assembled side cutaway](integrated-side-cutaway.png)
- [Referenced-mesh validation report](integrated-validation.txt)
- Source: [`work/integrated_concept.py`](../../work/integrated_concept.py)

The integrated views use the actual archived two-shell bird mesh and the current
pivot/enclosure concept meshes. Exploded spacing is illustrative. These renders
do not add a new integrated collision, thermal, airflow, screw, press-fit, or
physical-print validation claim.
