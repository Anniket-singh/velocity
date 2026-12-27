import numpy as np

from velocity.core.models import ScreenFrame


class ChangeDetector:
    """Detect meaningful visual changes against a reference frame."""

    def __init__(
        self,
        sample_step: int = 4,
        pixel_threshold: int = 20,
        change_threshold: float = 0.01,
        region_threshold: float = 0.10,
        region_size: int = 32,
    ) -> None:
        if type(sample_step) is not int or sample_step < 1:
            raise ValueError("sample_step must be a positive integer")

        if type(pixel_threshold) is not int or not 1 <= pixel_threshold <= 255:
            raise ValueError("pixel_threshold must be between 1 and 255")

        if not 0 < change_threshold <= 1:
            raise ValueError("Invalid change threshold")

        if not 0 < region_threshold <= 1:
            raise ValueError("Invalid region threshold")

        if type(region_size) is not int or region_size < 1:
            raise ValueError("region_size must be a positive integer")

        self._sample_step = sample_step
        self._pixel_threshold = pixel_threshold
        self._change_threshold = change_threshold
        self._region_threshold = region_threshold
        self._region_size = region_size

        self._reference: np.ndarray | None = None
        self._geometry: tuple | None = None

    def has_changed(self, frame: ScreenFrame) -> bool:
        pixels = np.frombuffer(frame.image, dtype=np.uint8)

        pixels = pixels.reshape(frame.height, frame.width, 4)

        current = pixels[
            :: self._sample_step,
            :: self._sample_step,
            :3,
        ].astype(np.int16)

        geometry = (
            frame.width,
            frame.height,
            frame.monitor_left,
            frame.monitor_top,
            frame.scale_x,
            frame.scale_y,
            frame.foreground_identity,
        )

        if self._reference is None or geometry != self._geometry:
            self._reference = current
            self._geometry = geometry
            return True

        difference = np.abs(current - self._reference)

        changed_pixels = difference.max(axis=2) >= self._pixel_threshold

        changed_ratio = float(changed_pixels.mean())

        meaningful = changed_ratio >= self._change_threshold or self._has_region_change(
            changed_pixels
        )

        if meaningful:
            self._reference = current

        return meaningful

    def _has_region_change(
        self,
        changed_pixels: np.ndarray,
    ) -> bool:
        height, width = changed_pixels.shape
        size = self._region_size

        for top in range(0, height, size):
            for left in range(0, width, size):
                region = changed_pixels[
                    top : top + size,
                    left : left + size,
                ]

                if region.mean() >= self._region_threshold:
                    return True

        return False
