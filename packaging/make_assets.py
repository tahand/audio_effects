"""Generate ``app.ico`` and ``splash.png`` for the PyInstaller build (ADR 0007).

Placeholder artwork drawn with Qt in the 07 §7 accent colour, so the binaries in the repo can
be regenerated from code. Run from the repo root: ``uv run python packaging/make_assets.py``.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (
    QColor,
    QFont,
    QFontDatabase,
    QGuiApplication,
    QImage,
    QPainter,
    QPainterPath,
    QPen,
)

HERE = Path(__file__).resolve().parent
ACCENT = QColor("#0B5FBF")  # 07 §7 token `accent` (light)
ON_ACCENT = QColor("#FFFFFF")  # 07 §7 token `on-accent` (light)
# A stylised waveform: bar heights as fractions of the available height.
BARS = (0.25, 0.5, 0.8, 1.0, 0.65, 0.9, 0.45, 0.3)


def _draw_waveform(painter: QPainter, area: QRectF) -> None:
    bar_pitch = area.width() / len(BARS)
    pen = QPen(ON_ACCENT, bar_pitch * 0.55, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
    painter.setPen(pen)
    for i, height in enumerate(BARS):
        x = area.left() + bar_pitch * (i + 0.5)
        half = area.height() * height / 2
        painter.drawLine(QPointF(x, area.center().y() - half), QPointF(x, area.center().y() + half))


def make_icon(size: int = 256) -> QImage:
    """A rounded accent square with a white waveform."""
    image = QImage(size, size, QImage.Format.Format_ARGB32)
    image.fill(Qt.GlobalColor.transparent)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    path = QPainterPath()
    path.addRoundedRect(QRectF(0, 0, size, size), size * 0.2, size * 0.2)
    painter.fillPath(path, ACCENT)
    margin = size * 0.22
    _draw_waveform(painter, QRectF(margin, margin, size - 2 * margin, size - 2 * margin))
    painter.end()
    return image


def _load_ui_font() -> str:
    """Register Segoe UI Semibold and return its family name.

    The offscreen platform does not see the system fonts, so load the file directly.
    """
    font_file = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts" / "seguisb.ttf"
    font_id = QFontDatabase.addApplicationFont(str(font_file))
    families = QFontDatabase.applicationFontFamilies(font_id) if font_id >= 0 else []
    if not families:
        raise RuntimeError(f"Could not load the splash font from {font_file}")
    return families[0]


def make_splash(width: int = 480, height: int = 270) -> QImage:
    """The start-up splash shown while the one-file exe unpacks."""
    family = _load_ui_font()
    image = QImage(width, height, QImage.Format.Format_RGB32)
    image.fill(ACCENT)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    _draw_waveform(painter, QRectF(width / 2 - 60, 50, 120, 80))
    painter.setPen(ON_ACCENT)
    painter.setFont(QFont(family, 22))
    painter.drawText(QRectF(0, 150, width, 40), Qt.AlignmentFlag.AlignCenter, "Audio Effects")
    painter.end()
    return image


def main() -> int:
    """Write both assets next to this script."""
    app = QGuiApplication(sys.argv)
    ok = make_icon().save(str(HERE / "app.ico"), "ICO")
    ok = make_splash().save(str(HERE / "splash.png"), "PNG") and ok
    del app
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
