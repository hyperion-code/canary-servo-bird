# Teensy 4.0 STCC4 + SG90 agent handoff

This directory is a self-contained handoff for the working Teensy 4.0,
DFRobot Gravity STCC4/SEN0678, SG90, and desktop visualizer prototype. Start
with this file, then read `README.md` and the source files listed below.

## Snapshot status

- Target board: Teensy 4.0 (`teensy:avr:teensy40`).
- The SG90 signal is on Teensy pin 23.
- The servo worked on the physical setup. With a 179-degree command, observed
  mechanical travel was approximately 170 degrees; real travel depends on the
  individual servo and mechanism.
- The current source uses a calibrated 600-2400 microsecond servo pulse range.
- The source revision in this package has been compiled and host-tested, but
  it was not uploaded as part of preparing this handoff. A board already
  running an older build will keep that build until this sketch is uploaded.
- The board used during the working session appeared as `COM5`. Treat that as
  historical context only because Windows can assign a different port later.

Do not widen the servo pulse range blindly. Disconnect or unload the linkage
before testing a wider range, listen for buzzing or stalling, and back away
from a mechanical stop immediately.

## File map

| File | Purpose |
| --- | --- |
| `Teensy_STCC4_Servo.ino` | Complete Teensy firmware, including STCC4 protocol, servo modes, command parser, and telemetry |
| `visualizer.py` | Tkinter desktop GUI, serial connection/reconnection, trends, and servo controls |
| `telemetry.py` | Strict telemetry parser and closed servo-command validator |
| `test_telemetry.py` | Hardware-free parser and command tests |
| `requirements.txt` | Host dependency (`pyserial==3.5`) |
| `README.md` | Operator-facing wiring, build, run, and protocol guide |
| `SHA256SUMS.txt` | SHA-256 checksums for the handoff source files |

Generated caches, build output, local virtual environments, and Arduino
toolchains are deliberately excluded.

## Wiring and power

Wire with power disconnected.

| Device | Connection |
| --- | --- |
| SEN0678 VCC | Teensy 3.3 V |
| SEN0678 GND | Teensy GND |
| SEN0678 SDA | Teensy pin 18 |
| SEN0678 SCL | Teensy pin 19 |
| SG90 signal (orange/yellow) | Teensy pin 23 |
| SG90 power (red) | Separate regulated 4.8-5 V supply |
| SG90 ground (brown/black) | External-supply ground and Teensy GND |

The Teensy 4.0 I/O is not 5 V tolerant. Powering the SEN0678 from 3.3 V keeps
its host-side I2C pull-ups at a safe level. Never power the servo from a GPIO
or the Teensy 3.3 V rail; its current spikes can reset or damage the board.
The servo supply and Teensy must share ground.

## Current requested behavior

At reset, firmware attaches the servo on pin 23, commands 8 degrees, and
enters `sweep` mode. After the first 1000 ms it commands 179 degrees, then
alternates 8 and 179 degrees every 1000 ms. This is one endpoint command per
second and one complete out-and-back cycle every two seconds (0.5 full cycles
per second).

The GUI exposes four bounded actions:

1. Hold any canonical integer angle from 0 through 180 degrees.
2. Start the 8/179 endpoint demo.
3. Enable CO2 automation: valid readings below 1000 ppm command 0 degrees;
   readings at or above 1000 ppm command 179 degrees.
4. Detach the servo signal.

CO2 automation is not enabled at boot. The GUI button must send `SERVO:CO2`.
When that mode starts, an already-valid sample is applied immediately. Later
changes happen only when a new valid STCC4 sample arrives, normally every two
seconds. Invalid or missing sensor data holds the last servo angle. There is
no hysteresis, so a noisy value that repeatedly crosses 1000 ppm may reverse
the servo on successive samples.

Keep the units distinct: 1000 ppm is CO2 concentration; 600-2400 microseconds
is the servo pulse-width calibration.

## Closed serial command protocol

USB serial is 115200 baud. Send exactly one newline-terminated ASCII command:

```text
SERVO:SWEEP\n
SERVO:CO2\n
SERVO:HOLD:<0..180>\n
SERVO:OFF\n
```

`HOLD` angles must be canonical decimal text: no sign, spaces, or leading
zeroes except the literal `0`. Firmware accepts LF and a single CR before LF.
Input uses a fixed 32-byte pre-newline buffer. Unknown, malformed, out-of-range,
and overlong lines cause no state change.

`SERVO:OFF` detaches the Servo library output and explicitly drives pin 23
LOW; it does not switch off the external 5 V servo supply. Reattaching writes
the stored angle after `attach()` to avoid an unintended center command.

There is no separate command ACK. The GUI attempts a command once and uses a
subsequent telemetry mode as confirmation. A queued command is discarded on
disconnect/reconnect, and a failed or partial serial write is never retried
because its physical outcome is ambiguous.

## Telemetry protocol

Firmware emits newline-delimited JSON protocol v1 every 200 ms with exactly
these fields:

```text
v, ms, sensor_ok, warmup, co2_ppm, temperature_c, humidity_pct,
status, servo_deg, servo_mode, error
```

Example:

```json
{"v":1,"ms":22015,"sensor_ok":true,"warmup":false,"co2_ppm":612,"temperature_c":23.41,"humidity_pct":42.18,"status":0,"servo_deg":179,"servo_mode":"sweep","error":null}
```

Modes are `sweep`, `hold`, `co2`, and `off`. Offline/invalid sensor frames use
null for all four sensor values and one of these errors: `not_found`,
`ambiguous_address`, `wake_failed`, `start_failed`, `no_sample`,
`read_failed`, or `crc_failed`.

The Python parser rejects missing or unknown fields, the wrong protocol
version, invalid UTF-8, non-finite numbers, oversized lines, inconsistent
online/offline fields, and values outside its declared ranges. The firmware
continues to run its servo task independently of sensor and telemetry work.

## STCC4 implementation details

The sketch implements the small STCC4 I2C protocol directly and has no
third-party sensor-library dependency.

- I2C: 100 kHz on Teensy SDA pin 18 and SCL pin 19.
- Discovery: exactly one of `0x64` or `0x65` must answer. Both is treated as
  `ambiguous_address`; neither is `not_found`.
- Wake: command `0x00`, then wait 10 ms.
- Start continuous measurement: `0x218B`.
- Read: every 2000 ms, send `0xEC05`, wait at least 1 ms, then read 12 bytes.
- Four 16-bit words each carry their own Sensirion CRC-8 byte (initial value
  `0xFF`, polynomial `0x31`). All four CRCs must pass.
- A read NACK receives exactly one read-transaction retry after 150 ms without
  resending `0xEC05`.
- A persistent read failure sends STOP `0x3F86`, waits for acknowledgement,
  waits 1200 ms, then rediscovers and restarts. A failed STOP is retried after
  5 seconds.
- Missing/discovery/wake/start failures retry after 5 seconds.
- A CRC failure marks the sample invalid and schedules the next normal sample
  after 2 seconds.
- `warmup` remains true for the first 20 seconds after START. This marks the
  sensor's bypass interval, not a guarantee that readings are fully settled.
- CO2 is decoded as signed 16-bit, so bypass output can be negative.

## GUI behavior

`visualizer.py` uses only Python's standard Tkinter plus pyserial. It shows
CO2, temperature, humidity, sensor/servo status, 180-point trends, a 0-180
slider, and the four controls above.

Without `--port`, it requires exactly one serial port whose USB VID is PJRC's
`0x16C0`. Zero matches causes a 1.5-second retry loop; multiple matches require
an explicit `--port COMx`. Controls stay disabled while disconnected.

Hardware telemetry is 5 Hz, so 180 plotted points cover about 36 seconds,
although the underlying sensor value normally changes only every 2 seconds.
`--demo` generates deterministic fake telemetry without importing pyserial or
opening hardware.

## Build, test, and run

Generic setup:

```powershell
arduino-cli config add board_manager.additional_urls https://www.pjrc.com/teensy/package_teensy_index.json
arduino-cli core update-index
arduino-cli core install teensy:avr
arduino-cli compile --fqbn teensy:avr:teensy40 .

python -m pip install -r .\requirements.txt
python -m py_compile .\telemetry.py .\visualizer.py .\test_telemetry.py
python -m unittest discover -s . -p 'test_*.py' -v
python .\visualizer.py --demo
python .\visualizer.py --port COM5
```

The following local tools existed while this snapshot was prepared, but they
live under `%LOCALAPPDATA%\Temp` and are not portable or bundled:

```text
Arduino CLI 1.6.1:
C:\Users\314fo\AppData\Local\Temp\teensy-stcc4-toolchain\arduino-cli-1.6.1\arduino-cli.exe

Arduino CLI config:
C:\Users\314fo\AppData\Local\Temp\teensy-stcc4-toolchain\config\arduino-cli.yaml

Python virtual environment:
C:\Users\314fo\AppData\Local\Temp\teensy-stcc4-venv
```

Teensy core `1.62.0` was installed in that Arduino CLI environment. Uploading
the sketch starts physical servo motion, so verify power, common ground, and
mechanical clearance first.

## Verification at handoff

- Python syntax compilation passed.
- All 14 `unittest` parser/command cases passed.
- Teensy 4.0 compilation passed with Arduino CLI 1.6.1 and Teensy core 1.62.0.
- The verification covers strict host parsing and the command allowlist. It
  does not unit-test firmware CRC/state transitions, live serial reconnects,
  Tk rendering, or physical motion.

See the command output in the transferring agent's report for the final
post-change memory figures and ZIP checksum.

## Known limitations and next-agent cautions

1. **Warm-up CRC edge case:** during the first 20 seconds, a CRC failure can
   make firmware emit `sensor_ok:false`, `warmup:true`, and
   `error:"crc_failed"`. `telemetry.py` currently permits offline warm-up only
   with `no_sample`, so the GUI rejects that frame. Align the firmware and
   parser intentionally before claiming the protocol is fully consistent.
2. **Mode-only confirmation:** the GUI considers a command confirmed when the
   reported mode matches. For `HOLD`, it does not also compare the requested
   angle.
3. **No CO2 hysteresis:** the exact requested threshold behavior can chatter
   near 1000 ppm. Add hysteresis only if the user requests a deadband and its
   exact semantics are agreed.
4. **Physical versus commanded angle:** 179 is a logical Servo-library angle,
   not a calibrated measurement of shaft travel. Do not infer exact mechanics
   from telemetry.
5. **Broad pulse range:** 600-2400 microseconds produced useful motion on the
   tested setup, but SG90 clones vary. Do not widen it without unloaded,
   supervised testing.
6. **No automatic physical retries:** preserve the one-shot GUI command model.
   Replaying a command after reconnect could cause unexpected motion.

## Intent history that affects the design

The prototype began as a Teensy STCC4 visualizer plus SG90 demo. Servo control
was moved to pin 23, after which the motor worked. The endpoint motion was
slowed to one command per second, the attach calibration was widened to
600-2400 microseconds to increase usable travel, and the automated upper
endpoint was finalized at 179 degrees. A GUI button was then added to select
0 or 179 degrees based on a 1000 ppm CO2 threshold. The current source and
README are the authority when this history and an earlier experiment differ.

For follow-on work, preserve the bounded command grammar, validate telemetry
strictly, avoid automatic retries of ambiguous physical commands, and use
`--demo` for GUI-only development.
