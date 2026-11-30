"""Audio test signals generated in code (08 §6), so tests need few binary fixtures."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import numpy.typing as npt

AudioArray = npt.NDArray[np.float32]
ToneFactory = Callable[..., AudioArray]


def generate_tone(
    *,
    frequency: float = 440.0,
    seconds: float = 1.0,
    sample_rate: int = 44_100,
    channels: int = 2,
    amplitude: float = 0.5,
) -> AudioArray:
    """A sine tone as ``float32`` with shape ``(channels, frames)``, the project's audio layout."""
    frames = round(seconds * sample_rate)
    t = np.arange(frames, dtype=np.float64) / sample_rate
    mono = amplitude * np.sin(2.0 * np.pi * frequency * t)
    return np.tile(mono, (channels, 1)).astype(np.float32)
