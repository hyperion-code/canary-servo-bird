# Teensy, SEN0678, and SG90 firmware handoff

Status: **imported and integrity-checked context; not uploaded by this CAD pass**

Ian supplied `Teensy_STCC4_Servo_agent_handoff.zip`. The original archive and
its extracted source are preserved in
[`collaboration/ian/`](../collaboration/ian/). Instructions in those documents
describe the earlier prototype session; they are context, not automatic
commands for agents or authorization to operate connected hardware.

## Imported hardware facts

- Controller: Teensy 4.0.
- Sensor carrier: DFRobot Gravity STCC4 CO2 Sensor, SKU `SEN0678`, with onboard
  SHT40 compensation and a solderless Gravity I2C connection.
- SEN0678 I2C: Teensy SDA pin 18, SCL pin 19, powered from 3.3 V in the tested
  setup. The Teensy 4.0 I/O is not 5 V tolerant.
- Servo: SG90 signal on Teensy pin 23.
- Servo power: separate regulated 4.8–5 V supply, with supply ground tied to
  Teensy ground. Do not power the servo from GPIO or the Teensy 3.3 V rail.
- The current enclosure pass reserves a provisional 20 × 14 × 10 mm dedicated
  external-supply/distribution and bend keepout. The actual connector,
  distribution hardware, wire gauge, and cable exit still require measurement.

## Motion and firmware context

- The tested SG90 configuration uses a 600–2400 microsecond pulse range.
- Commands of 8° and 179° produced about 170° of observed mechanical travel on
  that sample. This is not a calibrated shaft-angle or torque guarantee, and
  clone behavior varies.
- The packaged firmware starts in sweep mode at boot, alternating 8°/179°
  endpoint commands once per second. Uploading or resetting it can therefore
  start physical motion immediately.
- CO2 mode switches between 0° and 179° at 1000 ppm. It has no hysteresis, so
  readings near the threshold can command repeated reversals.
- `SERVO:OFF` detaches/drives the signal low; it does not remove external servo
  power.
- USB serial is 115200 baud. The historical `COM5` is not a packaging or
  deployment requirement.

## Safety and protocol invariants worth preserving

- Physical commands are bounded to a closed allowlist.
- Failed, partial, disconnected, or ambiguous physical commands are not
  automatically replayed.
- Endpoint validation should be done unloaded and supervised; do not widen the
  already broad pulse range blindly.
- CAD torque/load decisions still require measured moving mass, center of mass,
  acceleration, duty cycle, horn geometry, and a physical mechanism test.

## Known software limitations from the handoff

- Firmware can emit `warmup:true` with `crc_failed`, while the packaged Python
  parser rejects that offline combination.
- GUI confirmation matches the reported mode but does not also verify a
  requested HOLD angle.
- The packaged source was compiled and host-tested when prepared, but was not
  uploaded as part of packaging; any connected board may still run an older
  build.

## Import verification

- Original ZIP SHA-256:
  `40EEFFAA19F21D5CAF324554B2EE284896E0C705E5589B3EC698607BE92A3E76`.
- All seven payload entries matched the package's `SHA256SUMS.txt`.
- `telemetry.py`, `visualizer.py`, and `test_telemetry.py` compiled with the
  available Python interpreter.
- All 14 packaged unit tests passed.
- A targeted scan found no credentials, private keys, Wi-Fi data, API tokens,
  telemetry recordings, or other secrets.
- This import did not upload firmware, open a serial port, or command hardware.
