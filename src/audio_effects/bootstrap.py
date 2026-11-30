"""Composition root: build the adapters and services, then start Qt.

This is one of only three places (with ``__main__`` and ``ui``) allowed to import PySide6.
At the scaffold stage (08 §8 T1) it only configures logging and shows an empty main window;
the data root, single-instance lock, crash handler and services are wired in by later tasks.
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

from audio_effects import APP_NAME, __version__

logger = logging.getLogger(__name__)

EXIT_OK = 0
EXIT_FAILURE = 1


def run(*, data_dir: Path | None, self_test: bool, log_level: str) -> int:
    """Run the application and return the process exit code."""
    # Console-only logging for now. The rotating file log in <data root>\logs (ADR 0010)
    # arrives with the platform package. A windowed exe has no stderr, so guard for None.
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
        return _run_self_test()
    return _run_gui()


def _run_self_test() -> int:
    """Headless self-test (ADR 0008). Implemented in spike S0 (08 §8 T4)."""
    # Fail rather than pass vacuously, so CI can never mistake the stub for a real check.
    logger.error("The self-test is not implemented yet (08 §8 T4).")
    return EXIT_FAILURE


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
    return app.exec()
