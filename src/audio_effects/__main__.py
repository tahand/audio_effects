"""Command-line entry point.

Usage: ``python -m audio_effects [--data-dir DIR] [--self-test] [--log-level LEVEL]``.
Kept thin on purpose: parse the arguments, then hand over to the composition root in
``bootstrap``. PyInstaller uses this module as the script for the one-file exe (ADR 0007).
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from audio_effects import APP_NAME, __version__

LOG_LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR")


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line parser."""
    parser = argparse.ArgumentParser(
        prog="AudioEffects",
        description=f"{APP_NAME}: apply effects to audio files and export new files.",
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=None,
        metavar="DIR",
        help="Use DIR as the data root for profiles, settings and logs (overrides portable "
        "mode and %%APPDATA%%).",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run the headless self-test, print a summary and exit with 0 (pass) or 1 (fail).",
    )
    parser.add_argument(
        "--log-level",
        type=str.upper,
        choices=LOG_LEVELS,
        default="INFO",
        help="Logging level (default: INFO). File names are only logged at DEBUG.",
    )
    parser.add_argument("--version", action="version", version=f"{APP_NAME} {__version__}")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Parse the arguments and run the app. Returns the process exit code."""
    args = build_parser().parse_args(argv)

    # Imported late so that --help and --version stay fast and never load Qt.
    from audio_effects import bootstrap

    return bootstrap.run(
        data_dir=args.data_dir,
        self_test=args.self_test,
        log_level=args.log_level,
    )


if __name__ == "__main__":
    sys.exit(main())
