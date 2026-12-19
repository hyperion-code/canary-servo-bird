"""Strict parser for the Teensy STCC4 visualizer protocol."""

from __future__ import annotations

from dataclasses import dataclass
import json
import math
import re
from typing import Any


PROTOCOL_VERSION = 1
MAX_LINE_BYTES = 2048

_FIELDS = {
    "v",
    "ms",
    "sensor_ok",
    "warmup",
    "co2_ppm",
    "temperature_c",
    "humidity_pct",
    "status",
    "servo_deg",
    "servo_mode",
    "error",
}

_ERRORS = {
    "not_found",
    "ambiguous_address",
    "wake_failed",
    "start_failed",
    "no_sample",
    "read_failed",
    "crc_failed",
}

SERVO_MODES = {"sweep", "hold", "co2", "off"}
_HOLD_COMMAND = re.compile(r"SERVO:HOLD:(\d{1,3})\n\Z")


class TelemetryError(ValueError):
    """Raised when a telemetry line does not exactly match protocol v1."""


@dataclass(frozen=True, slots=True)
class Telemetry:
    version: int
    milliseconds: int
    sensor_ok: bool
    warmup: bool
    co2_ppm: int | None
    temperature_c: float | None
    humidity_pct: float | None
    status: int | None
    servo_deg: int
    servo_mode: str
    error: str | None


def validate_servo_command(command: str) -> tuple[str, int | None]:
    """Validate the complete, closed command language sent to the firmware.

    The trailing newline is mandatory. The return value is the expected
    telemetry mode and, for HOLD only, its validated angle.
    """

    if not isinstance(command, str):
        raise TelemetryError("servo command must be text")
    if command == "SERVO:SWEEP\n":
        return "sweep", None
    if command == "SERVO:CO2\n":
        return "co2", None
    if command == "SERVO:OFF\n":
        return "off", None
    match = _HOLD_COMMAND.fullmatch(command)
    if match is not None:
        angle = int(match.group(1))
        if str(angle) == match.group(1) and 0 <= angle <= 180:
            return "hold", angle
    raise TelemetryError("servo command is not in the closed allowlist")


def _reject_constant(value: str) -> None:
    raise TelemetryError(f"non-finite JSON number is not allowed: {value}")


def _integer(value: Any, name: str, low: int, high: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TelemetryError(f"{name} must be an integer")
    if not low <= value <= high:
        raise TelemetryError(f"{name} must be in [{low}, {high}]")
    return value


def _number(value: Any, name: str, low: float, high: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TelemetryError(f"{name} must be a number")
    result = float(value)
    if not math.isfinite(result):
        raise TelemetryError(f"{name} must be finite")
    if not low <= result <= high:
        raise TelemetryError(f"{name} must be in [{low}, {high}]")
    return result


def parse_line(line: str | bytes) -> Telemetry:
    """Parse one newline-delimited JSON record and validate every field.

    The parser rejects missing and unknown fields so firmware/GUI protocol
    mismatches are visible instead of being silently misinterpreted.
    """

    if isinstance(line, bytes):
        if len(line) > MAX_LINE_BYTES:
            raise TelemetryError("telemetry line is too long")
        try:
            text = line.decode("utf-8", errors="strict")
        except UnicodeDecodeError as exc:
            raise TelemetryError("telemetry is not valid UTF-8") from exc
    elif isinstance(line, str):
        if len(line.encode("utf-8")) > MAX_LINE_BYTES:
            raise TelemetryError("telemetry line is too long")
        text = line
    else:
        raise TelemetryError("telemetry line must be str or bytes")

    text = text.strip()
    if not text:
        raise TelemetryError("telemetry line is empty")

    try:
        payload = json.loads(text, parse_constant=_reject_constant)
    except TelemetryError:
        raise
    except (json.JSONDecodeError, TypeError, ValueError) as exc:
        raise TelemetryError("telemetry is not valid JSON") from exc

    if not isinstance(payload, dict):
        raise TelemetryError("telemetry JSON must be an object")

    keys = set(payload)
    if keys != _FIELDS:
        missing = sorted(_FIELDS - keys)
        unknown = sorted(keys - _FIELDS)
        details: list[str] = []
        if missing:
            details.append(f"missing={missing}")
        if unknown:
            details.append(f"unknown={unknown}")
        raise TelemetryError("telemetry fields do not match v1: " + ", ".join(details))

    version = _integer(payload["v"], "v", PROTOCOL_VERSION, PROTOCOL_VERSION)
    milliseconds = _integer(payload["ms"], "ms", 0, 0xFFFFFFFF)

    sensor_ok = payload["sensor_ok"]
    warmup = payload["warmup"]
    if not isinstance(sensor_ok, bool):
        raise TelemetryError("sensor_ok must be boolean")
    if not isinstance(warmup, bool):
        raise TelemetryError("warmup must be boolean")

    servo_deg = _integer(payload["servo_deg"], "servo_deg", 0, 180)
    servo_mode = payload["servo_mode"]
    if not isinstance(servo_mode, str) or servo_mode not in SERVO_MODES:
        raise TelemetryError("servo_mode must be sweep, hold, co2, or off")
    error = payload["error"]

    if sensor_ok:
        if error is not None:
            raise TelemetryError("error must be null when sensor_ok is true")
        co2_ppm = _integer(payload["co2_ppm"], "co2_ppm", -32768, 32767)
        temperature_c = _number(
            payload["temperature_c"], "temperature_c", -100.0, 200.0
        )
        humidity_pct = _number(
            payload["humidity_pct"], "humidity_pct", -10.0, 125.0
        )
        status = _integer(payload["status"], "status", 0, 65535)
    else:
        if warmup and error != "no_sample":
            raise TelemetryError(
                "offline warmup is valid only while awaiting the first sample"
            )
        for name in ("co2_ppm", "temperature_c", "humidity_pct", "status"):
            if payload[name] is not None:
                raise TelemetryError(f"{name} must be null when sensor_ok is false")
        if error not in _ERRORS:
            raise TelemetryError(
                "error must be a known code when sensor_ok is false"
            )
        co2_ppm = None
        temperature_c = None
        humidity_pct = None
        status = None

    return Telemetry(
        version=version,
        milliseconds=milliseconds,
        sensor_ok=sensor_ok,
        warmup=warmup,
        co2_ppm=co2_ppm,
        temperature_c=temperature_c,
        humidity_pct=humidity_pct,
        status=status,
        servo_deg=servo_deg,
        servo_mode=servo_mode,
        error=error,
    )
