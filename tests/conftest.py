"""Shared test configuration (08 §6).

- Qt runs offscreen, so tests never need a display.
- Tests are marked by folder, so ``-m "not slow and not perf and not ui"`` works without
  every test having to remember its own marker.
- ``tmp_data_root`` gives each test its own data root; tests never touch real user folders.
- ``make_tone`` generates audio in code instead of relying on binary fixtures.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from audiogen import ToneFactory, generate_tone

# Must be set before anything imports Qt; nothing above does.
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

_MARKER_BY_FOLDER = {
    "dsp": "dsp",
    "integration": "slow",
    "ui": "ui",
    "perf": "perf",
}


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Mark each test by the level folder it lives in."""
    tests_root = Path(__file__).parent
    for item in items:
        try:
            level = item.path.relative_to(tests_root).parts[0]
        except ValueError:
            continue
        marker = _MARKER_BY_FOLDER.get(level)
        if marker is not None:
            item.add_marker(marker)


@pytest.fixture
def tmp_data_root(tmp_path: Path) -> Path:
    """An empty, writable data root for one test (what ``--data-dir`` points at)."""
    root = tmp_path / "data"
    root.mkdir()
    return root


@pytest.fixture
def make_tone() -> ToneFactory:
    """Factory fixture for :func:`audiogen.generate_tone`."""
    return generate_tone
