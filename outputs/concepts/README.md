# Servo/enclosure concept gallery

These are geometry-derived provisional concepts, not print-ready production
CAD. Physical SG90, fastener, printer-fit, SEN0678, USB-adapter, wiring, and
material checks are still required.

## Flush USB-C cover for the 91 mm housing

[Before and after with sliced wall detail](Canary-91-USB-Face.png) · [P1S project](Canary-91-USB-Face.3mf) · [Printable STL](Canary-91-USB-Face.stl) · [Installed STEP](Canary-91-USB-Face.step)

The 18 mm sleeve keeps the 28 mm curved glue flange and adds a flush 0.40 mm face with a provisional 9.0 × 3.4 mm rounded opening. Four 0.14 mm walls connect the corner pegs. The nominal 0.40 mm available along each flat leaves 0.13 mm on either side of each wall in CAD. The sliced lines are wider, so printed clearance will be smaller.

1. Use the 3MF with its saved process settings. Print face up. Remove the internal support through the wide open end before assembly. Handle the part by the flange.
2. With the rear cover off, seat the sleeve against the inner wall as before. Slide the adapter **from inside the housing** until it touches the back of the face. The adapter and board connection move 0.40 mm inward. Check that the cable plugs in fully and the board and cover fit before gluing.
3. Bond the curved flange to the housing, keeping glue away from the bore and socket. The assumed R3 adapter ends, socket position, cable engagement and Teensy 4.1 layout need a physical check.

The reimported STEP is one valid solid. The STL and 3MF each contain one watertight mesh. Checked insertion, housing, bottom plate, the face stop and an 8.65 × 3.05 mm provisional plug gauge. The 13 × 6.5 mm cable shoulder reaches the face. The gauge dimensions come from the earlier illustration and need verification on the actual connector.

In Bambu Studio 2.5.0.66, a 0.13 mm test wall left breaks. The 0.14 mm walls gave a closed loop on every checked layer in the saved P1S project. The four narrow spans each use one approximately 0.20 mm pass. The face uses four 0.10 mm layers over removable snug support. Use the included Arachne settings for this test. Other profiles may omit thin spans. No physical print has been verified.

Rebuild with Node 24 and the two dependencies listed in `work/mg996r_usb_face.cjs`. Run that script, then Blender with `--python work/mg996r_usb_insert_view.py -- --face`. Slice the centered single-part 3MF without rearranging and run `work/mg996r_usb_face_check.py <plate_1.gcode> --sheet` with trimesh, Shapely and Matplotlib.

## Previous open flanged USB-C sleeve for the 91 mm housing

[Installed view, glue area and section](Canary-91-USB-Sleeve.png) · [Print-oriented STL](Canary-91-USB-Sleeve.stl) · [Installed STEP](Canary-91-USB-Sleeve.step)

Use this one-piece sleeve in place of the short insert below. It reaches 18 mm from the port face along the 24 mm adapter, leaving 6 mm exposed at the board end. The 28 mm wide flange follows the [USB2 housing](Canary-91-USB2.step) at R43.2. The curved faces share 231.67 mm² in CAD, up from 32.78 mm², excluding the opening and tabs. The teal highlight shows this nominal glue area. Actual coverage depends on printed fit and adhesive thickness.

1. Print as oriented with the narrow inboard end flat on the bed and the four tabs up. Handle the thick sides because the edge next to the cover is only 0.42 mm thick.
2. With the cover off and before installing the board or adapter, lower the sleeve into the housing about 5.5 mm inboard of its final position. Slide the tabs toward the port until the curved flange seats. The thin edge faces the cover.
3. Dry-fit the adapter from outside. Check the cable, board alignment and cover closure before bonding. Apply glue to the curved face away from the opening. Keep the socket, bore and cover ledge clear.

The STEP reimports as one valid solid. The STL is one watertight mesh, 28 × 12.35 × 17.88 mm. CAD checks passed for insertion, the 13 × 6.5 mm cable head, original housing and rear cover. Nominal gaps remain 0.13 mm around the adapter and to the cover, 0.15 mm at the tabs and 0.12 mm behind the port face. A P1S test slice with a 0.4 mm nozzle, 0.16 mm layers and Arachne kept the thin edge and all four tabs without supports. The adapter's R3 ends, printed fit, adhesive bond and full Teensy 4.1 layout still need verification.

Rebuild with `work/mg996r_usb_sleeve.py` in CadQuery. Run Blender with `--python work/mg996r_usb_insert_view.py -- --sleeve`, then run the sleeve script with `--sheet` to assemble the preview.

## Previous short USB-C corner insert for the closed 91 mm housing

[Before and after](Canary-91-USB-Insert.png) · [Print-oriented STL](Canary-91-USB-Insert.stl) · [Installed STEP](Canary-91-USB-Insert.step)

The ring fits the existing [USB2 housing](Canary-91-USB2.step). Four tabs fill the corners of the 11.8 × 6.8 mm slot. The internal ring backs the narrow gaps along the flats. The adapter body measures 11 × 6 mm. Semicircular R3 ends are assumed. The socket details in the illustration are schematic.

1. Print one insert as oriented, flat side down and tabs up. The 0.42 mm edge is one extrusion wide. Handle it by the thicker edge.
2. Before fitting the adapter, place the ring inside through the open back. Point the thin edge toward the rear cover and slide the tabs into the opening until the curved shoulder seats.
3. Slide the adapter in from outside. Check that the face stays flush, the cable seats fully and the cover closes. Confirm alignment with the Teensy before bonding. Keep adhesive out of the socket.

CAD checks passed for both insertion paths, the seating shoulder, rear cover and a 13 × 6.5 mm cable head. Nominal clearances are 0.15 mm at the tabs, 0.13 mm around the adapter and 0.13 mm to the cover. Tab ends sit 0.12 mm behind the port face. The exported STEP is one valid solid and the 14.4 × 8.35 × 5.8 mm STL is watertight. A Bambu Studio P1S test slice with a 0.4 mm nozzle, 0.16 mm layers and Arachne retained the lower edge and all four tabs without supports. Physical fit is untested.

Rebuild with `work/mg996r_usb_insert.py` in CadQuery, run `work/mg996r_usb_insert_view.py` in Blender, then rerun the first script with `--sheet` to compose the preview.

## Current remaining parts for USB2

[BedContact 3MF](Canary-91-BedContact.3mf) · [Side comparison](Canary-91-Side.png) · [Plate](Canary-91-BedContact.png) · [Body STL](Canary-91-BedFoot.stl) · [STEP](Canary-91-BedFoot.step)

Run mg996r_bedfoot.py then mg996r_remaining.py. The entire bridge and Ø13.4 boss ring meet the bed on the body plane. The raised shaft stays unchanged. The existing cap moves 7.6 mm along the access tunnel to a new seat, leaving its face 0.2 mm recessed. The added rear rib is removed. Tested the body as a single solid and watertight mesh, checked cap, wing, retainer, motor and USB2 housing for interference, and checked the packaged contact plane. Test the recessed cap and longer driver reach physically.

## Historical remaining parts for USB2

[Open plate](Canary-91-Remaining.3mf) · [Layout](Canary-91-Remaining.png) · [Cover STEP](Canary-91-Cover.step) · [Cover STL](Canary-91-Cover.stl)

Run work/mg996r_remaining.py to rebuild the neutral six-object plate. The Ø85.9 × 2.2 mm rear cover seats in the Ø86.4 recess with 0.25 mm radial clearance. Four Ø3.4 through holes with Ø6.4 × 1.0 recesses match the housing pilots at X ±26, Y ±18. Use low-profile heads that fit those recesses. Two keyholes and strip outlines face outward. Checked seating, alignment, mesh topology and plate spacing. Hardware, strip size and printed fit are provisional.

## Current housing with closed port

[Port comparison](Canary-91-USB2.png) · [STL](Canary-91-USB2.stl) · [STEP](Canary-91-USB2.step)

USB2 keeps the adapter center and 24 mm reach. The 11.8 × 6.8 mm opening with R0.4 corners gives 0.4 mm nominal clearance around the measured 11 × 6 mm housing. The rear rim is 2.48 mm deep at the opening. Insert the adapter from outside before bonding the board. Physical fit and bridge sag need testing. Single solid, watertight mesh, old solid contained, straight insertion and component checks passed. Run mg996r_base91.py then Blender studio and captions with --usb2.

## Housing-only prototype (original open notch)

[Inside view](Canary-91-BaseOnly.png) · [STL](Canary-91-BaseOnly.stl) · [STEP](Canary-91-BaseOnly.step)

Run work/mg996r_base91.py and Blender studio --base91. The Ø91 × 56.3 mm top prints front down. The rear seat accepts a future 2.2 mm cover with a matching port relief. The four cover, four servo and two sensor pilots are Ø2.85 for nominal M3 screws. The housing has an open rear USB notch with 1.5 mm nominal adapter relief. Verify the physical cover, connector, wiring and motor fit. Preserve the 0.10 mm per-side grip beads.

One valid solid and one watertight mesh. Checked clearances against the compact electronics, sensor vent paths, fastener engagement, motor and moving flange. This prototype supersedes the closed volume for printing. The plate, bird and other parts are excluded.

## Straight wall and flush bridge

[Assembly](mg996r-compact.png) · [Bridge comparison](mg996r-bridge.png) · [Depth section](mg996r-z.png) · [Body STEP](mg996r-flush.step) · [Face-down STL](mg996r-flush.stl)

The 91 × 56.3 mm straight enclosure is the preferred envelope study. The following bridge is superseded by BedContact. The 1.8 mm bridge now extends 3.2 mm toward the servo to meet the rear flange at Z −3.2. The main body back is at Z 0. The original front profile and cap recess are preserved. The hub and bridge still need support when printed face down. Added volume is 229 mm³. Strength, dynamic clearance and cap fit need a physical test. This replaces the wing-side extension in e76bfd4.

The new body is one valid solid and one watertight STL, with 0.55 mm retainer gap and 0.20 mm flange gap. No static overlap with the cap, motor, wing, retainer or deck. The added material stops below the free wing outside its shoulder. The straight housing passed the same envelope checks as the rounded version. Neither is a detailed print assembly. Existing 3MF packages still contain the earlier body.

Run work/mg996r_slim.py and work/mg996r_flush.py, then work/mg996r_studio.py in Blender with CANARY_TMP pointing to the temporary canary_diam_studio folder and -- --flush. Run work/mg996r_sections.py last.

## Compact diameter renders

[91 mm depth comparison](mg996r-depth.png) and [rounded detail](mg996r-slim.png) keep the same bird and drive. The 7.1 mm rim overhangs an 85.6 mm housing with a 12 mm rear radius. A local USB surround preserves the straight adapter length.

Both envelopes passed single-solid, watertight mesh, volume, modeled component interference and vent probe checks. The rounded study leaves 1.43 mm behind the chip envelope and 0.78 mm from leads to motor. The imported sensor screws faced backwards. This study puts the heads outside the PCB and checks engagement in the 2.85 mm pilots. Earlier STEP files remain unchanged.

Render study only. The rear plate is represented by the closed back, with posts checked separately. Plate attachment, servo supports, sensor wiring and physical fits still need detailing. Four full header positions per side retain SCL 0, SDA 1 and servo 23. Run work/mg996r_slim.py with CadQuery and trimesh, then run mg996r_studio.py in Blender with CANARY_TMP set to the temporary mesh directory and -- --slim, then mg996r_captions.py --slim.

[Same-scale fronts](mg996r-studio-front.png) · [Ø92 oblique](mg996r-studio-92.png) · [Open backs](mg996r-studio-inside.png)

These are render-only CAD envelopes. The bird, servo, flush 24 mm adapter and
58.3 mm depth are unchanged. The sensor is above the servo with three upper
vents and repositioned screw posts. No separate power module is modeled.
The views omit wiring and fine support features. Colors are illustrative.

| Diameter | Full positions per row | Lead gap to motor | Closest wall gap |
| --- | --- | --- | --- |
| 116 | 7 | 5.82 | 12.85 |
| 104 | 6 | 2.29 | 6.85 |
| 96 | 5 | 0.78 | 2.85 |
| 92 | 4 | 1.29 | 0.85 |

All dimensions in mm. Wall checks exclude the through-wall adapter and posts.
The sensor cable bend, support ribs, mounting pattern and physical tolerances
need review. The current software I²C mapping uses SCL 0 and SDA 1 on the
opposite row from servo 23. All three signals fit the first four header
positions per row. The original comparison assumed SDA 21 and SCL 22.
No smaller plates were released in that study.

Rebuild with `work/mg996r_render_mesh.py` in CadQuery, set CANARY_TMP to the
canary_diam_studio directory under the system temp folder, run Blender 5.3
in background with `work/mg996r_studio.py`, then use `work/mg996r_captions.py`.

## Earlier bottom-sensor diameter study for pins-down mounting

[Compare 108, 104 and 100 mm](mg996r-diameter.png). Run `work/mg996r_diameter.py`
on the pins-down STEP. This is a packaging study only. All prints below
remain at their original diameters. Keep the 24 mm adapter, centered motor,
58.3 mm housing depth, 3.3 mm wall, 16 mm lead space and existing bird.

| Diameter | Full positions per row from USB | Lead gap to motor | Minimum component gap to wall |
| --- | --- | --- | --- |
| 108 | 7 | 1.77 | 4.85 |
| 104 | 6 | 2.29 | 2.85 |
| 100 | 5 | 2.81 | 0.85 |

Units are mm. The comparison turns the sensor sideways and shifts four closing posts. The component and post envelopes
clear in CAD. The wall gap excludes the through-wall adapter and posts.
Confirm Gravity cable exit near the lower post, wire bends, sensor vents,
mounts and back plate geometry before building. The five-position layout retains SCL 0 and SDA 1.

## Pins-down option for the original Ø116 shell

[Section and header positions](mg996r-pins-down.png) · [Retrofit](mg996r-pins-down.3mf) · [With notched top](mg996r-pins-down-with-shell.3mf) · [Assembly STEP](mg996r-pins-down.step)

Build with `work/mg996r_stack.py --pins-down` and the original 33bc853 STEP in Git history.
The 7.5 mm ring brings the housing to 58.3 mm. Use four provisional M3 × 16
low-head screws through Ø3.4 sleeves into the original Ø2.85 pilots. Reuse
the lid, rails and rotated sensor mount described below. Use the pins-down
notch geometry only. Center the 14 mm wide notch on the rear rim behind the
original opening. Cut 4.88 mm toward the front through the lip. The 16 mm
wide local flat extends 5.88 mm in from that rim. USB axis z = −53.82 mm.

The populated side faces the lid. First dry-fit with the USB adapter seated.
The 10 × 10 × 3.2 mm insulating spacer sits between the header rows on
the servo rear, centered at x = 0, y = −4. Allow 0.15 mm adhesive each side.
Verify the actual underside pads, components and case shape before bonding.
Keep adhesive off contacts. Anchor USB to the wall to relieve plugging loads.
Check cable bends and operation before any irreversible change.

- Counting from USB on both rows, the first seven positions leave 5.82 mm
  between the 16 mm jumper envelope and servo. This retains pin 23 but loses
  header access to pins 18 and 19. The [active firmware](../../work/Teensy_STCC4_Servo/Teensy_STCC4_Servo.ino)
  uses software I²C with SCL on 0 and SDA on 1. Confirm live sensor
  readings before trimming.
- Retaining nine positions leaves 0.74 mm and preserves the original hardware I²C pins.
  See the [PJRC pinout](https://www.pjrc.com/teensy/card10a_rev2_web.pdf).
- Short ends are modeled at 3 mm maximum from PCB including plastic, giving
  0.5 mm to the case. Component envelope clears the lid by 3.43 mm.
  Both layouts passed the modeled jumper clearance tests. The new printed
  parts passed mesh and plate checks. Adhesive retention and fits are untested.

## Pins-up option for the original Ø116 shell

[Rear view and section](mg996r-stack.png) · [Ring and sensor mount](mg996r-stack.3mf) · [Also print the notched shell](mg996r-stack-with-shell.3mf) · [Complete assembly](mg996r-stack.step)

This alternative reuses the Ø116 shell and back from 33bc853. Keep the old
Teensy rails intact. Skip the external collar and slotted carrier. Overall
depth rises from 50.8 to 70.8 mm with a 20 mm extension. Check wall mounting leverage before hanging.

- Remove the sensor from its old posts. Turn the mounting-hole end toward
  six o’clock and face the membrane toward the original front skin. The new
  two-post mount bonds to the inner skin between the lower guide and the
  perimeter. Post centers are x = ±7.5, y = −48.5 mm from the servo axis.
  Dry-fit the M3 × 8 screws through the board into Ø2.85 pilots first.
  The old USB opening now feeds air between the posts. Keep the old vents open.
- The USB passage now straddles the seam. Use the pre-notched top or
  remove electronics and notch the original rear rim in line with the old
  USB opening. Center a 14 mm wide cut extending 7.45 mm from the rim toward
  the front, through the lip. The ring supplies the other 1.55 mm of height.
  The local 16 mm wide chord extends 8.45 mm from the rim, removing at most
  0.55 mm of curvature. Leave the original opening intact as a vent.
  Inspect slicer supports under the two inward arms before printing.
- Fit the extension ring with USB-C behind that opening. Insert the Teensy
  with both rows of pins facing the removable lid. Test the 24 mm adapter
  from outside through the 14 × 9 passage. Center and shim it before bonding.
  Verify the 11 × 6 housing, header solder joints, 3.5 mm component envelope
  and 16 mm jumper space. Use small adhesive dots at the board edges if needed.
- Pass four provisional M3 × 30 low-head screws through the old back and new
  Ø3.4 sleeves into the original Ø2.85 pilots. Verify head depth, length and
  actual thread engagement. Use the existing back in its upright orientation.
- Rebuild with `work/mg996r_stack.py` using Git history. All three prints passed
  single-solid, manifold, package and STEP import checks. The modeled wire
  envelope has 1.93 mm to the lid. The PCB is 5 mm off the motor,
  leaving 1.5 mm below the assumed 3.5 mm components. A sequence of clear volumes connects the
  vent to the sensing area. Test actual response, connector fit, wire routing,
  mount strength and insertion by hand. The motion geometry is unchanged.

## Active MG996R inspection

[Tail and bed contact](mg996r-print.png) · [Sensor mount](mg996r-sensor.png) · [Port, cradle and cap](mg996r-details.png) · [Section views](mg996r-fit.png) · [Assembly STEP](mg996r-assembly.step) · [Neutral 3MF](mg996r-inspection.3mf) · [Checks](mg996r-validation.txt)

Run `work/mg996r.py` then `work/mg996r_details.py` and `work/mg996r_print.py` (requires Git revision 10ce28c). Use only the mg996r-prefixed outputs together.
Keep the body, wing, cap and enclosure face down as supplied. The visible
faces will take the bed texture. Inspect supports under the recessed foot.
The 9.6 mm body and 6 mm tail share a flat front with a 0.8 mm chamfer.
Compared with 10ce28c the body mesh has 2196 versus 36 mm² of direct bed
contact. The tail step is now on the back. The matched wing has a shorter
shaft and its existing Ø2.90 pilot. Use the revised top with the Ø10.6 bore
for the Ø10 drive shaft. The previous top will not fit. All ten printed
post pilots are Ø2.85 for M3. Cover and retainer clearance remains Ø3.4.

The Ø148 × 50.8 mm housing keeps the motor axis centered. Four M3 × 10 screws
enter from the rear through the ears into integral top posts. Remove the back
to service them. The bird installs from the front with the drive screw and then
the Ø10.6 cap. Its rounded lip replaces the final 1 mm of the foot and extends
0.30 mm beyond the Ø10 peg. Test the stem fit before assembly.

For M3 thread-forming screws the printed pilots are Ø2.85 and the servo ears
have Ø4.4 clearance. Test on scrap first. For screw-free installation, dry-fit
the case between the flexible ribs (0.10 mm interference each side). Seat both
ears on the posts and bond to the fixed central lands. Keep glue away from
the fingers and shaft. Test retention under load before relying on glue alone.

The KEAcvise MG996R study uses the [TowerPro family envelope](https://towerpro.com.tw/product/mg996r/)
of 40.7 × 19.7 × 42.9 mm. Verify 49 × 10 mm hole spacing, 10 mm shaft offset,
ear height, 25T Ø6 spline, M3 × 7 center screw, usable thread depth and case
clearance on the actual unit. Test a socket coupon before loading the bird.
Use a separately regulated servo supply with common ground and verify peak current.

### Inline USB and retrofit for the existing shell

Ian measured 24 mm from PCB edge to USB-C face and an 11 × 6 mm adapter.
The 14 × 9 mm passage leaves 1.5 mm per side to center and bond the housing.
The assumed jack axis is centered at x = 0, z = −18. Verify it on hardware.

**New print** — Use the Ø148 shell and its matching back together. The
adapter sits flush at six o’clock. The PCB ends 1.86 mm from the servo
cradle envelope. Insert the adapter from outside, align it to the seated
Teensy, test a cable and shim the bonding gap before gluing. Inspect plate
edge clearances and brim settings before slicing. No retrofit parts required.

**Reuse the Ø116 shell from 33bc853** — Print the [two-part retrofit](mg996r-teensy-retrofit.3mf).
See [installed sections](mg996r-teensy-retrofit.png), [carrier STL](mg996r-teensy-retrofit.stl),
[collar STL](mg996r-usb-collar.stl), [carrier STEP](mg996r-teensy-retrofit.step)
and [collar STEP](mg996r-usb-collar.step). The curved collar extends 15.99 mm
past the original USB flat. The adapter sits flush with its outer end.
Run `work/mg996r_retrofit.py` after the main generator with Git history available.

1. Before cutting, check the adapter slides through the printed collar. Confirm
   the old rails are 31 × 2.6 mm on 20.8 mm centers. Remove the electronics.
2. Use the curved saddle as a template centered on the original port.
   Enlarge the opening through the inner pad to 14 × 9 mm. Trim the old guides
   evenly to 3 mm above the inner face. Avoid levering on the front skin.
3. Dry-fit the carrier with the longer rails toward USB-C. Its underside slots
   are 31.6 × 3.2 × 3.6 deep. Confirm the board seats and the plug fully engages.
   The stubs locate the carrier. Bond the carrier to the deck and the saddle to
   the outside wall. Center and shim the adapter before bonding it in the collar.
4. The previous STEP with simulated cuts clears the carrier, PCB, wire volume
   and measured adapter envelope. Nominal stubs have 0.3 mm side and 0.6 mm
   depth clearance. Both retrofit solids passed STEP reimport and watertight
   mesh checks. Printed fit, connector engagement and adhesive strength need testing.

### Sensor and back plate

USB-C exits at six o’clock. Use the matching top and back with diagonal posts.
The left wall has three 2.2 × 8 slots opening over the sensor face. The PCB
left edge is 2.7 mm inboard of the inner wall along the horizontal axis.
The [DFRobot drawing](https://dfimg.dfrobot.com/wiki/24074/SEN0678_gravity-stcc4-co2-sensor_dimension_V1.0.pdf)
gives 15 mm hole spacing. The 3.5 mm edge inset is scaled from the drawing.
Check actual holes before fitting the provisional M3 × 8 screws from the rear
through assumed Ø3.4 clearances into Ø2.85 pilots in the two Ø6 posts.
Check the Gravity plug and cable bend beside the servo before assembly.
Keep the membrane, isolation cuts and air paths clear. Verify response on hardware.

Check supports and print orientation before slicing.

## Previous SG90 inspection views

| View | What it proves digitally | Remaining gate |
| --- | --- | --- |
| [Flush perch and air passages](flush-perch-sensor-air.png) | The perch ends flush with the leg. All three slots reach above the modeled sensor face at z=35 mm. | Keep glue and wires clear and test sensor response after assembly. |
| [Short plain body-drive peg](direct-servo-short-peg.png) | The former long stem, toe arcs, decorative nub, counterbore, loose cap, and pick notch are absent. The body now ends in a flat Ø6.0 × 1.2 mm hollow peg with an open Ø4.3 mm screw-head/driver tunnel. | Measure the SG90 spline, included screw, driver access, and printed wall strength. |
| [Direct-servo screw load path](direct-servo-screw-load-path.png) | The front-loaded Ø4.0 mm head bears at `z=-2.60` on a finite 0.80 mm land just above the spline; only the Ø2.0 mm shank continues into the servo. | Measure the actual screw head, under-head length, tapped depth, driver, and spline output. |
| [Body-drive and free-wing sections](direct-servo-short-peg-section.png) | The body is driven directly at base center while the keyless wing remains a separate, unclamped shoulder part. The 61-pose exact BRep minimum is 10.028 mm with zero complete-body overlap. | Print-test the body web, Ø6.0/Ø4.3 peg wall, stops, wear, and balance. |
| [Clean circular base face](enclosure-clean-face-concept.png) | The flat Ø105 visible face has one exterior opening: the centered Ø7.6 drive bore. The active bird is shown at true height and may overhang the base. | Confirm the exterior aesthetic and physical bird/deck relationship. |
| [Clean-face axial and airflow sections](enclosure-clean-face-section.png) | The Ø14 reinforcement stays buried, the moving root flange retains a 0.20 mm deck gap, and three concealed 2.2 × 8 mm perimeter slots replace the top vents. | Measure SEN0678 populated height, cable exit, airflow needs, and membrane clearance. |
| [Enclosure overview](enclosure-concept-overview.png) | Combines the clean face with the unchanged underside packing study. | Verify all real hardware and assembly access. |
| [Enclosure underside](enclosure-underside-concept.png) | Shows SG90, Teensy/header-wire keepout, SEN0678, USB-C side opening, power keepout, four enclosure fasteners, two drywall keyholes, and two command-strip guides. | Verify hardware envelopes, wall hardware, adhesive SKU, wiring, and retention. |
| [Countersunk round wing pivot](wing-pivot-countersunk-retainer.png) | The archived key/lug/keyway are removed in favor of a round Ø7 shaft, circular Ø7.6 bore, Ø2.9 receiving pilot, Ø3.4 retainer pass-through, and a no-clamp circular retainer. | Select and coupon-test the actual screw, countersink, receiving pilot, and running fit. |
| [Ø110-to-Ø105 packing comparison](enclosure-diameter-comparison.png) | The Ø105 study retains the modeled electronics and Dupont-routing envelopes used by the generator. | Confirm the real components and cable bend radii. |
| [Larger free-wing comparison](larger-wing-before-after.png) | The visible wing profile is 8% larger about its unchanged shoulder center while the pivot hardware remains unscaled. | Physical balance, appearance, and servo-load testing. |

## Current mechanical checkpoint

- The servo axis, Ø7 body shaft, Ø7.6 enclosure support bore, and active bird
  foot point `(-1, -42.6)` are coaxial at the geometric center of the base.
- The archived body, hidden web, rear shaft, and short peg are one printable
  driven solid. The plain peg runs from `z=0.6` to `z=1.8`, is Ø6.0 mm outside,
  and keeps the Ø4.3 mm screw-head/driver tunnel open with 0.85 mm radial wall.
- The screw loads from the bird/front side. Its underside bears 0.90 mm ahead
  of the provisional spline tip on a 0.80 mm printed land; head/body contact is
  zero-distance, head/servo overlap is zero, and the modeled bearing annulus is
  approximately 8.77 mm².
- The enlarged wing remains free on its independent round shoulder bearing.
  The 61-pose ±15° sweep reports an exact 10.028 mm BRep minimum and
  0.000000 mm³ complete-body/wing overlap. A zero AABB screen is inconclusive.
- The enclosure face is a flat Ø105 disc with only the centered Ø7.6 opening.
  There are no raised support pads, visible rear recess, or top-face sensor
  slots. The Ø14 support is internal, and the authored root-flange/deck gap is
  0.20 mm.
- Three concealed 2.2 × 8 mm perimeter slots provide a provisional SEN0678
  airflow path. The flush USB-C wall opening and internal electronics layout
  remain.
- Thread-forming/receiving holes and clearance holes remain distinct: the
  current wing concept uses a Ø2.9 receiving pilot and Ø3.4 pass-through.

## CAD and validation files

- [Bird/body assembly STEP](foot-pivot-concept.step)
- [Integral body-drive STEP](foot-pivot-integral-body-drive.step)
- [Free-wing STEP](foot-pivot-free-wing.step)
- [Foot-pivot validation report](foot-pivot-validation.txt)
- [Enclosure STEP](enclosure-concept.step)
- [Enclosure validation report](enclosure-validation.txt)
- Sources: [`work/foot_pivot_concept.py`](../../work/foot_pivot_concept.py) and
  [`work/enclosure_concept.py`](../../work/enclosure_concept.py)

## Packaging status

The [neutral inspection plate](canary-direct-servo-printable-set.3mf) includes
the flush perch and raised side slots. The prior six-object colored 3MF,
white-button part, long-peg renders, and padded/recessed-base render are retained
as historical artifacts under
[`context/historical-artifacts/long-peg-and-padded-base/`](../../context/historical-artifacts/long-peg-and-padded-base/).
They are not current print inputs and are outside the live gallery.

The package contains five separate objects without material or color records.
Review orientation and supports before slicing.
