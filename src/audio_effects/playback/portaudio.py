"""PortAudio library information (via sounddevice)."""

from __future__ import annotations

import sounddevice


def portaudio_version() -> str:
    """Return the PortAudio version text. Importing sounddevice loads the PortAudio DLL."""
    _, text = sounddevice.get_portaudio_version()
    return str(text)
