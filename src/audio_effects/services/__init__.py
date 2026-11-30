"""Application services: ``EditingSession``, ``RenderService``, ``ProfileService`` and
``LibraryService``.

These orchestrate the lower packages and stay Qt-free; ``ui/workers.py`` bridges them to Qt
signals and threads.
"""

from __future__ import annotations
