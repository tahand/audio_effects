# ADR 0003: PySide6 (Qt 6 Widgets) for the GUI, with a custom waveform widget

Status: Proposed (2026-11-30)

## Context
The UI is the product (brief §8). It needs sliders with numeric entry, a reorderable effect chain, high-DPI support at 125–150 %, keyboard navigation, light/dark theme following Windows, and a waveform display with original/processed overlay and click-to-seek (user answer, Q6). It must also bundle into one exe of 120 MB or less.

## Decision
- Use **PySide6 Qt Widgets** (not QML). Ship only the QtCore, QtGui and QtWidgets modules; exclude QtMultimedia, QtWebEngine, QtQml and the rest.
- Draw the waveform with a **custom `QWidget` using `QPainter`**, fed by a min/max peak cache computed with NumPy. Do not add pyqtgraph or matplotlib.
- Use the Fusion style plus a palette taken from the Windows colour scheme (Qt 6.5+ `QStyleHints.colorScheme`).

## Consequences
- + Mature widgets, good accessibility and DPI handling, and an official LGPL binding that is compatible with GPLv3.
- + A custom waveform widget is about 200 lines, adds no dependencies and is quick to draw from a peak cache.
- − Qt is the largest dependency, so module trimming must be checked in the packaging spike (ADR 0007).
- − QtMultimedia is deliberately not used for playback, because recent versions pull in FFmpeg libraries (see ADR 0004).
