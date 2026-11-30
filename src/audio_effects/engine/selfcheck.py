"""DSP smoke check for ``--self-test`` (spike S0, 08 §8 T4).

Proves that pedalboard's native code loads and processes audio inside the packaged exe.
T10 replaces this with a render of every registered effect through the real ``Renderer``.
The BR-07 limiter is deliberately not used here: pedalboard's ``Limiter`` is not
level-transparent (see spikes/S0-results.md), and choosing the limiter is part of T10.
"""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
from pedalboard import Reverb

AudioArray = npt.NDArray[np.float32]


def render_check(audio: AudioArray, sample_rate: int) -> AudioArray:
    """Run ``audio`` through a reverb."""
    out: AudioArray = Reverb(room_size=0.5, wet_level=0.3)(audio, sample_rate)
    return out
