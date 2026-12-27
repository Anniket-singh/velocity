import subprocess
import sys

from velocity.main import main


def test_main_prints_startup_message(capsys):
    main()

    captured = capsys.readouterr()

    assert captured.out == "Velocity initialized successfully.\n"


def test_import_has_no_startup_side_effects():
    result = subprocess.run(
        [sys.executable, "-c", "import velocity.main"],
        capture_output=True,
        text=True,
        timeout=10,
        check=True,
    )

    assert result.stdout == ""
    assert result.stderr == ""
