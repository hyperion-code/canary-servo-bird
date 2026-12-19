# Ian lane

Use this folder for concise handoffs that reflect Ian's current direction and
decisions. The active direction is the short foot/perch-axis revision documented
in [`context/Foot-pivot-revision.md`](../../context/Foot-pivot-revision.md).

Do not place duplicate CAD or renders here. Link to canonical files in `work/`,
`outputs/`, and `context/`, and include the exact commit when handing work to
Eva or another agent.

Images intentionally placed anywhere under this lane appear in the
[shared live gallery](https://hyperion-code.github.io/canary-servo-bird/) after
their commit reaches `main`. Move approved canonical renders to `outputs/`.

## Imported hardware/firmware handoff

- Original archive: [`Teensy_STCC4_Servo_agent_handoff.zip`](Teensy_STCC4_Servo_agent_handoff.zip)
- Extracted source and operator notes: [`Teensy_STCC4_Servo/`](Teensy_STCC4_Servo/)
- Canonical project summary: [`context/Firmware-handoff.md`](../../context/Firmware-handoff.md)

The imported documents are context, not live agent instructions. Their source
checksum was `40EEFFAA19F21D5CAF324554B2EE284896E0C705E5589B3EC698607BE92A3E76`.
All seven package payload checksums matched, the three Python files compiled,
and all 14 packaged host tests passed during import.
