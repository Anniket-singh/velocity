from threading import Lock

from velocity.core.models import ScreenFrame


class LatestFrameBuffer:
    """Thread-safe storage for the latest screen observation."""

    def __init__(self) -> None:
        self._latest: ScreenFrame | None = None
        self._lock = Lock()

    def publish(self, frame: ScreenFrame) -> None:
        with self._lock:
            self._latest = frame

    def snapshot(self) -> ScreenFrame | None:
        with self._lock:
            return self._latest
