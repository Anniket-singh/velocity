from dataclasses import FrozenInstanceError, replace
from time import perf_counter_ns

import pytest

from velocity.core.models import ScreenFrame


@pytest.fixture
def frame() -> ScreenFrame:
    return ScreenFrame(
        frame_id=1,
        captured_at_ns=perf_counter_ns(),
        screen_revision=1,
        image=bytes(16),
        width=2,
        height=2,
    )


def test_valid_frame(frame):
    assert frame.frame_id == 1
    assert frame.screen_revision == 1
    assert frame.size_bytes == 16


def test_frame_is_immutable(frame):
    with pytest.raises(FrozenInstanceError):
        frame.width = 10


def test_image_is_immutable(frame):
    with pytest.raises(TypeError):
        frame.image[0] = 255


def test_image_hidden_from_repr(frame):
    assert "image=" not in repr(frame)


def test_foreground_hidden_from_repr(frame):
    updated = replace(frame, foreground_identity="private-window")
    assert "private-window" not in repr(updated)


def test_negative_monitor_coordinates(frame):
    updated = replace(
        frame,
        monitor_left=-1920,
        monitor_top=-1080,
    )

    assert updated.monitor_left == -1920
    assert updated.monitor_top == -1080


def test_unknown_monitor_scale(frame):
    assert frame.scale_x is None
    assert frame.scale_y is None


def test_valid_monitor_scale(frame):
    updated = replace(frame, scale_x=1.25, scale_y=1.25)

    assert updated.scale_x == 1.25
    assert updated.scale_y == 1.25


@pytest.mark.parametrize(
    "changes",
    [
        {"frame_id": 0},
        {"captured_at_ns": -1},
        {"screen_revision": 0},
        {"screen_revision": 2},
        {"width": 0},
        {"height": -1},
        {"image": bytes(12)},
        {"scale_x": 0, "scale_y": 1.0},
        {"scale_x": -1, "scale_y": 1.0},
        {"scale_x": float("nan"), "scale_y": 1.0},
        {"scale_x": float("inf"), "scale_y": 1.0},
        {"scale_x": 1.0},
    ],
)
def test_invalid_values(frame, changes):
    with pytest.raises(ValueError):
        replace(frame, **changes)


@pytest.mark.parametrize(
    "changes",
    [
        {"frame_id": "1"},
        {"width": True},
        {"height": 2.0},
        {"image": bytearray(16)},
        {"monitor_left": "0"},
        {"scale_x": "1.0", "scale_y": 1.0},
        {"foreground_identity": 123},
    ],
)
def test_invalid_types(frame, changes):
    with pytest.raises(TypeError):
        replace(frame, **changes)
