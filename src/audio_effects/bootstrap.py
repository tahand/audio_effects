"""Composition root: build the adapters and services, then start Qt.

This is one of only three places (with ``__main__`` and ``ui``) allowed to import PySide6.
So far it configures logging, runs the self-test or shows the main window; the data root,
single-instance lock, crash handler and services are wired in by later tasks.
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

from audio_effects import APP_NAME, __version__
from audio_effects.services.selftest import CheckResult, format_report, run_check, run_core_checks

logger = logging.getLogger(__name__)

EXIT_OK = 0
EXIT_FAILURE = 1


def run(*, data_dir: Path | None, self_test: bool, log_level: str) -> int:
    """Run the application and return the process exit code."""
    # Console-only logging for now. The rotating file log in <data root>\logs (ADR 0010)
    # arrives with the platform package. A windowed exe may have no stderr, so guard for None.
    if sys.stderr is not None:
        logging.basicConfig(
            level=log_level,
            format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
        )
    logger.info("%s %s starting", APP_NAME, __version__)
    if data_dir is not None:
        # Paths are personal data, so they are only logged at DEBUG (ADR 0010).
        logger.debug("Data root override: %s", data_dir)

    if self_test:
        _close_splash()
        return _run_self_test()
    return _run_gui()


def _close_splash() -> None:
    """Close the PyInstaller splash screen (ADR 0007), which exists only in the frozen exe."""
    if not getattr(sys, "frozen", False):
        return
    try:
        import pyi_splash  # type: ignore[import-not-found]  # Injected by the bootloader.
    except ImportError:  # Built without a splash screen.
        return
    pyi_splash.close()


def _check_qt() -> str:
    """Create the application and main window without showing it (proves the Qt plugins load)."""
    from PySide6 import __version__ as pyside_version
    from PySide6.QtWidgets import QApplication

    from audio_effects.ui.main_window import MainWindow

    app = QApplication.instance() or QApplication([sys.argv[0]])
    window = MainWindow()
    try:
        platform = QApplication.platformName()
        if not platform:
            raise AssertionError("no Qt platform plugin loaded")
    finally:
        window.deleteLater()
    del app
    return f"PySide6 {pyside_version}, platform '{platform}'"


def _run_self_test() -> int:
    """Headless self-test (ADR 0008): print a summary, exit 0 if every check passed."""
    results: list[CheckResult] = [*run_core_checks(), run_check("Qt", _check_qt)]
    report = format_report(results)
    # The summary is the command's output, so it goes to stdout rather than the log. A
    # windowed exe has no stdout unless the caller redirects it, so guard for None.
    if sys.stdout is not None:
        sys.stdout.write(f"{APP_NAME} {__version__} self-test\n{report}\n")
        sys.stdout.flush()
    passed = all(r.passed for r in results)
    logger.log(logging.INFO if passed else logging.ERROR, "%s", report.splitlines()[-1])
    return EXIT_OK if passed else EXIT_FAILURE


def _run_gui() -> int:
    """Create the Qt application and show the main window."""
    from PySide6.QtWidgets import QApplication

    from audio_effects.ui.main_window import MainWindow

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(__version__)
    app.setStyle("Fusion")

    window = MainWindow()
    window.show()
    _close_splash()
    return app.exec()
