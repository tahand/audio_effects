"""Audio Effects: apply an ordered chain of effects to an audio file and export a new file.

The package is a modular monolith (ADR 0001). Layering, enforced by import-linter, runs
``ui`` > ``services`` > (``export``, ``library``, ``storage``, ``playback``) > ``engine`` >
``effects`` > ``domain``. Only ``ui``, ``bootstrap`` and ``__main__`` may import PySide6.
"""

from __future__ import annotations

__all__ = ["APP_NAME", "__version__"]

__version__ = "0.0.1"

APP_NAME = "Audio Effects"
