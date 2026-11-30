"""Unit tests for the self-test service (ADR 0008)."""

from __future__ import annotations

from audio_effects.services.selftest import (
    CheckResult,
    format_report,
    run_check,
    run_core_checks,
)


def test_core_checks_pass() -> None:
    results = run_core_checks()
    assert [r.name for r in results] == ["NumPy", "DSP (pedalboard)", "PortAudio"]
    assert all(r.passed for r in results), format_report(results)


def test_a_raising_check_becomes_a_failure() -> None:
    def broken() -> str:
        raise RuntimeError("boom")

    result = run_check("Broken", broken)
    assert result.passed is False
    assert result.detail == "RuntimeError: boom"


def test_report_verdict() -> None:
    ok = CheckResult("A", True, "fine", 0.001)
    bad = CheckResult("B", False, "broken", 0.002)

    assert format_report([ok]).splitlines()[-1] == "Self-test PASSED: 1/1 checks passed."
    report = format_report([ok, bad])
    assert "[FAIL] B: broken (2 ms)" in report
    assert report.splitlines()[-1] == "Self-test FAILED: 1/2 checks passed."
