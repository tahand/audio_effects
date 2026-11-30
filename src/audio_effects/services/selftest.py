"""Headless self-test checks (ADR 0008, 08 §5).

This is the spike S0 version: it proves the packaged exe can load NumPy, pedalboard and
PortAudio and process audio. The full version (render every registered effect and built-in
profile, and write through the real export path) grows with T8 to T10.
"""

from __future__ import annotations

import logging
import time
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from audio_effects.engine.selfcheck import render_check
from audio_effects.playback.portaudio import portaudio_version

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class CheckResult:
    """The outcome of one self-test check."""

    name: str
    passed: bool
    detail: str
    seconds: float


def _check_numpy() -> str:
    return f"NumPy {np.__version__}"


def _check_dsp() -> str:
    sample_rate = 44_100
    t = np.arange(sample_rate, dtype=np.float64) / sample_rate
    tone = np.tile(0.5 * np.sin(2.0 * np.pi * 440.0 * t), (2, 1)).astype(np.float32)

    out = render_check(tone, sample_rate)

    if out.shape != tone.shape:
        raise AssertionError(f"shape changed: {tone.shape} -> {out.shape}")
    if out.dtype != np.float32:
        raise AssertionError(f"dtype changed to {out.dtype}")
    if not np.isfinite(out).all():
        raise AssertionError("output contains NaN or Inf")
    if np.array_equal(out, tone):
        raise AssertionError("reverb returned its input unchanged")
    return "reverb on 1 s of stereo"


def _check_portaudio() -> str:
    return portaudio_version()


CORE_CHECKS: tuple[tuple[str, Callable[[], str]], ...] = (
    ("NumPy", _check_numpy),
    ("DSP (pedalboard)", _check_dsp),
    ("PortAudio", _check_portaudio),
)


def run_check(name: str, check: Callable[[], str]) -> CheckResult:
    """Run one check, turning any exception into a failed result."""
    start = time.perf_counter()
    try:
        detail = check()
    except Exception as exc:  # A self-test must report every failure, never crash.
        logger.exception("Self-test check failed: %s", name)
        return CheckResult(name, False, f"{type(exc).__name__}: {exc}", time.perf_counter() - start)
    return CheckResult(name, True, detail, time.perf_counter() - start)


def run_core_checks() -> list[CheckResult]:
    """Run every Qt-free check. The Qt check lives in ``bootstrap``."""
    return [run_check(name, check) for name, check in CORE_CHECKS]


def format_report(results: list[CheckResult]) -> str:
    """A plain-text summary, one line per check, then the overall verdict."""
    lines = [
        f"[{'PASS' if r.passed else 'FAIL'}] {r.name}: {r.detail} ({r.seconds * 1000:.0f} ms)"
        for r in results
    ]
    passed = sum(r.passed for r in results)
    verdict = "PASSED" if passed == len(results) else "FAILED"
    lines.append(f"Self-test {verdict}: {passed}/{len(results)} checks passed.")
    return "\n".join(lines)
