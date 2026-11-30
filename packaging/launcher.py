"""PyInstaller entry script for ``AudioEffects.exe``.

A separate script (rather than ``src/audio_effects/__main__.py``) keeps the package's own
``__main__`` module importable under its real name inside the bundle.
"""

from __future__ import annotations

import sys

from audio_effects.__main__ import main

if __name__ == "__main__":
    sys.exit(main())
