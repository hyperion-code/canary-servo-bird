"""Tk visualizer with a closed, one-shot Teensy SG90 command surface."""

from __future__ import annotations

import argparse
from collections import deque
from dataclasses import dataclass
import math
import queue
import threading
import time
import tkinter as tk
from tkinter import ttk
from typing import Protocol

from telemetry import Telemetry, TelemetryError, parse_line, validate_servo_command


TEENSY_USB_VENDOR_ID = 0x16C0
HISTORY_POINTS = 180


@dataclass(frozen=True, slots=True)
class SourceEvent:
    kind: str
    message: str = ""
    sample: Telemetry | None = None
    command: str = ""


class TelemetrySource(Protocol):
    def start(self) -> None: ...

    def stop(self) -> None: ...

    def send_command(self, command: str) -> bool: ...


class SerialTelemetrySource(threading.Thread):
    """Reconnectable telemetry source with an allow-listed command queue.

    pyserial is imported only inside ``run`` so ``--demo`` and parser tests do
    not require it. Commands are attempted once and are dropped on disconnect;
    they are never retried or replayed after reconnect.
    """

    def __init__(
        self,
        events: queue.Queue[SourceEvent],
        port: str | None,
        baud: int,
    ) -> None:
        super().__init__(name="stcc4-serial-reader", daemon=True)
        self._events = events
        self._requested_port = port
        self._baud = baud
        self._stop_event = threading.Event()
        self._commands: queue.Queue[str] = queue.Queue(maxsize=16)
        self._state_lock = threading.Lock()
        self._connected = False

    def stop(self) -> None:
        with self._state_lock:
            self._connected = False
            self._drop_queued_locked("Stopped before send")
            self._stop_event.set()

    def send_command(self, command: str) -> bool:
        try:
            validate_servo_command(command)
        except TelemetryError:
            return False
        with self._state_lock:
            if not self._connected:
                return False
            try:
                self._commands.put_nowait(command)
            except queue.Full:
                return False
        self._events.put(SourceEvent("command_queued", "Queued once", command=command))
        return True

    def _drop_queued_locked(self, reason: str) -> None:
        while True:
            try:
                command = self._commands.get_nowait()
            except queue.Empty:
                break
            self._events.put(SourceEvent("command_dropped", reason, command=command))

    def _set_disconnected(self, reason: str) -> None:
        with self._state_lock:
            was_connected = self._connected
            self._connected = False
            self._drop_queued_locked("Dropped on disconnect; never replayed")
        if was_connected:
            self._events.put(SourceEvent("disconnected", reason))

    def _set_connected(self, port: str) -> None:
        with self._state_lock:
            self._drop_queued_locked("Dropped before new connection")
            self._connected = True
        self._events.put(SourceEvent("connected", f"Connected to {port}"))

    def _send_one_pending(self, stream: object) -> None:
        try:
            command = self._commands.get_nowait()
        except queue.Empty:
            return
        validate_servo_command(command)
        payload = command.encode("ascii", errors="strict")
        try:
            written = stream.write(payload)  # type: ignore[attr-defined]
            stream.flush()  # type: ignore[attr-defined]
        except Exception:
            self._events.put(SourceEvent(
                "command_uncertain",
                "Write failed; outcome unknown and not retried",
                command=command,
            ))
            raise
        if written != len(payload):
            self._events.put(SourceEvent(
                "command_uncertain",
                "Partial write; outcome unknown and not retried",
                command=command,
            ))
            raise OSError("partial serial command write")
        self._events.put(SourceEvent(
            "command_sent",
            "Sent once; waiting for matching telemetry",
            command=command,
        ))

    def _wait(self, seconds: float) -> bool:
        return self._stop_event.wait(seconds)

    def run(self) -> None:
        try:
            import serial  # type: ignore[import-not-found]
            from serial.tools import list_ports  # type: ignore[import-not-found]
        except ImportError:
            self._events.put(
                SourceEvent(
                    "fatal",
                    "pyserial is missing; run: python -m pip install -r requirements.txt",
                )
            )
            return

        while not self._stop_event.is_set():
            try:
                port = self._requested_port
                if port is None:
                    matches = sorted(
                        item.device
                        for item in list_ports.comports()
                        if item.vid == TEENSY_USB_VENDOR_ID
                    )
                    if not matches:
                        raise RuntimeError("Waiting for one Teensy serial port")
                    if len(matches) != 1:
                        joined = ", ".join(matches)
                        raise RuntimeError(
                            f"Multiple Teensy ports found ({joined}); restart with --port COMx"
                        )
                    port = matches[0]

                self._events.put(SourceEvent("status", f"Opening {port} at {self._baud}"))
                with serial.Serial(port=port, baudrate=self._baud, timeout=0.1) as stream:
                    stream.reset_input_buffer()
                    self._set_connected(port)
                    while not self._stop_event.is_set():
                        self._send_one_pending(stream)
                        raw = stream.readline(2049)
                        if not raw:
                            continue
                        try:
                            sample = parse_line(raw)
                        except TelemetryError as exc:
                            self._events.put(SourceEvent("warning", f"Ignored line: {exc}"))
                            continue
                        self._events.put(SourceEvent("sample", sample=sample))
            except (OSError, RuntimeError, serial.SerialException) as exc:
                self._set_disconnected(str(exc))
                self._events.put(SourceEvent("status", str(exc)))
                if self._wait(1.5):
                    break
        self._set_disconnected("Serial reader stopped")


class DemoTelemetrySource(threading.Thread):
    def __init__(self, events: queue.Queue[SourceEvent]) -> None:
        super().__init__(name="stcc4-demo-source", daemon=True)
        self._events = events
        self._stop_event = threading.Event()
        self._commands: queue.Queue[str] = queue.Queue(maxsize=16)
        self._mode = "sweep"
        self._hold_angle = 90
        self._last_angle = 8

    def stop(self) -> None:
        self._stop_event.set()

    def send_command(self, command: str) -> bool:
        try:
            validate_servo_command(command)
            self._commands.put_nowait(command)
        except (TelemetryError, queue.Full):
            return False
        self._events.put(SourceEvent("command_queued", "Queued in demo", command=command))
        return True

    def _apply_command(self) -> None:
        try:
            command = self._commands.get_nowait()
        except queue.Empty:
            return
        mode, angle = validate_servo_command(command)
        self._mode = mode
        if angle is not None:
            self._hold_angle = angle
            self._last_angle = angle
        self._events.put(SourceEvent(
            "command_sent", "Demo applied command; waiting for telemetry", command=command
        ))

    def run(self) -> None:
        started = time.monotonic()
        self._events.put(SourceEvent("status", "Demo telemetry (no hardware)"))
        self._events.put(SourceEvent("connected", "Demo source connected"))
        while not self._stop_event.is_set():
            self._apply_command()
            elapsed = time.monotonic() - started
            co2_ppm = int(950 + 150 * math.sin(elapsed / 4.0))
            endpoint_angle = 8 if int(elapsed / 1.0) % 2 == 0 else 179
            if self._mode == "sweep":
                self._last_angle = endpoint_angle
            elif self._mode == "hold":
                self._last_angle = self._hold_angle
            elif self._mode == "co2":
                self._last_angle = 179 if co2_ppm >= 1000 else 0
            sample = Telemetry(
                version=1,
                milliseconds=int(elapsed * 1000) & 0xFFFFFFFF,
                sensor_ok=True,
                warmup=elapsed < 20.0,
                co2_ppm=co2_ppm,
                temperature_c=22.5 + 0.7 * math.sin(elapsed / 17.0),
                humidity_pct=45.0 + 2.5 * math.sin(elapsed / 21.0),
                status=0,
                servo_deg=self._last_angle,
                servo_mode=self._mode,
                error=None,
            )
            self._events.put(SourceEvent("sample", sample=sample))
            if self._stop_event.wait(1.0):
                break


class TrendCanvas(ttk.Frame):
    def __init__(
        self,
        parent: tk.Misc,
        title: str,
        units: str,
        color: str,
    ) -> None:
        super().__init__(parent, padding=(8, 6))
        self._title = title
        self._units = units
        self._color = color
        self._points: deque[float] = deque(maxlen=HISTORY_POINTS)

        ttk.Label(self, text=title, style="GraphTitle.TLabel").pack(anchor="w")
        self._canvas = tk.Canvas(
            self,
            height=150,
            background="#101820",
            highlightthickness=0,
        )
        self._canvas.pack(fill="both", expand=True, pady=(5, 0))
        self._canvas.bind("<Configure>", lambda _event: self._draw())

    def add(self, value: float) -> None:
        self._points.append(float(value))
        self._draw()

    def _draw(self) -> None:
        canvas = self._canvas
        width = max(1, canvas.winfo_width())
        height = max(1, canvas.winfo_height())
        canvas.delete("all")

        for fraction in (0.25, 0.5, 0.75):
            y = int(height * fraction)
            canvas.create_line(0, y, width, y, fill="#263745")

        if not self._points:
            canvas.create_text(
                width / 2,
                height / 2,
                text="Waiting for data",
                fill="#8ea0ad",
            )
            return

        values = list(self._points)
        low = min(values)
        high = max(values)
        if math.isclose(low, high):
            pad = max(abs(low) * 0.02, 1.0)
            low -= pad
            high += pad
        else:
            pad = (high - low) * 0.1
            low -= pad
            high += pad

        left = 8.0
        right = max(left, width - 8.0)
        top = 14.0
        bottom = max(top, height - 12.0)
        denominator = max(1, len(values) - 1)
        coordinates: list[float] = []
        for index, value in enumerate(values):
            x = left + (right - left) * index / denominator
            y = bottom - (bottom - top) * (value - low) / (high - low)
            coordinates.extend((x, y))
        if len(values) == 1:
            canvas.create_oval(
                coordinates[0] - 2,
                coordinates[1] - 2,
                coordinates[0] + 2,
                coordinates[1] + 2,
                fill=self._color,
                outline="",
            )
        else:
            canvas.create_line(*coordinates, fill=self._color, width=2, smooth=True)

        canvas.create_text(
            8,
            4,
            anchor="nw",
            text=f"{high:.1f} {self._units}",
            fill="#8ea0ad",
        )
        canvas.create_text(
            8,
            height - 4,
            anchor="sw",
            text=f"{low:.1f} {self._units}",
            fill="#8ea0ad",
        )


class VisualizerApp:
    def __init__(
        self,
        root: tk.Tk,
        events: queue.Queue[SourceEvent],
        source: TelemetrySource,
    ) -> None:
        self._root = root
        self._events = events
        self._source = source
        self._pending_mode: str | None = None

        root.title("Teensy STCC4 Visualizer")
        root.minsize(860, 650)
        root.protocol("WM_DELETE_WINDOW", self.close)

        style = ttk.Style(root)
        style.configure("Header.TLabel", font=("Segoe UI", 20, "bold"))
        style.configure("Value.TLabel", font=("Segoe UI", 21, "bold"))
        style.configure("GraphTitle.TLabel", font=("Segoe UI", 11, "bold"))

        outer = ttk.Frame(root, padding=16)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="STCC4 live environment", style="Header.TLabel").pack(anchor="w")

        self._connection = tk.StringVar(value="Starting…")
        ttk.Label(outer, textvariable=self._connection).pack(anchor="w", pady=(2, 12))

        cards = ttk.Frame(outer)
        cards.pack(fill="x")
        cards.columnconfigure((0, 1, 2), weight=1, uniform="card")

        self._co2 = tk.StringVar(value="—")
        self._temperature = tk.StringVar(value="—")
        self._humidity = tk.StringVar(value="—")
        self._make_card(cards, 0, "CO₂", self._co2, "ppm")
        self._make_card(cards, 1, "Temperature", self._temperature, "°C")
        self._make_card(cards, 2, "Humidity", self._humidity, "% RH")

        detail = ttk.Frame(outer, padding=(0, 12))
        detail.pack(fill="x")
        self._sensor_state = tk.StringVar(value="Sensor: waiting")
        self._servo_state = tk.StringVar(value="Servo: —")
        ttk.Label(detail, textvariable=self._sensor_state).pack(side="left")
        ttk.Label(detail, textvariable=self._servo_state).pack(side="right")

        controls = ttk.LabelFrame(outer, text="Servo control", padding=10)
        controls.pack(fill="x", pady=(0, 10))
        self._servo_angle = tk.DoubleVar(value=90)
        self._servo_angle_text = tk.StringVar(value="90°")
        self._servo_slider = ttk.Scale(
            controls,
            from_=0,
            to=180,
            variable=self._servo_angle,
            command=self._slider_changed,
        )
        self._servo_slider.pack(side="left", fill="x", expand=True, padx=(0, 8))
        ttk.Label(controls, textvariable=self._servo_angle_text, width=5).pack(side="left")
        self._hold_button = ttk.Button(controls, text="Hold at angle", command=self._hold_servo)
        self._hold_button.pack(side="left", padx=4)
        self._sweep_button = ttk.Button(
            controls, text="Start slow endpoints", command=self._start_sweep
        )
        self._sweep_button.pack(side="left", padx=4)
        self._co2_button = ttk.Button(
            controls, text="CO₂ auto: 0/179 @ 1000 ppm", command=self._start_co2_auto
        )
        self._co2_button.pack(side="left", padx=4)
        self._off_button = ttk.Button(controls, text="Detach", command=self._detach_servo)
        self._off_button.pack(side="left", padx=(4, 0))
        self._command_state = tk.StringVar(value="Controls disabled until connected")
        ttk.Label(outer, textvariable=self._command_state).pack(anchor="w", pady=(0, 8))
        self._control_widgets = [
            self._servo_slider,
            self._hold_button,
            self._sweep_button,
            self._co2_button,
            self._off_button,
        ]
        self._set_controls_enabled(False)

        graphs = ttk.Frame(outer)
        graphs.pack(fill="both", expand=True)
        graphs.rowconfigure((0, 1, 2), weight=1, uniform="graph")
        graphs.columnconfigure(0, weight=1)
        self._co2_graph = TrendCanvas(graphs, "CO₂ trend", "ppm", "#48c6ef")
        self._temperature_graph = TrendCanvas(
            graphs, "Temperature trend", "°C", "#ffad5a"
        )
        self._humidity_graph = TrendCanvas(
            graphs, "Humidity trend", "%", "#7adf9b"
        )
        self._co2_graph.grid(row=0, column=0, sticky="nsew")
        self._temperature_graph.grid(row=1, column=0, sticky="nsew")
        self._humidity_graph.grid(row=2, column=0, sticky="nsew")

        self._source.start()
        root.after(100, self._drain_events)

    @staticmethod
    def _make_card(
        parent: ttk.Frame,
        column: int,
        title: str,
        value: tk.StringVar,
        units: str,
    ) -> None:
        card = ttk.LabelFrame(parent, text=title, padding=12)
        card.grid(row=0, column=column, padx=4, sticky="nsew")
        ttk.Label(card, textvariable=value, style="Value.TLabel").pack(side="left")
        ttk.Label(card, text=units).pack(side="left", padx=(6, 0), pady=(10, 0))

    def _drain_events(self) -> None:
        try:
            while True:
                event = self._events.get_nowait()
                if event.kind in {"status", "warning", "fatal"}:
                    self._connection.set(event.message)
                    if event.kind == "fatal":
                        self._set_controls_enabled(False)
                elif event.kind == "connected":
                    self._connection.set(event.message)
                    self._set_controls_enabled(True)
                    self._command_state.set("Ready")
                elif event.kind == "disconnected":
                    self._connection.set(event.message)
                    self._set_controls_enabled(False)
                    self._pending_mode = None
                    self._command_state.set("Disconnected; queued commands were dropped")
                elif event.kind == "command_queued":
                    self._command_state.set("Queued for one send attempt")
                elif event.kind == "command_sent":
                    try:
                        self._pending_mode, _angle = validate_servo_command(event.command)
                    except TelemetryError:
                        self._pending_mode = None
                    self._command_state.set(event.message)
                elif event.kind in {"command_dropped", "command_uncertain"}:
                    self._pending_mode = None
                    self._command_state.set(event.message)
                elif event.kind == "sample" and event.sample is not None:
                    self._apply_sample(event.sample)
        except queue.Empty:
            pass
        self._root.after(100, self._drain_events)

    def _apply_sample(self, sample: Telemetry) -> None:
        self._servo_state.set(
            f"Servo: {sample.servo_deg}° · {sample.servo_mode} · pin 23"
        )
        if self._pending_mode == sample.servo_mode:
            self._command_state.set(f"Confirmed by telemetry: {sample.servo_mode}")
            self._pending_mode = None
        if not sample.sensor_ok:
            self._co2.set("—")
            self._temperature.set("—")
            self._humidity.set("—")
            self._sensor_state.set(f"Sensor: offline ({sample.error})")
            return

        assert sample.co2_ppm is not None
        assert sample.temperature_c is not None
        assert sample.humidity_pct is not None
        assert sample.status is not None
        self._co2.set(str(sample.co2_ppm))
        self._temperature.set(f"{sample.temperature_c:.1f}")
        self._humidity.set(f"{sample.humidity_pct:.1f}")

        if sample.warmup:
            state = "warming up (first 20 seconds)"
        elif sample.status == 0:
            state = "online"
        else:
            state = f"status 0x{sample.status:04X}"
        self._sensor_state.set(f"Sensor: {state}")

        self._co2_graph.add(sample.co2_ppm)
        self._temperature_graph.add(sample.temperature_c)
        self._humidity_graph.add(sample.humidity_pct)

    def _slider_changed(self, value: str) -> None:
        self._servo_angle_text.set(f"{int(round(float(value)))}°")

    def _set_controls_enabled(self, enabled: bool) -> None:
        state = ["!disabled"] if enabled else ["disabled"]
        for widget in self._control_widgets:
            widget.state(state)

    def _send_servo_command(self, command: str) -> None:
        mode, _angle = validate_servo_command(command)
        if self._source.send_command(command):
            self._pending_mode = mode
            self._command_state.set("Queued for one send attempt")
        else:
            self._pending_mode = None
            self._command_state.set("Not sent: disconnected or command queue full")

    def _hold_servo(self) -> None:
        angle = max(0, min(180, int(round(self._servo_angle.get()))))
        self._send_servo_command(f"SERVO:HOLD:{angle}\n")

    def _start_sweep(self) -> None:
        self._send_servo_command("SERVO:SWEEP\n")

    def _start_co2_auto(self) -> None:
        self._send_servo_command("SERVO:CO2\n")

    def _detach_servo(self) -> None:
        self._send_servo_command("SERVO:OFF\n")

    def close(self) -> None:
        self._source.stop()
        self._root.destroy()


def _positive_baud(value: str) -> int:
    parsed = int(value)
    if parsed <= 0:
        raise argparse.ArgumentTypeError("baud must be positive")
    return parsed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", help="explicit serial port, such as COM7")
    parser.add_argument("--baud", type=_positive_baud, default=115200)
    parser.add_argument(
        "--demo",
        action="store_true",
        help="show deterministic fake telemetry without opening hardware",
    )
    args = parser.parse_args()

    events: queue.Queue[SourceEvent] = queue.Queue(maxsize=1000)
    source: TelemetrySource
    if args.demo:
        source = DemoTelemetrySource(events)
    else:
        source = SerialTelemetrySource(events, args.port, args.baud)

    root = tk.Tk()
    VisualizerApp(root, events, source)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
