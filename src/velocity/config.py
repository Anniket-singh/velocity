import os
from dataclasses import dataclass, field

from dotenv import load_dotenv


@dataclass(frozen=True, slots=True)
class Settings:
    capture_fps: int = 10
    task_timeout_seconds: int = 30
    max_actions: int = 10
    max_replans: int = 2
    gemini_api_key: str | None = field(
        default=None,
        repr=False,
    )

    def __post_init__(self) -> None:
        if self.capture_fps <= 0:
            raise ValueError("capture_fps must be positive")

        if self.task_timeout_seconds <= 0:
            raise ValueError("task timeout must be positive")

        if self.max_actions <= 0:
            raise ValueError("max_actions must be positive")

        if self.max_replans < 0:
            raise ValueError("max_replans cannot be negative")


def load_settings() -> Settings:
    load_dotenv(override=False)

    return Settings(
        capture_fps=int(os.getenv("CAPTURE_FPS", "10")),
        task_timeout_seconds=int(os.getenv("TASK_TIMEOUT_SECONDS", "30")),
        max_actions=int(os.getenv("MAX_ACTIONS", "10")),
        max_replans=int(os.getenv("MAX_REPLANS", "2")),
        gemini_api_key=os.getenv("GEMINI_API_KEY") or None,
    )
