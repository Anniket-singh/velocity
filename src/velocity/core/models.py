from dataclasses import dataclass, field
from math import isfinite


@dataclass(frozen=True, slots=True)
class ScreenFrame:
    """Immutable screen observation containing raw BGRA pixels."""

    frame_id: int
    captured_at_ns: int
    screen_revision: int

    image: bytes = field(repr=False)

    width: int
    height: int

    monitor_left: int = 0
    monitor_top: int = 0

    scale_x: float | None = None
    scale_y: float | None = None

    foreground_identity: str | None = field(
        default=None,
        repr=False,
    )

    def __post_init__(self) -> None:
        integer_fields = (
            "frame_id",
            "captured_at_ns",
            "screen_revision",
            "width",
            "height",
            "monitor_left",
            "monitor_top",
        )

        for name in integer_fields:
            if type(getattr(self, name)) is not int:
                raise TypeError(f"{name} must be an integer")

        if self.frame_id < 1:
            raise ValueError("frame_id must be positive")

        if self.captured_at_ns < 0:
            raise ValueError("captured_at_ns cannot be negative")

        if self.screen_revision < 1:
            raise ValueError("screen_revision must be positive")

        if self.screen_revision > self.frame_id:
            raise ValueError("screen_revision cannot exceed frame_id")

        if self.width <= 0 or self.height <= 0:
            raise ValueError("Frame dimensions must be positive")

        if type(self.image) is not bytes:
            raise TypeError("image must contain immutable bytes")

        expected_size = self.width * self.height * 4

        if len(self.image) != expected_size:
            raise ValueError("Invalid BGRA image size")

        for scale in (self.scale_x, self.scale_y):
            if scale is not None:
                if type(scale) not in (int, float):
                    raise TypeError("Monitor scale must be numeric")

                if not isfinite(scale) or scale <= 0:
                    raise ValueError("Monitor scale must be finite and positive")

        if (self.scale_x is None) != (self.scale_y is None):
            raise ValueError("Both monitor scales must be known or unknown")

        if self.foreground_identity is not None:
            if type(self.foreground_identity) is not str:
                raise TypeError("foreground_identity must be a string")

    @property
    def size_bytes(self) -> int:
        return len(self.image)
