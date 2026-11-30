"""DSP smoke test: the generated fixtures and pedalboard agree on the audio layout.

The real per-effect invariant suite arrives with the registry (08 §8 T8).
"""

from __future__ import annotations

import numpy as np
import pedalboard

from audiogen import ToneFactory


def test_tone_layout(make_tone: ToneFactory) -> None:
    audio = make_tone(seconds=0.5, sample_rate=48_000, channels=2)
    assert audio.dtype == np.float32
    assert audio.shape == (2, 24_000)
    assert np.isfinite(audio).all()


def test_pedalboard_unity_gain_is_identity(make_tone: ToneFactory) -> None:
    audio = make_tone(seconds=0.25, channels=2)
    out = pedalboard.Gain(gain_db=0.0)(audio, 44_100)
    assert out.shape == audio.shape
    assert out.dtype == np.float32
    np.testing.assert_allclose(out, audio, atol=1e-6)
