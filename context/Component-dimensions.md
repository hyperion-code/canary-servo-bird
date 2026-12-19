# Component dimensions and unresolved hardware

These dimensions are for concept packaging only unless the exact physical part
is identified. Clone SG90s, breakout boards, headers, and USB adapters vary.

## Sensirion STCC4

`STCC4` is a real Sensirion CO2 sensor, not a mistaken reference to SCD4x.
The bare 8-pad LGA package is **4.0 ±0.15 × 3.0 ±0.15 × 1.17 ±0.15 mm** and is
intended for reflow soldering. Its top membrane must remain exposed and must not
be covered, wetted, or glued. Sensirion recommends external temperature and
humidity compensation, commonly with an SHT4x.

Source: [Sensirion STCC4 datasheet](https://sensirion.com/media/documents/6AED4B15/69295E41/CD_DS_STCC4_D1.pdf)

The no-solder/Dupont requirement therefore implies a carrier or evaluation
board that has not yet been identified:

- Sensirion's [SEK-STCC4 evaluation kit](https://sensirion.com/products/catalog/SEK-STCC4-evaluation-kit)
  includes an STCC4, SHT4x, cable, and jumpers, but its board outline is not
  published on the product page.
- SparkFun's assembled STCC4/SHT40 Qwiic board has an official
  **25.4 × 25.4 mm** drawing and four 4-40 mounting holes. This is one possible
  board, not an assumption about the user's hardware. See the
  [hardware overview](https://docs.sparkfun.com/SparkFun_CO2_Sensor_STCC4_SHT40_Qwiic/hardware/hardware%20overview)
  and [dimension drawing](https://docs.sparkfun.com/SparkFun_CO2_Sensor_STCC4_SHT40_Qwiic/assets/files/SparkFun_Qwiic_CO2_Sensor_STCC4-a1ba1bd7235e0a2206540418842ddb1f.png).

**Concept rule:** show a clearly labeled, unidentified sensor-board keepout and
vent zone. Do not finalize mounting holes or place glue over the sensing path.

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

1. Exact STCC4 carrier/evaluation board SKU or a photo with calipers.
2. Actual SG90 body, spline/horn, ear holes, and desired travel.
3. Teensy header population and which side the Dupont housings occupy.
4. Exact USB adapter or cable, including flange, plug housing, cable exit, and
   insertion/removal clearance.
