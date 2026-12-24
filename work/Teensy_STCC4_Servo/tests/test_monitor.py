"""Run from the sketch folder with python -m unittest discover -s tests."""

import json
import queue
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import monitor


def frame(ms):
    return json.dumps(dict(v=1, ms=ms, sensor_ok=True, warmup=False,
                           co2_ppm=422, temperature_c=21, humidity_pct=35, status=0,
                           servo_deg=0, servo_mode="co2", error=None)).encode()


def device(number, port):
    return SimpleNamespace(vid=0x16C0, pid=0x0483, serial_number=number, device=port)


class MonitorTest(unittest.TestCase):
    def setUp(self):
        self.source = monitor.Source(queue.Queue(), "1230")
        self.source.port = "COM11"
        self.source.next_log = 0

    def test_usb_identity(self):
        other = device("4560", "COM11")
        with patch("monitor.comports", return_value=[other]):
            with self.assertRaises(OSError):
                self.source.find_port()
        with patch("monitor.comports", return_value=[other, device("1230", "COM9")]):
            self.assertEqual(self.source.find_port(), "COM9")

    def test_usb_freeze(self):
        health = (b'{"health":1,"ms":200,"level":0,"phase":"live",'
                  b'"reason":"none","recoveries":0,"resets":0}')
        for stalled in (b"", frame(200), health):
            with self.subTest(stalled=stalled):
                stream = MagicMock()
                stream.write.side_effect = len
                stream.readline.side_effect = [frame(200), stalled, stalled]
                source = monitor.Source(queue.Queue(), "1230")
                source.port = "COM11"
                with patch("monitor.time.monotonic", side_effect=range(20)):
                    with self.assertRaisesRegex(OSError, "stopped advancing"):
                        source.read_stream(stream)
                self.assertEqual(source.last_rx, 2)
                self.assertEqual(source._events.qsize(), 2)  # connection and one sample
                for call in stream.write.call_args_list:
                    self.assertEqual(call.args, (b"HEALTH?\n",))

    def test_wrap_reboot_and_command_drop(self):
        self.source.accept(frame(0xFFFFFFFF - 99), 1)
        self.source.accept(frame(100), 2)
        self.assertEqual(self.source.reboots, 0)
        self.assertTrue(self.source.send_command("SERVO:HOLD:30\n"))
        self.source.accept(frame(5), 3)
        self.assertEqual(self.source.reboots, 1)
        self.assertTrue(self.source._commands.empty())
        self.assertTrue(self.source._connected)

    def test_stale_display(self):
        viewer = MagicMock()
        viewer._source.last_rx = 0
        with patch("monitor.time.monotonic", return_value=4):
            monitor.Viewer._check_stream(viewer)
        for field in (viewer._co2, viewer._temperature, viewer._humidity):
            field.set.assert_called_once_with("—")
        viewer._set_controls_enabled.assert_called_once_with(False)


if __name__ == "__main__":
    unittest.main()
