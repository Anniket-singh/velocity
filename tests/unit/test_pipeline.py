from unittest.mock import Mock

import pytest

from velocity.core.models import ScreenFrame
from velocity.perception.frame_buffer import LatestFrameBuffer
from velocity.perception.pipeline import capture_and_publish
from velocity.perception.screen import ScreenObserver


def test_capture_and_publish():
    frame = ScreenFrame(
        frame_id=1,
        captured_at_ns=1,
        screen_revision=1,
        image=bytes(16),
        width=2,
        height=2,
    )

    observer = Mock(spec=ScreenObserver)
    observer.capture.return_value = frame

    buffer = LatestFrameBuffer()

    result = capture_and_publish(observer, buffer)

    assert result is frame
    assert buffer.snapshot() is frame

    observer.capture.assert_called_once()


def test_failed_capture_preserves_previous_frame():
    frame = ScreenFrame(
        frame_id=1,
        captured_at_ns=1,
        screen_revision=1,
        image=bytes(16),
        width=2,
        height=2,
    )

    observer = Mock(spec=ScreenObserver)
    observer.capture.side_effect = RuntimeError("Capture failed")

    buffer = LatestFrameBuffer()
    buffer.publish(frame)

    with pytest.raises(RuntimeError):
        capture_and_publish(observer, buffer)

    assert buffer.snapshot() is frame
