"""UI smoke tests for the empty main window (08 §8 T1) and the accessible-name rule (07 §10)."""

from __future__ import annotations

from PySide6.QtWidgets import QAbstractButton
from pytestqt.qtbot import QtBot

from audio_effects.ui.main_window import MIN_HEIGHT, MIN_WIDTH, MainWindow


def test_title_and_minimum_size(qtbot: QtBot) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    window.show()

    assert window.windowTitle() == "Audio Effects"
    assert window.minimumWidth() == MIN_WIDTH
    assert window.minimumHeight() == MIN_HEIGHT


def test_every_button_has_an_accessible_name(qtbot: QtBot) -> None:
    # Trivially true today; it guards the rule as the window gains controls (US-01).
    window = MainWindow()
    qtbot.addWidget(window)

    buttons = window.findChildren(QAbstractButton)
    unnamed = [b.objectName() or repr(b) for b in buttons if not b.accessibleName()]
    assert unnamed == []
