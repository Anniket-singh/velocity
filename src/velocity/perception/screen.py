from dataclasses import replace
from time import perf_counter_ns

from mss import mss

from velocity.core.models import ScreenFrame
from velocity.perception.change_detector import ChangeDetector


class ScreenObserver:
    """Capture and version immutable desktop observations."""

    def __init__(
        self,
        monitor_index: int = 1,
        detector: ChangeDetector | None = None,
    ) -> None:
        if type(monitor_index) is not int or monitor_index < 1:
            raise ValueError("monitor_index must be a positive integer")

        self._monitor_index = monitor_index

        self._detector = detector if detector is not None else ChangeDetector()

        self._camera = None
        self._frame_id = 0
        self._screen_revision = 0

    def __enter__(self):
        if self._camera is not None:
            raise RuntimeError("ScreenObserver is already open")

        self._camera = mss()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()

    def close(self) -> None:
        if self._camera is not None:
            camera = self._camera
            self._camera = None
            camera.close()

    def capture(self) -> ScreenFrame:
        if self._camera is None:
            raise RuntimeError("ScreenObserver is not open")

        monitors = self._camera.monitors

        if self._monitor_index >= len(monitors):
            raise ValueError("Selected monitor does not exist")

        monitor = monitors[self._monitor_index]

        screenshot = self._camera.grab(monitor)

        captured_at_ns = perf_counter_ns()

        image = bytes(screenshot.bgra)

        next_frame_id = self._frame_id + 1

        frame = ScreenFrame(
            frame_id=next_frame_id,
            captured_at_ns=captured_at_ns,
            screen_revision=max(1, self._screen_revision),
            image=image,
            width=screenshot.width,
            height=screenshot.height,
            monitor_left=monitor["left"],
            monitor_top=monitor["top"],
        )

        changed = self._detector.has_changed(frame)

        if changed:
            self._screen_revision += 1

        self._frame_id = next_frame_id

        return replace(
            frame,
            screen_revision=self._screen_revision,
        )
