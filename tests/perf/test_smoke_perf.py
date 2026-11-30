"""Performance smoke test: proves pytest-benchmark is wired up.

The real G3 targets (Phase A <= 300 ms, full <= 3 s on a 3-minute stereo file) arrive with the
renderer (08 §8 T10).
"""

from __future__ import annotations

import pedalboard
from pytest_benchmark.fixture import BenchmarkFixture

from audiogen import generate_tone

SAMPLE_RATE = 44_100


def test_gain_on_three_minutes_of_stereo(benchmark: BenchmarkFixture) -> None:
    audio = generate_tone(seconds=180.0, sample_rate=SAMPLE_RATE, channels=2)
    gain = pedalboard.Gain(gain_db=-3.0)

    out = benchmark(gain, audio, SAMPLE_RATE)

    assert out.shape == audio.shape
