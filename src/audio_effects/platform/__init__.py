"""Platform: data root resolution, single-instance lock, logging and the crash handler.

Always import this package with absolute imports (``audio_effects.platform``) so it never
shadows the standard library ``platform`` module (08 §5).
"""

from __future__ import annotations
