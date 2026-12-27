from velocity.core.models import ScreenFrame
from velocity.perception.frame_buffer import LatestFrameBuffer
from velocity.perception.screen import ScreenObserver


def capture_and_publish(
    observer: ScreenObserver,
    buffer: LatestFrameBuffer,
) -> ScreenFrame:
    """Capture an observation and publish it to the latest-frame buffer."""

    frame = observer.capture()

    buffer.publish(frame)

    return frame
