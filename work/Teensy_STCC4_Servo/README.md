# Canary firmware for Teensy 4.0

Use [this sketch](Teensy_STCC4_Servo.ino) and its three headers. The older
sketch in the [archived handoff](../../collaboration/ian/Teensy_STCC4_Servo/)
uses different pins and boots into sweep. Its USB visualizer still works
with the current firmware. No PC or serial connection is needed to run.

The bench wiring uses 3.3 V and GND for the SEN0678, software SCL on 0
(RX1), SDA on 1 (TX1) and servo signal on 23. Leave Serial1 disabled.
USB Serial remains available. Use a separate servo supply with common
ground.

## Default behavior

Canary starts in automatic CO₂ mode with a **0 ppm offset**. It commands
0° below 1,000 ppm and 170° at or above 1,000 ppm once live readings begin.
Sweep alternates between 8° and 170°. All modes
limit the commanded angle to 170°. Older visualizers can request a manual
hold of 171° through 180°, which the firmware caps at 170°. Telemetry shows
the command. It cannot measure shaft travel or detect a motor stall.

## Manual CO₂ adjustment

Leave `kCo2OffsetPpm` at zero for new boards. The earlier −250 ppm adjustment
was specific to one prototype. If a board needs an offset, set it in that
board's build. The firmware adds it once to each live CO₂ reading and uses
the result for both USB telemetry and automatic servo control. Leave the
visualizer offset at zero. This setting leaves the sensor's calibration intact.

CRC checks, range validation, the 390 ppm startup placeholder and fault
recovery all operate on the original sensor data. Missing measurements
still report null. Temperature, humidity and manual servo modes are unchanged.

## Unattended operation

| Condition | Firmware response |
| --- | --- |
| SDA held low or SCL stretched | Try up to nine recovery clocks for SDA. Bound each SCL wait to 2 ms. |
| Missing or ambiguous sensor | Release both pins between searches and probe 0x64 and 0x65 every 2 seconds. Require a single responder. |
| Read not ready | Retry the read once after 150 ms without repeating the measurement command. |
| Transfer error, bad CRC or CO₂ outside the output range | Withhold the reading. Recover after three consecutive failed cycles or six failures in ten cycles. |
| Only 390 ppm since measurement started | Ignore the placeholder for control. Mark it unavailable after 20 seconds and recover at 28 seconds, regardless of status. |
| 390 ppm with status 0x0100 after live data | Show the first sample and hold the last automatic target. Withhold repeats and recover if CO₂ stays at 390 for 12 seconds even if status changes. A different CO₂ reading clears the check. |
| All four measurement words identical for 45 seconds | Recover even when the sensor still acknowledges requests. |
| CO₂ unchanged above 380 ppm for at least 45 seconds | If temperature shifts by at least 2 °C or humidity by eight percentage points from the start of the plateau, allow at least 15 seconds from that shift for CO₂ to respond. Any CO₂ change cancels the check. The heuristic remembers brief excursions and excludes the 380 ppm floor. |
| Stalled main loop or timebase | WDOG1 resets the board after about 8 seconds. A reboot returns to CO₂ mode. |
| USB host stops reading or floods commands | Skip telemetry when buffers fill and limit incoming processing to 64 bytes per loop. |

Measurement cycles run about 1.2 seconds apart. The first recovery
rediscovers the sensor and restarts continuous measurement. The second
adds 22.5 seconds of sensor conditioning. The third tries a soft reset
before restarting. Further attempts combine the reset and conditioning.
Stop, conditioning and start failures also advance this sequence. Retries
use delays of 0, 0, 5, 10, 20 and then 30 seconds until one minute of
uninterrupted live samples clears the escalation level.

**Keep pins 0 and 1 dedicated to this sensor.** The soft reset uses an
I²C general call that can reset other compatible devices on the same wires.
Set `kDedicatedSensorBus` to `false` before sharing those pins. The firmware
requires exactly one responding STCC4 address before attempting the reset
and checks for the sensor again afterwards. See the [Sensirion STCC4
datasheet, sections 3.4.9 and 3.4.10](https://sensirion.com/media/documents/6AED4B15/69295E41/CD_DS_STCC4_D1.pdf#page=11).

During sensor recovery the servo holds its last automatic target if already
attached. Manual modes survive sensor recovery. A processor reset starts a
new session without replaying commands. There are no scheduled resets,
factory resets, forced calibrations or writes to flash by the recovery logic.
The sensor retains its own automatic calibration behavior.

Repeated `not_found` warrants a check of VCC, ground and the Gravity cable.
The firmware cannot switch the sensor supply off and on. If a physical bus
fault persists, disconnect power before working on the wiring. Keep air
passages clear. For long-term accuracy, follow [Sensirion's fresh-air and
warmup guidance](https://sensirion.com/media/documents/6AED4B15/684A889C/CD_DS_STCC4_D1_3.pdf#page=3).
The watchdog uses [i.MX RT1060 WDOG1, chapter 57](https://www.pjrc.com/teensy/IMXRT1060RM_rev3_annotations.pdf#page=3253).

## Live monitor

Run the following from this folder with Python 3.10 or later, Tk and
pyserial. Substitute the USB serial number reported by the first command.

```powershell
python -m serial.tools.list_ports -v
python monitor.py --serial 9409350 --log "$env:TEMP\canary-9409350.log"
```

The monitor uses the archived viewer's controls and strict v1 parser.
It clears stale cards and retries the same USB identity after three seconds
without advancing telemetry. Queued commands are dropped on disconnect.
The optional local log rotates at 2 MB and keeps two backups.

Send `HEALTH?` followed by a newline for a separate diagnostic record.
It reports the current phase, last recovery reason, escalation level,
recovery count, soft reset attempts, count and timestamp of live readings,
and watchdog boot flag. Counts start over on a Teensy reboot. The regular
v1 stream is unchanged for clients that do not request diagnostics.

## Verification

Build with Teensyduino for Teensy 4.0, USB Serial. The bench build used
core 1.62.0 and the Arm GNU toolchain 15.2.1. Compile the sketch with
`arduino-cli compile --fqbn teensy:avr:teensy40 .` from this directory
when Arduino CLI and the Teensy package are installed.

Run the host regression with assertions enabled. From this folder on
Windows with a Visual Studio developer shell, use the following commands.

```powershell
cl.exe /nologo /std:c++17 /O2 /EHsc /W4 /Itests tests/recovery.cpp "/Fo$env:TEMP\canary-test.obj" "/Fe$env:TEMP\canary-test.exe"
& "$env:TEMP\canary-test.exe"
python -m unittest discover -s tests
python -m unittest discover -s ../../collaboration/ian/Teensy_STCC4_Servo -p test_telemetry.py
```

The host test simulates line states, CRC errors, address changes, a stalled
sensor, repeat recovery, USB congestion and five years of health timer
updates. It does not measure electrical timing or physical servo travel.
On the bench a temporary diagnostic held pin 23 low and withheld watchdog
service once. USB dropped after 8.03 seconds, then WDOG1 reported a timeout
reset. The production sketch has no command to trigger this diagnostic.

A separate bench build stopped continuous measurement once after the
first good sample with automatic servo movement disabled. It reported a
read failure at 6.624 seconds uptime and a fresh measurement at 11.824
seconds. The first restart succeeded without a reset. Deeper recovery
stages were exercised in simulation. The release omits fault injection.

On Teensy 940911, the initial recovery build reported 2,972 ppm and a
170° command during a breath test. The command changed from 170° at
1,044 ppm to 0° at 986 ppm. The follow-up build keeps isolated 390 ppm
readings visible and checks for a delayed response after a temperature or
humidity change. After upload it reported 4,787 ppm with a 170° command,
then 947 ppm with a 0° command. Host tests cover both cases, a persistent 390 ppm value
with changing status and a near-floor plateau with normal room drift.
