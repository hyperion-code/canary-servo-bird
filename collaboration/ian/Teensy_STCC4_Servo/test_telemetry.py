from __future__ import annotations

import json
import unittest

from telemetry import (
    MAX_LINE_BYTES,
    TelemetryError,
    parse_line,
    validate_servo_command,
)


def online_payload() -> dict[str, object]:
    return {
        "v": 1,
        "ms": 123456,
        "sensor_ok": True,
        "warmup": False,
        "co2_ppm": 742,
        "temperature_c": 22.75,
        "humidity_pct": 44.25,
        "status": 0,
        "servo_deg": 91,
        "servo_mode": "sweep",
        "error": None,
    }


def offline_payload() -> dict[str, object]:
    return {
        "v": 1,
        "ms": 9,
        "sensor_ok": False,
        "warmup": False,
        "co2_ppm": None,
        "temperature_c": None,
        "humidity_pct": None,
        "status": None,
        "servo_deg": 20,
        "servo_mode": "off",
        "error": "not_found",
    }


class ParseTelemetryTests(unittest.TestCase):
    def parse(self, payload: dict[str, object]):
        return parse_line(json.dumps(payload, separators=(",", ":")))

    def assert_rejected(self, payload: dict[str, object]) -> None:
        with self.assertRaises(TelemetryError):
            self.parse(payload)

    def test_valid_online_record(self) -> None:
        sample = self.parse(online_payload())
        self.assertEqual(sample.version, 1)
        self.assertEqual(sample.milliseconds, 123456)
        self.assertEqual(sample.co2_ppm, 742)
        self.assertEqual(sample.temperature_c, 22.75)
        self.assertEqual(sample.humidity_pct, 44.25)
        self.assertEqual(sample.servo_deg, 91)
        self.assertIsNone(sample.error)

    def test_valid_warmup_record_and_bytes_input(self) -> None:
        payload = online_payload()
        payload["warmup"] = True
        sample = parse_line((json.dumps(payload) + "\r\n").encode("utf-8"))
        self.assertTrue(sample.warmup)

    def test_all_known_offline_errors(self) -> None:
        errors = {
            "not_found",
            "ambiguous_address",
            "wake_failed",
            "start_failed",
            "read_failed",
            "crc_failed",
        }
        for error in errors:
            with self.subTest(error=error):
                payload = offline_payload()
                payload["error"] = error
                self.assertEqual(self.parse(payload).error, error)

    def test_missing_and_unknown_fields_are_rejected(self) -> None:
        missing = online_payload()
        missing.pop("status")
        self.assert_rejected(missing)

        unknown = online_payload()
        unknown["extra"] = 1
        self.assert_rejected(unknown)

    def test_bad_protocol_version_is_rejected(self) -> None:
        payload = online_payload()
        payload["v"] = 2
        self.assert_rejected(payload)

    def test_booleans_are_not_accepted_as_integers(self) -> None:
        for field in ("v", "ms", "co2_ppm", "status", "servo_deg"):
            with self.subTest(field=field):
                payload = online_payload()
                payload[field] = True
                self.assert_rejected(payload)

    def test_boolean_fields_must_be_boolean(self) -> None:
        for field in ("sensor_ok", "warmup"):
            with self.subTest(field=field):
                payload = online_payload()
                payload[field] = 1
                self.assert_rejected(payload)

    def test_servo_mode_is_required_and_closed(self) -> None:
        for mode in ("sweep", "hold", "co2", "off"):
            with self.subTest(mode=mode):
                payload = online_payload()
                payload["servo_mode"] = mode
                self.assertEqual(self.parse(payload).servo_mode, mode)
        for mode in (None, "", "manual", 1):
            with self.subTest(mode=mode):
                payload = online_payload()
                payload["servo_mode"] = mode
                self.assert_rejected(payload)

    def test_servo_command_allowlist(self) -> None:
        self.assertEqual(validate_servo_command("SERVO:SWEEP\n"), ("sweep", None))
        self.assertEqual(validate_servo_command("SERVO:CO2\n"), ("co2", None))
        self.assertEqual(validate_servo_command("SERVO:OFF\n"), ("off", None))
        self.assertEqual(validate_servo_command("SERVO:HOLD:0\n"), ("hold", 0))
        self.assertEqual(validate_servo_command("SERVO:HOLD:180\n"), ("hold", 180))

        for command in (
            "SERVO:SWEEP",
            "SERVO:SWEEP\nSERVO:OFF\n",
            "SERVO:CO2",
            "SERVO:CO2\nSERVO:OFF\n",
            "SERVO:HOLD:-1\n",
            "SERVO:HOLD:181\n",
            "SERVO:HOLD:00\n",
            "SERVO:HOLD:090\n",
            "SERVO:MOVE:90\n",
            "servo:off\n",
            "",
        ):
            with self.subTest(command=command):
                with self.assertRaises(TelemetryError):
                    validate_servo_command(command)

    def test_online_record_requires_values_and_null_error(self) -> None:
        for field in ("co2_ppm", "temperature_c", "humidity_pct", "status"):
            with self.subTest(field=field):
                payload = online_payload()
                payload[field] = None
                self.assert_rejected(payload)

        payload = online_payload()
        payload["error"] = "read_failed"
        self.assert_rejected(payload)

    def test_offline_record_requires_null_values_and_known_error(self) -> None:
        for field in ("co2_ppm", "temperature_c", "humidity_pct", "status"):
            with self.subTest(field=field):
                payload = offline_payload()
                payload[field] = 1
                self.assert_rejected(payload)

        for bad_error in (None, "", "unexpected"):
            with self.subTest(error=bad_error):
                payload = offline_payload()
                payload["error"] = bad_error
                self.assert_rejected(payload)

        payload = offline_payload()
        payload["warmup"] = True
        self.assert_rejected(payload)

        payload = offline_payload()
        payload["warmup"] = True
        payload["error"] = "no_sample"
        sample = parse_line(json.dumps(payload))
        self.assertTrue(sample.warmup)
        self.assertEqual(sample.error, "no_sample")

    def test_numeric_ranges_are_enforced(self) -> None:
        cases = {
            "ms": -1,
            "co2_ppm": 32768,
            "temperature_c": 201,
            "humidity_pct": 126,
            "status": -1,
            "servo_deg": 181,
        }
        for field, value in cases.items():
            with self.subTest(field=field):
                payload = online_payload()
                payload[field] = value
                self.assert_rejected(payload)

        payload = online_payload()
        payload["co2_ppm"] = -32768
        self.assertEqual(parse_line(json.dumps(payload)).co2_ppm, -32768)

    def test_nonfinite_malformed_non_object_and_empty_are_rejected(self) -> None:
        for line in (
            '{"v":NaN}',
            "{",
            "[]",
            "",
            "   \r\n",
        ):
            with self.subTest(line=line):
                with self.assertRaises(TelemetryError):
                    parse_line(line)

    def test_invalid_utf8_and_oversized_lines_are_rejected(self) -> None:
        with self.assertRaises(TelemetryError):
            parse_line(b"\xff")
        with self.assertRaises(TelemetryError):
            parse_line(b"x" * (MAX_LINE_BYTES + 1))
        with self.assertRaises(TelemetryError):
            parse_line(42)  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
