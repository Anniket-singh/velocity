from dataclasses import replace

import pytest

from velocity.core.models import ScreenFrame
from velocity.perception.change_detector import ChangeDetector


def make_frame(value=0, frame_id=1):
    return ScreenFrame(
        frame_id=frame_id,
        captured_at_ns=frame_id,
        screen_revision=1,
        image=bytes([value, value, value, 255]) * (128 * 128),
        width=128,
        height=128,
    )


def test_first_frame_is_meaningful():
    detector = ChangeDetector()

    assert detector.has_changed(make_frame())


def test_identical_frame_is_ignored():
    detector = ChangeDetector()

    detector.has_changed(make_frame())

    assert not detector.has_changed(make_frame(frame_id=2))


def test_significant_change_is_detected():
    detector = ChangeDetector()

    detector.has_changed(make_frame())

    assert detector.has_changed(make_frame(255, frame_id=2))


def test_small_color_difference_is_ignored():
    detector = ChangeDetector()

    detector.has_changed(make_frame())

    assert not detector.has_changed(make_frame(5, frame_id=2))


def test_gradual_changes_accumulate():
    detector = ChangeDetector()

    detector.has_changed(make_frame())

    assert not detector.has_changed(make_frame(10, frame_id=2))
    assert not detector.has_changed(make_frame(15, frame_id=3))
    assert detector.has_changed(make_frame(25, frame_id=4))


def test_reference_updates_after_meaningful_change():
    detector = ChangeDetector()

    detector.has_changed(make_frame())
    detector.has_changed(make_frame(100, frame_id=2))

    assert not detector.has_changed(make_frame(100, frame_id=3))


def test_monitor_geometry_change():
    detector = ChangeDetector()

    frame = make_frame()
    detector.has_changed(frame)

    moved = replace(
        frame,
        frame_id=2,
        monitor_left=-128,
    )

    assert detector.has_changed(moved)


def test_alpha_channel_is_ignored():
    detector = ChangeDetector()

    frame = make_frame()
    detector.has_changed(frame)

    updated = replace(
        frame,
        frame_id=2,
        image=bytes([0, 0, 0, 100]) * (128 * 128),
    )

    assert not detector.has_changed(updated)


def test_local_region_change():
    detector = ChangeDetector(
        sample_step=1,
        region_size=16,
        change_threshold=0.5,
        region_threshold=0.1,
    )

    frame = make_frame()
    detector.has_changed(frame)

    pixels = bytearray(frame.image)

    for row in range(16):
        start = row * frame.width * 4
        pixels[start : start + 64] = bytes([255] * 64)

    updated = replace(
        frame,
        frame_id=2,
        image=bytes(pixels),
    )

    assert detector.has_changed(updated)


def test_decreasing_brightness_is_detected():
    detector = ChangeDetector()

    detector.has_changed(make_frame(250))

    assert detector.has_changed(make_frame(10, frame_id=2))


@pytest.mark.parametrize(
    "settings",
    [
        {"sample_step": 0},
        {"pixel_threshold": 256},
        {"change_threshold": 0},
        {"region_threshold": 1.5},
        {"region_size": 0},
    ],
)
def test_invalid_configuration(settings):
    with pytest.raises(ValueError):
        ChangeDetector(**settings)
