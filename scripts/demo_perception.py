from time import perf_counter, sleep

from velocity.perception.frame_buffer import LatestFrameBuffer
from velocity.perception.pipeline import capture_and_publish
from velocity.perception.screen import ScreenObserver


def main():
    buffer = LatestFrameBuffer()

    fps = 10
    interval = 1 / fps

    try:
        with ScreenObserver() as observer:
            while True:
                start = perf_counter()

                frame = capture_and_publish(observer, buffer)

                elapsed = perf_counter() - start

                latest = buffer.snapshot()

                print(
                    f"Frame: {frame.frame_id:04d} | "
                    f"Revision: {frame.screen_revision:04d} | "
                    f"Latest: {latest.frame_id:04d} | "
                    f"Time: {elapsed * 1000:.2f} ms"
                )

                sleep(max(0, interval - elapsed))

    except KeyboardInterrupt:
        print("\nScreen perception stopped.")


if __name__ == "__main__":
    main()
