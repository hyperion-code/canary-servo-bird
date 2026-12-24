# Canary firmware for Teensy 4.0

Use [this sketch](Teensy_STCC4_Servo.ino) and its three headers. The older
sketch in the [archived handoff](../../collaboration/ian/Teensy_STCC4_Servo/)
uses different pins and boots into sweep. Its USB visualizer still works
with the current firmware. No PC or serial connection is needed to run.

The bench wiring uses 3.3 V and GND for the SEN0678, software SCL on 0
(RX1), SDA on 1 (TX1) and servo signal on 23. Leave Serial1 disabled.
USB Serial remains available. Use a separate servo supply with common
ground. The automatic target stays at 0° below 1,000 adjusted ppm and 170°
at or above that threshold. Sweep alternates between 8° and 170°. All modes
limit the commanded angle to 170°. Older visualizers can request a manual
hold of 171° through 180°, which the firmware caps at 170°. Telemetry shows
the command. It cannot measure shaft travel or detect a motor stall.

## Manual CO₂ adjustment

This build subtracts **250 ppm** from each live reading before reporting
`co2_ppm` over USB and choosing the automatic servo target. A sensor reading
of 1,249 ppm reports 999 ppm and commands 0°. A reading of 1,250 ppm reports
1,000 ppm and commands 170°. Leave any additional display offset at zero.

This is a manual setting for the prototype. The outdoor check did not
establish a 250 ppm sensor error. A raw 430 ppm will display as 180 ppm,
below the sensor's specified output range. Use the raw value for air
quality comparisons. Set `kCo2OffsetPpm` to zero and rebuild to remove
the adjustment. The firmware leaves the sensor's own calibration intact.

CRC checks, range validation, the 390 ppm startup placeholder and fault
recovery all operate on the original sensor data. Missing measurements
still report null. Temperature, humidity and manual servo modes are unchanged.

## Unattended operation

| Condition | Firmware response |
| --- | --- |
| SDA held low or SCL stretched | Try up to nine recovery clocks for SDA. Bound each SCL wait to 2 ms. |
| Missing or ambiguous sensor | Release both pins between searches and probe 0x64 and 0x65 every 5 seconds. Require a single responder. |
| Read not ready | Retry the read once after 150 ms without repeating the measurement command. |
| Transfer error, bad CRC or CO₂ outside the sensor output range | Withhold the sample. After three consecutive failed cycles, rediscover the device and restart measurement. |
| 390 ppm during startup | Withhold automatic movement on the startup placeholder. The warmup indicator expires after about 20 seconds. |
| 390 ppm together with status 0x0100 for 30 seconds, or all four measurement words frozen for 5 minutes | Stop, condition for 22.5 seconds and resume continuous measurement. This combination was observed on the bench. The status word alone does not establish a fault. |
| Repeated recovery failures | Retry after increasing delays up to 5 minutes. A minute of good samples clears the delay. No per-boot attempt limit. |
| Stalled main loop or timebase | WDOG1 resets the board after about 8 seconds. A reboot returns to CO₂ mode. |
| USB host stops reading or floods commands | Skip telemetry when buffers fill and limit incoming processing to 64 bytes per loop. |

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
python -m unittest discover -s ../../collaboration/ian/Teensy_STCC4_Servo -p test_telemetry.py
```

The host test simulates line states, CRC errors, address changes, a stalled
sensor, repeat recovery, USB congestion and five years of health timer
updates. It does not measure electrical timing or physical servo travel.
On the bench a temporary diagnostic held pin 23 low and withheld watchdog
service once. USB dropped after 8.03 seconds, then WDOG1 reported a timeout
reset. The production sketch has no command to trigger this diagnostic.
