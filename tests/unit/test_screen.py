from types import SimpleNamespace

import pytest

from velocity.perception.screen import ScreenObserver


class FakeCamera:
    def __init__(self):
        self.monitors = [
            {"left": 0, "top": 0, "width": 2, "height": 2},
            {"left": -2, "top": 0, "width": 2, "height": 2},
        ]

        self.image = bytearray(16)
        self.closed = False

    def grab(self, monitor):
        return SimpleNamespace(
            width=monitor["width"],
            height=monitor["height"],
            bgra=self.image,
        )

    def close(self):
        self.closed = True


@pytest.fixture
def camera(monkeypatch):
    fake = FakeCamera()

    monkeypatch.setattr(
        "velocity.perception.screen.mss",
        lambda: fake,
    )

    return fake


def test_capture(camera):
    with ScreenObserver() as observer:
        frame = observer.capture()

        assert frame.frame_id == 1
        assert frame.screen_revision == 1
        assert frame.width == 2
        assert frame.height == 2
        assert frame.monitor_left == -2
        assert frame.size_bytes == 16


def test_frame_ids_and_timestamps(camera):
    with ScreenObserver() as observer:
        first = observer.capture()
        second = observer.capture()

        assert second.frame_id == first.frame_id + 1
        assert second.captured_at_ns >= first.captured_at_ns


def test_unchanged_screen_preserves_revision(camera):
    with ScreenObserver() as observer:
        first = observer.capture()
        second = observer.capture()

        assert first.screen_revision == second.screen_revision


def test_changed_screen_increments_revision(camera):
    with ScreenObserver() as observer:
        first = observer.capture()

        camera.image[:] = bytes([255] * 16)

        second = observer.capture()

        assert second.screen_revision == first.screen_revision + 1


def test_captured_pixels_are_immutable(camera):
    with ScreenObserver() as observer:
        frame = observer.capture()

        camera.image[0] = 255

        assert frame.image[0] == 0


def test_resource_cleanup(camera):
    with ScreenObserver():
        assert not camera.closed

    assert camera.closed


def test_cleanup_after_exception(camera):
    with pytest.raises(RuntimeError):
        with ScreenObserver():
            raise RuntimeError("Simulated failure")

    assert camera.closed


def test_capture_without_opening():
    observer = ScreenObserver()

    with pytest.raises(RuntimeError):
        observer.capture()


def test_invalid_monitor(camera):
    with ScreenObserver(monitor_index=5) as observer:
        with pytest.raises(ValueError):
            observer.capture()


def test_close_is_idempotent(camera):
    with ScreenObserver() as observer:
        observer.close()
        observer.close()

    assert camera.closed


def test_failed_capture_does_not_consume_frame_id(camera):
    with ScreenObserver() as observer:
        camera.image = bytearray(4)

        with pytest.raises(ValueError):
            observer.capture()

        camera.image = bytearray(16)

        assert observer.capture().frame_id == 1
