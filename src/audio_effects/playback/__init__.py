"""Playback: transport and Original/Processed A/B buffer swapping on the audio device.

The only package that may import ``sounddevice``. The PortAudio callback only reads an atomic
buffer reference; it never allocates, locks or logs (02 §4).
"""

from __future__ import annotations
