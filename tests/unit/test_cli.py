"""Smoke tests for the command-line parser."""

from __future__ import annotations

from pathlib import Path

import pytest

from audio_effects import __version__
from audio_effects.__main__ import build_parser


def test_defaults() -> None:
    args = build_parser().parse_args([])
    assert args.data_dir is None
    assert args.self_test is False
    assert args.log_level == "INFO"


def test_all_options() -> None:
    args = build_parser().parse_args(
        ["--data-dir", "devdata", "--self-test", "--log-level", "debug"]
    )
    assert args.data_dir == Path("devdata")
    assert args.self_test is True
    assert args.log_level == "DEBUG"


def test_rejects_unknown_log_level() -> None:
    with pytest.raises(SystemExit) as exc:
        build_parser().parse_args(["--log-level", "chatty"])
    assert exc.value.code == 2


def test_version(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        build_parser().parse_args(["--version"])
    assert exc.value.code == 0
    assert __version__ in capsys.readouterr().out
