"""Active round, screw-retained free-wing shoulder geometry.

The archived bayonet source in ``pivot.py`` remains unchanged for traceability.
This module circularizes the active body's shoulder opening and supplies a
purely round wing shaft with an undersized axial receiving pilot.  The enlarged
countersunk rear retainer and screw envelope are modeled by
``foot_pivot_concept.py``.
"""

from __future__ import annotations

import cadquery as cq

from pivot import H, X, Y, axis


BODY_BORE_DIAMETER = 7.6
SHOULDER_FILL_DIAMETER = 14.0
WING_SHAFT_DIAMETER = 7.0
WING_PILOT_DIAMETER = 2.9
WING_SHAFT_BACK_Z = -0.55
WING_SHAFT_FRONT_Z = H + 0.75
WING_BOSS_BACK_Z = H + 0.20
WING_BOSS_DIAMETER = 19.10
WING_BOSS_THICKNESS = 0.82
WING_PILOT_BACK_Z = -0.75
WING_PILOT_FRONT_Z = 8.80


def make_round_bearing_body(archived_body: cq.Shape) -> cq.Shape:
    """Fill the archived bayonet void, then cut only a circular bearing bore."""

    if not archived_body.isValid() or len(archived_body.Solids()) != 1:
        raise AssertionError("archived body must be one valid solid")
    original_box = archived_body.BoundingBox()
    shoulder_fill = axis(0.0).circle(SHOULDER_FILL_DIAMETER / 2).extrude(H).val()
    round_bore = axis(-0.60).circle(BODY_BORE_DIAMETER / 2).extrude(H + 1.20).val()
    result = archived_body.fuse(shoulder_fill).cut(round_bore).clean()
    if not result.isValid() or len(result.Solids()) != 1:
        raise AssertionError(("round-bearing body", result.isValid(), len(result.Solids())))
    box = result.BoundingBox()
    if max(
        abs(box.xmin - original_box.xmin),
        abs(box.xmax - original_box.xmax),
        abs(box.ymin - original_box.ymin),
        abs(box.ymax - original_box.ymax),
        abs(box.zmin - original_box.zmin),
        abs(box.zmax - original_box.zmax),
    ) > 1e-6:
        raise AssertionError("round shoulder fill changed the bird body envelope")
    return result


def make_round_wing_peg(body_height=H) -> cq.Shape:
    """Return the keyless round wing shaft/boss with its blind Ø2.9 pilot."""

    boss_z = WING_BOSS_BACK_Z + (body_height-H)
    shaft = (
        axis(WING_SHAFT_BACK_Z)
        .circle(WING_SHAFT_DIAMETER / 2)
        .extrude(WING_SHAFT_FRONT_Z + (body_height-H) - WING_SHAFT_BACK_Z)
    )
    boss = (
        axis(boss_z)
        .circle(WING_BOSS_DIAMETER / 2)
        .extrude(WING_BOSS_THICKNESS)
    )
    peg = shaft.union(boss)
    peg = peg.faces("<Z").edges().chamfer(0.20)
    # Round the shaft-to-boss shoulder without introducing any lug or flat.
    peg = peg.edges("%CIRCLE").filter(
        lambda edge: abs(edge.BoundingBox().zmin - boss_z) < 0.05
    ).fillet(0.44)
    pilot = (
        axis(WING_PILOT_BACK_Z)
        .circle(WING_PILOT_DIAMETER / 2)
        .extrude(WING_PILOT_FRONT_Z - WING_PILOT_BACK_Z)
    )
    result = peg.cut(pilot).val().clean()
    if not result.isValid() or len(result.Solids()) != 1:
        raise AssertionError(("round wing peg", result.isValid(), len(result.Solids())))
    return result


def shoulder_axis() -> tuple[float, float]:
    return X, Y
