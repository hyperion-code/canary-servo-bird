# Teensy 4.0 STCC4 + SG90 visualizer

This sketch reads a DFRobot Gravity STCC4 CO2 sensor (SEN0678), emits strict
newline-delimited JSON over USB serial, and starts by alternating an SG90
between 8 and 179 degrees once per second on Teensy pin 23. Sensor work,
telemetry, servo motion, and bounded serial-command parsing are independent
tasks; sensor discovery, warm-up, or a bad frame does not pause the endpoint
sequence.

The sketch talks to STCC4 directly, so no third-party Arduino library is
required. It accepts only the module's two documented I2C addresses (`0x64` and
`0x65`) and refuses an ambiguous setup where both respond. All four STCC4 words
must pass Sensirion CRC-8 before a reading is marked valid.

## Wiring

Disconnect power while wiring.

| Device | Device pin/wire | Teensy or supply connection |
| --- | --- | --- |
| SEN0678 | VCC | Teensy **3.3 V** |
| SEN0678 | GND | Teensy GND |
| SEN0678 | SDA | Teensy pin 18 (SDA) |
| SEN0678 | SCL | Teensy pin 19 (SCL) |
| SG90 | Signal (orange/yellow) | Teensy pin 23 |
| SG90 | Power (red) | Separate regulated 4.8-5 V supply |
| SG90 | Ground (brown/black) | External-supply GND **and** Teensy GND |

Important electrical limits:

- Power the SEN0678 from 3.3 V. Its host-side I2C pull-ups follow module VCC,
  and Teensy 4.0 pins are not 5 V tolerant.
- Do not power the SG90 from the Teensy 3.3 V pin. Servo current spikes can
  brown out or damage the board. Use a suitable external supply and join the
  grounds.
- The servo is commanded directly between 8 and 179 degrees. Confirm the
  mechanism can tolerate repeated full-range motion.

## Firmware behavior

- USB serial: 115200 baud, default Teensy USB Serial mode
- Servo signal: pin 23, calibrated for 600-2400 us pulses
- Endpoint demo: alternating 8 and 179 degrees every 1000 ms
- CO2 auto mode: valid readings at or above 1000 ppm command 179 degrees;
  readings below 1000 ppm command 0 degrees; invalid data holds the last angle
- Sensor: detects exactly one of `0x64`/`0x65`, reads every 2 seconds
- Telemetry: current sensor state, servo angle, and servo mode every 200 ms
- Warm-up: telemetry reports `"warmup": true` during the STCC4's documented
  20-second bypass interval; this does not imply the reading is fully settled
- Retry: a missing or disconnected sensor is retried every 5 seconds while the
  servo task continues
- Recovery: after a persistent read failure, firmware issues STOP, waits the
  required 1200 ms, and only then performs a clean sensor initialization

Each line uses protocol version 1 and contains these exact fields:

```json
{"v":1,"ms":22015,"sensor_ok":true,"warmup":false,"co2_ppm":612,"temperature_c":23.41,"humidity_pct":42.18,"status":0,"servo_deg":179,"servo_mode":"sweep","error":null}
```

Invalid/offline samples use `null` for all four sensor values and an error code:
`not_found`, `ambiguous_address`, `wake_failed`, `start_failed`, `no_sample`,
`read_failed`, or `crc_failed`. CO2 is decoded as the signed 16-bit value
specified by the STCC4 protocol, so bypass/warm-up output may be negative.

## Servo controls

The firmware accepts only these newline-terminated ASCII commands:

| Command | Effect |
| --- | --- |
| `SERVO:SWEEP` | Attach and alternate between 8 and 179 degrees every 1000 ms |
| `SERVO:HOLD:0` through `SERVO:HOLD:180` | Attach and hold that exact angle |
| `SERVO:CO2` | Attach and select 0/179 degrees from the 1000 ppm threshold |
| `SERVO:OFF` | Detach the signal output; external servo power remains present |

Angles must be canonical decimal integers with no sign, spaces, or leading
zeroes. Input is held in a fixed 32-byte buffer. Unknown, malformed, out-of-range,
and overlong lines are discarded with no physical action. Firmware does not
queue or automatically retry servo commands. The resulting `servo_mode` is
`"sweep"`, `"hold"`, `"co2"`, or `"off"` in the next telemetry frame.

## Build

Install Arduino CLI or Arduino IDE, add PJRC's Boards Manager URL, and install
the Teensy platform. The board identifier is `teensy:avr:teensy40`.

```powershell
arduino-cli config add board_manager.additional_urls https://www.pjrc.com/teensy/package_teensy_index.json
arduino-cli core update-index
arduino-cli core install teensy:avr
arduino-cli compile --fqbn teensy:avr:teensy40 .
```

Uploading starts physical servo motion. Review the wiring and compile result,
then use Arduino IDE/Teensy Loader or the corresponding CLI upload command.

## Visualizer and tests

`visualizer.py` is a Tk GUI with the same bounded servo controls, including a
CO2 automation button. It does
not expose arbitrary serial text, pins, or commands. Use fake data to check the
interface without touching hardware:

```powershell
python .\visualizer.py --demo
```

For a connected Teensy, install the single host dependency and either let the
GUI find one PJRC serial port or name it explicitly:

```powershell
python -m pip install -r .\requirements.txt
python .\visualizer.py
python .\visualizer.py --port COM7
```

Run the protocol/parser tests without hardware:

```powershell
python -m unittest -v
```
