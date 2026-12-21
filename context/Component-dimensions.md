# Component dimensions and unresolved hardware

These dimensions are for concept packaging only unless the exact physical part
is identified. Clone SG90s, breakout boards, headers, and USB adapters vary.

## DFRobot Gravity STCC4 carrier (SEN0678)

`STCC4` is a real Sensirion CO2 sensor, not a mistaken reference to SCD4x.
The bare 8-pad LGA package is **4.0 ±0.15 × 3.0 ±0.15 × 1.17 ±0.15 mm** and is
intended for reflow soldering. Its top membrane must remain exposed and must not
be covered, wetted, or glued. Sensirion recommends external temperature and
humidity compensation, commonly with an SHT4x.

Source: [Sensirion STCC4 datasheet](https://sensirion.com/media/documents/6AED4B15/69295E41/CD_DS_STCC4_D1.pdf)

The imported working prototype identifies the exact solderless carrier as the
**DFRobot Gravity STCC4 CO2 Sensor, SKU SEN0678**. DFRobot's official dimension
drawing specifies a **32 × 22 mm**, two-layer PCB with **1.6 mm** board
thickness. The populated height and connector/cable envelope are not specified
by that drawing and still require measurement. The board includes an SHT40 and
a perforated thermal-isolation region; do not obstruct the yellow STCC4 membrane
or bridge the thermal cutout with a clamp or glue.

Sources: [DFRobot product page](https://www.dfrobot.com/product-3098.html),
[DFRobot wiki](https://wiki.dfrobot.com/sen0678), and
[official dimension drawing](https://dfimg.dfrobot.com/wiki/24074/SEN0678_gravity-stcc4-co2-sensor_dimension_V1.0.pdf).

The current Ø105 × 40 mm enclosure pass uses the official **32 × 22 × 1.6 mm**
PCB outline plus a visibly provisional populated-height keepout. The actual
populated height, Gravity connector/cable exit, and clamp geometry still require
measurement before the carrier or ventilation layout can be finalized.
The current geometry removes the four top-face vent slots and instead uses
three provisional **2.2 × 8 mm concealed perimeter-wall slots** near the
sensor sector so the flat visible face remains unbroken. Their effectiveness
and clearance still require physical airflow and hardware testing.

**Concept rule:** expose the sensing and thermal-isolation region to airflow,
provide a removable carrier strategy, and leave a cable-bend volume. Do not
finalize mounting holes, populated height, or clamp locations from the outline
alone.

## TowerPro SG90

TowerPro publishes a nominal **23 × 12.2 × 29 mm** body envelope. Its fuller
dimension table lists 30.3 mm overall including output, 22.7 mm body length,
27 mm upper-case height, 12.2 mm width, 32.3 mm across the mounting ears, and
17 mm lower-body height.

Source: [TowerPro SG90 manufacturer page](https://towerpro.com.tw/?product=sg90-7)

The manufacturer page does not reliably specify the ear-hole spacing, hole
diameter, spline, or included horn. A secondary drawing suggests approximately
2.2 mm mounting holes on roughly 29 mm centers, but clones and kits vary.

Source: [secondary SG90 body/horn drawing](https://www.auselectronicsdirect.com.au/assets/brochures/TA0132.pdf)

**Concept rule:** use a **32.3 × 12.2 × 30.3 mm** placeholder and slotted or
case-clamping mounts rather than fixed assumed hole locations.

The active direct-drive visualization uses an explicitly provisional 20-tooth
Ø4.8/Ø4.2 mm spline envelope and 0.12 mm nominal profile clearance. Its
included-screw proxy is Ø4.0 mm at the head and Ø2.0 mm at the shank. The screw
loads from the bird/front side through a straight Ø4.3 mm head/driver tunnel;
its underside bears at `z=-2.60` on a 0.80 mm printed land, 0.90 mm ahead of
the provisional spline tip. The integral body uses a distinct Ø2.2 mm shank
clearance bore, and only the shank enters the servo. The modeled screw-tip to
pilot-floor clearance is 0.30 mm. The active exterior feature is a plain, flat
Ø6.0 × 3.0 mm hollow peg from `z=0.6` to `z=3.6`; the tunnel remains open and
leaves a 0.85 mm radial printed wall. The former long stem, toe arcs,
decorative nub, button, counterbore, interference plug, and pick notch are absent. These are concept
values, not TowerPro-sourced dimensions. Measure the exact servo output, screw,
driver, socket, and printed access wall before production.

## Teensy 4.0 and header-wire clearance

PJRC's official board outline is **35.56 × 17.78 × 1.57 mm**. The two 14-hole
side rows are on 2.54 mm pitch, with 0.965 mm finished holes.

Sources: [PJRC dimensions](https://www.pjrc.com/teensy/dimensions.html),
[official Teensy 4.0 drawing](https://www.pjrc.com/teensy/dimensions_teensy40.png),
and [Teensy 4.0 product page](https://www.pjrc.com/store/teensy40.html).

PJRC's recommended 14-pin header has a 5.84 mm mating length, 2.54 mm insulator,
2.41 mm solder tail, and 10.80 mm overall contact length. A bare Teensy still
requires soldering; no-solder wiring implies a pre-headered Teensy or another
carrier.

Sources: [PJRC header page](https://www.pjrc.com/store/header_14x1.html) and
[header dimensions](https://www.mouser.com/en/ProductDetail/Amphenol-FCI/68000-214HLF).

**Concept rule:** reserve **18–20 mm** below the board as a provisional female
Dupont housing and wire-bend keepout. Replace it only after measuring the actual
header direction and wire exit.

## Micro-USB to USB-C adapter

The likely electrical arrangement is Micro-B male at the Teensy and USB-C female
at the enclosure wall, but a rigid dongle and a panel-mount cable have radically
different envelopes. Examples range from a roughly 22 × 12 × 5.9 mm rigid
adapter to a cable assembly with a 28 mm USB-C flange and more than 40 mm depth.

Examples: [rigid adapter](https://www.bytecable.com/product/usb-cable-29/) and
[panel-mount cable drawing](https://cdn-shop.adafruit.com/product-files/4056/4056_PCM-A-003_TYPE_C_F-MICROUSB_B_M_30cm_SCREW.pdf).

**Concept rule:** show only a schematic housing and strain-relief keepout marked
`EXACT ADAPTER REQUIRED`. Do not finalize the glued side pocket from these
examples.

## Required measurements before production CAD

1. SEN0678 populated height, connector location/cable bend, thermal-isolation
   keepout, and any usable mounting features.
2. Actual SG90 body, spline form/output height, included screw head/shank/length,
   driver access, ear holes, desired travel, and external 4.8–5 V
   supply/power-distribution hardware.
3. Teensy header population and which side the Dupont housings occupy.
4. Exact USB adapter or cable, including flange, plug housing, cable exit, and
   insertion/removal clearance.
