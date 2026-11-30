"""Rendering: turn a chain snapshot and a clip into processed audio.

Provides the ``Renderer`` (windowed Phase A preview, full and chunked renders, whole-clip
effects, the effect tail stage and the final limiter stage) and the waveform peak cache.
Renders are cancellable between chunks of about one second (ADR 0005, BR-07, BR-11).
"""

from __future__ import annotations
