"""The full ``--self-test`` path in-process, including the Qt check (ADR 0008)."""

from __future__ import annotations

import pytest
from pytestqt.qtbot import QtBot

from audio_effects import bootstrap


def test_self_test_passes(qtbot: QtBot, capsys: pytest.CaptureFixture[str]) -> None:
    del qtbot  # Requested so pytest-qt owns the QApplication the Qt check reuses.

    code = bootstrap.run(data_dir=None, self_test=True, log_level="WARNING")

    out = capsys.readouterr().out
    assert code == bootstrap.EXIT_OK, out
    assert "[PASS] Qt" in out
    assert "Self-test PASSED: 4/4 checks passed." in out
