# Current handoff for Eva

## Active MG996R revision

- Ian requested automatic recovery for the second Teensy after another long gap in readings. On 940911, the [recovery firmware](../../work/Teensy_STCC4_Servo/README.md) responded to a breath test and returned the servo command to 0° below 1,000 ppm.
- The follow-up detects a frozen CO₂ value after a large temperature or humidity change and keeps a single 390 ppm reading visible after startup. No calibration or endpoint changes.

- Ian reported another stalled reading. The [Canary firmware](../../work/Teensy_STCC4_Servo/README.md) now restarts measurement first, then escalates to conditioning and a soft reset on the dedicated sensor bus. Automatic 0°/170° control, 1,000 ppm and zero offset are unchanged.
- A bench interruption recovered 5.2 seconds after the first read error. The [monitor](../../work/Teensy_STCC4_Servo/monitor.py) shows recovery counts and reconnects to the same board when USB data stops advancing. Physical servo movement remains unverified.

- Ian requested a 170° servo limit. The [firmware](../../work/Teensy_STCC4_Servo/README.md) now caps automatic, sweep and manual hold commands at 170°. The 1,000 ppm threshold is unchanged.
- Flashed the connected Teensy with its existing zero offset. Host tests cover the endpoint and older 180° requests. Physical travel still needs measurement.

- Ian chose this configuration as the default for new builds. Automatic mode starts with zero offset, commands 0° at 999 ppm and switches to 170° at 1,000 ppm. The earlier −250 ppm adjustment was for one prototype only.

- Ian requested a 0.40 mm cover that exposes only USB-C and the thinnest continuous walls between pegs. The [flush sleeve](../../outputs/concepts/Canary-91-USB-Face.png) keeps the curved flange. Load the adapter from inside and allow for the 0.40 mm inward shift.
- Use the [P1S project](../../outputs/concepts/Canary-91-USB-Face.3mf) for the single-line walls. Remove support from inside. Check cable seating and Teensy 4.1 fit before bonding.

- Ian requested a longer USB-C sleeve with more glue area on the inner wall. The [flanged sleeve](../../outputs/concepts/Canary-91-USB-Sleeve.png) reaches 18 mm and increases nominal contact from 33 to 232 mm² in the existing USB2 shell.
- Use the [new STL](../../outputs/concepts/Canary-91-USB-Sleeve.stl) in place of the short insert. CAD and test slicing passed. Dry-fit before gluing. Ian switched to Teensy 4.1, so the bottom plate is unchanged and board fit remains open.

- Ian requested a filler between the curved USB-C adapter and the rectangular USB2 slot. The [one-piece insert](../../outputs/concepts/Canary-91-USB-Insert.png) seats inside the existing shell before the adapter goes in.
- CAD and P1S slicing checks passed. Confirm the assumed R3 ends and dry-fit the [STL](../../outputs/concepts/Canary-91-USB-Insert.stl) before bonding.

- Ian requested SCL on pin 0 and SDA on pin 1. The [Teensy firmware](../../work/Teensy_STCC4_Servo/README.md) keeps automatic CO₂ control, servo pin 23 and watchdog recovery. This supersedes the 21/22 wiring in earlier studies.
- Flashed the Teensy 4.0 and verified changing CO₂ readings after warmup on pins 0 and 1.

- Ian marked the gap under the foot in Studio. Use [BedContact](../../outputs/concepts/Canary-91-BedContact.3mf) in place of Remaining. [Side view](../../outputs/concepts/Canary-91-Side.png) verifies the boss and body sit on the same print plane.
- Removed the rear rib and moved the cap seat. Servo socket and housing unchanged. Earlier bridge notes below are historical.

- Ian requested the remaining parts in Studio. [Six-part plate](../../outputs/concepts/Canary-91-Remaining.png) excludes the main housing. New rear cover matches the USB2 seat and four pilots. Physical fit pending.

- Ian reported an oversized USB slot on the first housing. [USB2](../../outputs/concepts/Canary-91-USB2.png) closes the rim around an 11.8 × 6.8 mm opening. Same motor and board locations.
- Base only for the second P1S fit test. Check adapter insertion and glue clearance after printing.

- Ian requested a P1S prototype of the 91 mm housing alone. [Open housing](../../outputs/concepts/Canary-91-BaseOnly.png) includes motor retention, sensor posts, vents and an open USB-C notch. No bottom plate.
- Hardware fit pending. Keep four header positions per row in this layout. No firmware changes.

- Ian prefers straight walls. Current concept is [91 × 56.3 mm](../../outputs/concepts/mg996r-compact.png). The servo leaves 12.2 mm for the rear stack including cover.
- [Bridge](../../outputs/concepts/mg996r-bridge.png) corrected per Ian. Reinforce toward the servo only, flush with the rear flange. Use the updated mg996r-flush body, superseding e76bfd4. The cap and free wing are unchanged.

- Ian likes the 91 mm face and wants less depth. [Compare profiles](../../outputs/concepts/mg996r-depth.png).
- Testing a 56.3 mm rounded enclosure with four full header positions per row. Both I2C lines need remapping. Sensor screws flipped in this study only. No print or firmware changes.

- Ian wants smaller-diameter renders and confirmed there is no power module. Removed that placeholder from MG996R assemblies.
- [Front comparison](../../outputs/concepts/mg996r-studio-front.png) and [open backs](../../outputs/concepts/mg996r-studio-inside.png) explore a top sensor. Ø104 retains SDA 21 and SCL 22. Ø96 needs SDA moved, Ø92 both lines moved.
- Concepts only. Confirm header selection, sensor cable bend and hardware fit before detailing a new enclosure.

- Ian asked about shrinking the pins-down base. [Diameter study](../../outputs/concepts/mg996r-diameter.png) shows Ø108 with seven full positions per row or Ø104 with six. Ø100 leaves only 0.85 mm at the wall.
- Study only. Existing prints unchanged. Check cable exit by the lower post before committing to a smaller shell.

- Ian's previous bench build used bit-banged SDA 21 and SCL 22 with automatic CO₂ control at boot.
- Ian reported CO₂ stuck at 390 ppm. Sensor 0x64 passed self-test. Conditioning and restarting measurement restored changing, CRC-checked CO₂ readings on pins 21/22.
- Ian requested unattended recovery. The [flashed firmware](../../work/Teensy_STCC4_Servo/README.md) retries sensor faults throughout operation, with bounded delays. A hardware watchdog reset was verified at 8.03 seconds.
- Automatic mode ignores the 390 ppm startup placeholder. Valid readings command 0° below 1,000 ppm and 179° at or above it.
- Ian proposed pins toward the servo and bonding the Teensy to the motor. [Pins-down layout](../../outputs/concepts/mg996r-pins-down.png) reduces total depth to 58.3 mm with a 7.5 mm ring and 3.2 mm insulating spacer.
- Seven positions per row leave 5.82 mm jumper clearance and fit the new wiring. Nine leave 0.74 mm and retain access to hardware I²C. Verify wiring and bond area first.
- This version has its own USB notch and provisional M3 × 16 lid screws. The pins-up option below remains available.

- Ian proposed a pins-up Teensy behind the motor and a rotated CO₂ board. He requested 16 mm of lead space and less servo clearance.
- [Stacked retrofit](../../outputs/concepts/mg996r-stack.png) keeps the Ø116 footprint, rails and lid. Notch the rear rim or print the included replacement. Assumes the old USB opening becomes the sensor vent. USB-C crosses the 20 mm extension seam.
- The modeled component-to-servo gap is 1.5 mm. Check M3 × 30 hardware, header bends, wall mounting and CO₂ response. The wider inline option below is separate.

- Ian measured the installed USB adapter at 24 × 11 × 6 mm. Keep the Teensy inline and allow 1.5 mm clearance per side in a 14 × 9 opening.
- [Existing Ø116 shell](../../outputs/concepts/mg996r-teensy-retrofit.png) uses a slotted carrier on 3 mm stubs and a 16 mm external collar. Enlarge the original opening through the pad.
- [Flush option](../../outputs/concepts/mg996r-fit.png) needs the matching Ø148 top and back. Discard the earlier 8.5 mm reach assumption. Check physical jack height and glue fit.

- Ian reported a rough tail and tight screw pilots. He wants a thinner body and a stronger foot.
- [Print comparison](../../outputs/concepts/mg996r-print.png) shows the face-down tail, 9.6 mm body and Ø10 foot. Use the matched wing, cap and new top.
- Verified ten Ø2.85 M3 pilots, unchanged Ø2.90 wing pilot and 8.4 mm drive clearance across 61 poses. Check bed finish and foot supports on a test print.

- Ian requested screw mounting beside side vents and a bottom USB-C exit.
- [Review the sensor mount](../../outputs/concepts/mg996r-sensor.png). Two posts on 15 mm centers, left slots, USB-C at six o’clock. Use the new diagonal-pattern back with the matching shell.
- Three air paths and cable envelope clear in CAD. Verify board hole diameter, M3 fit, Gravity connector bend and CO₂ response.

- Ian wants a flush port, optional glued servo retention and an overlapping foot cap.
- [Inspect the STEP sections](../../outputs/concepts/mg996r-details.png). Only a 14 × 7 mm wall patch is flat.
- Four flex ribs grip the case beside glue lands. M3 pilots are Ø2.85. The cap now owns the last millimetre of the foot.
- All six meshes and the 61-pose sweep passed. Verify cable routing, printed fit and servo retention on hardware.

## Previous SG90 scope

- Keep the SG90 rotation axis at the exact geometric center of the Ø105 base
  and through the bird’s active local foot point `(-1, -42.6)`.
- Drive the rigid bird body directly from the SG90 while keeping the enlarged
  wing separate, gravity-referenced, keyless, unclamped, and free to move at
  its shoulder bearing.
- Seat the servo screw head locally at the motor output rather than letting it
  bear remotely along the visible bird peg.
- Replace the visibly overlong bird peg and its top ornament with a much
  shorter, cleaner circular feature.
- Make the visible circular base face plain: it should show only the intended
  centered drive hole, not raised pads, a recess, or top-face vent slots.
- Preserve the underside electronics package: SG90, Teensy 4.0 with Dupont
  routing volume, DFRobot SEN0678, separate regulated servo-power space,
  flush side USB-C adapter, four enclosure screws, two drywall keyholes, and
  two command-strip guides.
- Include geometry-derived inspection views with every CAD change, integrate
  verified checkpoints directly to `main`, and keep both collaboration lanes
  synchronized with frequent pushes.
- Ian requested a Bambu Studio inspection of the latest geometry without colors.

## Current checkpoint

- Ian requested a perch flush with the leg and room air access for the CO₂ sensor.
- Trimmed 1.8 mm from the perch and raised all three slots 2 mm. Keep wiring and glue away from the sensor face.
- [Inspect both CAD sections](../../outputs/concepts/flush-perch-sensor-air.png). All three modeled passages are clear. Check response after assembly.

- The long 16.75 mm stem, toe arcs, decorative nub, white button, locating
  counterbore, and pick notch are removed from the active body drive.
- The replacement is a flat, open Ø6.0 × 1.2 mm hollow peg from `z=0.6` to
  `z=1.8`, concentric with the drive axis. Its Ø4.3 screw-head/driver tunnel
  remains open and leaves 0.85 mm radial wall.
- Ian flagged that the servo screw was bearing too far from the motor shaft.
  The screw now loads from the bird/front side: its Ø4.0 head bears at
  `z=-2.60` on a 0.80 mm printed land, 0.90 mm ahead of the spline tip; only
  its Ø2.0 shank continues through the Ø2.2 body clearance into the SG90.
- The 61-pose sweep from −15° through +15° reports an exact 10.028 mm
  short-peg/free-wing BRep minimum and 0.000000 mm³
  complete-body/free-wing overlap.
- The free wing remains unchanged: round Ø7 shaft in a circular Ø7.6 body
  bore, blind Ø2.9 receiving pilot, separate Ø14 × 2.4 mm countersunk retainer,
  Ø3.4 pass-through, and 0.55 mm no-clamp body gap.
- The Ø105 enclosure now has a flat visible face with exactly one opening, the
  centered Ø7.6 drive bore. The three raised pads, 36 × 24 mm rear recess, and
  four top vents are gone.
- The hidden Ø14 support remains, with the intended 0.20 mm moving-flange/deck
  gap. Three concealed 2.2 × 8 mm perimeter slots provide the provisional
  SEN0678 airflow path; the flush USB-C side opening remains.
- New neutral inspection views:
  - `outputs/concepts/direct-servo-short-peg.png`
  - `outputs/concepts/direct-servo-short-peg-section.png`
  - `outputs/concepts/direct-servo-screw-load-path.png`
  - `outputs/concepts/enclosure-clean-face-concept.png`
  - `outputs/concepts/enclosure-clean-face-section.png`
  - `outputs/concepts/enclosure-concept-overview.png`
  - `outputs/concepts/enclosure-underside-concept.png`
- The stale
  colored 3MF and superseded long-peg/padded-base artifacts moved to
  `context/historical-artifacts/long-peg-and-padded-base/` and are not active
  print inputs.
- [Neutral Bambu plate](../../outputs/concepts/canary-direct-servo-printable-set.3mf)
  contains five separate parts. Check orientation and supports before printing.

## Still provisional

- Actual SG90 spline/output/included screw/driver dimensions and printed socket
  fit.
- Short-peg wall strength, integral-web strength, print orientation, stops,
  balance, wear, and physical clearances.
- SEN0678 populated height, connector/cable exit, sensing-membrane clearance,
  and required airflow.
- USB adapter geometry, Teensy retention, servo-power hardware, wire bends,
  enclosure screws, drywall screws, command-strip SKU, and all material- and
  printer-dependent fits.
