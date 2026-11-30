"""The main window (07 S1). Empty at the scaffold stage; US-01 adds the layout and theme."""

from __future__ import annotations

from PySide6.QtWidgets import QMainWindow, QWidget

from audio_effects import APP_NAME

# 07 §1: the minimum window is 960x600 logical pixels.
MIN_WIDTH = 960
MIN_HEIGHT = 600


class MainWindow(QMainWindow):
    """Top-level application window."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(APP_NAME)
        self.setAccessibleName(APP_NAME)
        self.setMinimumSize(MIN_WIDTH, MIN_HEIGHT)
        self.resize(1280, 800)
