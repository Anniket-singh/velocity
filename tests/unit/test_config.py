from dataclasses import FrozenInstanceError

import pytest

from velocity.config import Settings, load_settings


def test_default_settings():
    settings = Settings()

    assert settings.capture_fps == 10
    assert settings.task_timeout_seconds == 30
    assert settings.max_actions == 10
    assert settings.max_replans == 2


def test_settings_are_immutable():
    settings = Settings()

    with pytest.raises(FrozenInstanceError):
        settings.capture_fps = 20


@pytest.mark.parametrize(
    "values",
    [
        {"capture_fps": 0},
        {"capture_fps": -1},
        {"task_timeout_seconds": 0},
        {"max_actions": 0},
        {"max_replans": -1},
    ],
)
def test_invalid_settings_are_rejected(values):
    with pytest.raises(ValueError):
        Settings(**values)


def test_api_key_is_hidden_from_repr():
    settings = Settings(gemini_api_key="fake-test-secret")

    assert "fake-test-secret" not in repr(settings)


def test_load_settings_from_environment(monkeypatch):
    monkeypatch.setenv("CAPTURE_FPS", "20")

    settings = load_settings()

    assert settings.capture_fps == 20


def test_invalid_environment_value(monkeypatch):
    monkeypatch.setenv("CAPTURE_FPS", "invalid")

    with pytest.raises(ValueError):
        load_settings()
