"""Canary viewer with per-board reconnects and opt-in sensor diagnostics."""

import argparse
from dataclasses import replace
import json
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
import queue
import sys
import time
import tkinter as tk

import serial
from serial.tools.list_ports import comports

sys.path.insert(0, str(Path(__file__).resolve().parents[2] /
                       "collaboration" / "ian" / "Teensy_STCC4_Servo"))
import visualizer as v


STALE_SECONDS = 3
LOG = logging.getLogger("canary")


class Source(v.SerialTelemetrySource):
    def __init__(self, events, serial_number):
        super().__init__(events, None, 115200)
        self.serial_number = serial_number
        self.last_ms = None
        self.last_rx = None
        self.health = None
        self.reboots = 0

    def find_port(self):
        ports = [p.device for p in comports()
                 if (p.vid, p.pid, p.serial_number) ==
                 (v.TEENSY_USB_VENDOR_ID, 0x0483, self.serial_number)]
        if len(ports) != 1:
            raise OSError(f"Waiting for Teensy USB {self.serial_number}")
        return ports[0]

    def accept(self, raw, now):
        if raw.startswith(b'{"health":'):
            info = json.loads(raw)
            if (info.get("health") == 1 and info.get("ms") == self.last_ms
                    and isinstance(info.get("phase"), str)
                    and isinstance(info.get("reason"), str)
                    and all(type(info.get(k)) is int for k in ("recoveries", "resets", "level"))):
                self.health = (now, info)
                LOG.info("%s", raw.decode().strip())
            return
        sample = v.parse_line(raw)
        ms = sample.milliseconds
        if ms == self.last_ms:
            return
        if self.last_ms is not None and (ms - self.last_ms) % (1 << 32) >= 1 << 31:
            self.reboots += 1
            self.health = None
            self._set_disconnected("Board restarted")
            LOG.info("Board clock restarted at %s ms", ms)
        if not self._connected:
            self._set_connected(self.port)
        self.last_ms = ms
        self.last_rx = now
        self._events.put(v.SourceEvent("sample", sample=sample))
        if now >= self.next_log:
            LOG.info("%s", raw.decode().strip())
            self.next_log = now + 1

    def read_stream(self, stream):
        stream.reset_input_buffer()
        opened = time.monotonic()
        poll = self.next_log = opened
        while not self._stop_event.is_set():
            now = time.monotonic()
            if now - (self.last_rx if self.last_rx is not None else opened) >= STALE_SECONDS:
                raise OSError("USB data stopped advancing. Reconnecting…")
            if self._connected:
                self._send_one_pending(stream)
                if now >= poll:
                    if stream.write(b"HEALTH?\n") != 8:
                        raise OSError("Incomplete health query")
                    poll = now + 1
            raw = stream.readline(2049)
            if raw:
                try:
                    self.accept(raw, time.monotonic())
                except (ValueError, RecursionError, OverflowError) as exc:
                    LOG.warning("Ignored bad record %s", exc)

    def run(self):
        previous_error = None
        while not self._stop_event.is_set():
            try:
                self.port = self.find_port()
                with serial.Serial(self.port, self._baud, timeout=0.15, write_timeout=0.5) as stream:
                    LOG.info("Opened %s USB %s", self.port, self.serial_number)
                    previous_error = None
                    self.read_stream(stream)
            except (OSError, RuntimeError, serial.SerialException) as exc:
                self.last_rx = self.health = None
                self._set_disconnected(str(exc))
                if str(exc) != previous_error:
                    previous_error = str(exc)
                    self._events.put(v.SourceEvent("status", previous_error))
                    LOG.warning("%s", previous_error)
                self._wait(1.5)
        self._set_disconnected("Serial reader stopped")


class Viewer(v.VisualizerApp):
    def __init__(self, root, events, source):
        super().__init__(root, events, source)
        self._servo_slider.configure(to=170)
        self._co2_button.configure(text="CO₂ auto · 0° / 170° at 1,000 ppm")
        root.title(f"Canary · Teensy USB {source.serial_number}")
        self._check_stream()

    def _check_stream(self):
        last = self._source.last_rx
        if last is None or time.monotonic() - last >= STALE_SECONDS:
            self._root.title(f"Canary · USB {self._source.serial_number} · Waiting for fresh data")
            for card in (self._co2, self._temperature, self._humidity):
                card.set("—")
            self._sensor_state.set("Waiting for fresh USB data")
            self._servo_state.set("Servo command unavailable")
            self._set_controls_enabled(False)
        self._root.after(250, self._check_stream)

    def _apply_sample(self, sample):
        source = self._source
        health = source.health
        info = health[1] if health and time.monotonic() - health[0] < STALE_SECONDS else {}
        phase = info.get("phase")
        if sample.warmup and sample.co2_ppm == 390 and phase != "live":
            # Keep the startup placeholder out of both the card and the trend.
            sample = replace(sample, sensor_ok=False, error="no_sample")
        super()._apply_sample(sample)
        if phase and phase != "live":
            self._sensor_state.set(f"Sensor · {phase} · {sample.error or 'waiting for data'}")
        if sample.servo_mode == "co2" and sample.servo_deg == 8:
            self._servo_state.set("Automatic · waiting for first reading")
        title = (f"Canary · {source.port} · USB {source.serial_number} · "
                 f"Uptime {sample.milliseconds // 1000}s · Reboots seen {source.reboots}")
        if info:
            title += f" · Recoveries {info['recoveries']} · Reset attempts {info['resets']}"
            if info['recoveries']:
                title += f" · Last fault {info['reason']} (level {info['level']})"
            if info.get("watchdog_boot"):
                title += " · Watchdog reboot"
        self._root.title(title)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--serial", required=True, help="USB serial number including the trailing zero")
    parser.add_argument("--log", type=Path, help="Optional rotating local diagnostic log")
    args = parser.parse_args()
    if args.log:
        handler = RotatingFileHandler(args.log, maxBytes=2_000_000, backupCount=2, encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)s %(message)s"))
        LOG.addHandler(handler)
        LOG.setLevel(logging.INFO)
    root = tk.Tk()
    events = queue.Queue(maxsize=1000)
    Viewer(root, events, Source(events, args.serial))
    root.mainloop()


if __name__ == "__main__":
    main()
