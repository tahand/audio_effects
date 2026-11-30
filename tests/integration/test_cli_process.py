"""Integration smoke test: the app starts as a real process (``python -m audio_effects``)."""

from __future__ import annotations

import subprocess
import sys

from audio_effects import __version__


def test_version_runs_as_a_process() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "audio_effects", "--version"],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert __version__ in result.stdout
