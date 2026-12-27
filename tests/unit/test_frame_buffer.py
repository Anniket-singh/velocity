from concurrent.futures import ThreadPoolExecutor

from velocity.core.models import ScreenFrame
from velocity.perception.frame_buffer import LatestFrameBuffer


def make_frame(frame_id):
    return ScreenFrame(
        frame_id=frame_id,
        captured_at_ns=frame_id,
        screen_revision=1,
        image=bytes(16),
        width=2,
        height=2,
    )


def test_empty_buffer():
    buffer = LatestFrameBuffer()

    assert buffer.snapshot() is None


def test_publish_frame():
    buffer = LatestFrameBuffer()
    frame = make_frame(1)

    buffer.publish(frame)

    assert buffer.snapshot() is frame


def test_latest_frame_replaces_previous():
    buffer = LatestFrameBuffer()

    buffer.publish(make_frame(1))
    buffer.publish(make_frame(2))

    assert buffer.snapshot().frame_id == 2


def test_snapshot_does_not_remove_frame():
    buffer = LatestFrameBuffer()
    frame = make_frame(1)

    buffer.publish(frame)

    assert buffer.snapshot() is frame
    assert buffer.snapshot() is frame


def test_many_frames_replace_previous():
    buffer = LatestFrameBuffer()

    for frame_id in range(1, 10001):
        buffer.publish(make_frame(frame_id))

    assert buffer.snapshot().frame_id == 10000


def test_concurrent_publish_and_read():
    buffer = LatestFrameBuffer()

    def producer():
        for frame_id in range(1, 1001):
            buffer.publish(make_frame(frame_id))

    def consumer():
        previous_id = 0

        for _ in range(1000):
            frame = buffer.snapshot()

            if frame is not None:
                assert frame.frame_id >= previous_id
                previous_id = frame.frame_id

    with ThreadPoolExecutor(max_workers=2) as executor:
        producer_task = executor.submit(producer)
        consumer_task = executor.submit(consumer)

        producer_task.result()
        consumer_task.result()

    assert buffer.snapshot().frame_id == 1000
