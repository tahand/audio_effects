"""Library: list the supported audio files in a folder and probe their metadata.

Reads duration, format, sample rate and channels without loading the audio, and hosts the
codec adapter that implements the ``AudioCodec`` port. Audio files are untrusted input.
"""

from __future__ import annotations
