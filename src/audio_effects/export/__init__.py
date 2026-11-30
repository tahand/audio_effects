"""Export: write a new processed file without ever touching the source.

``ExportService`` streams the render into a hidden ``.<stem>.aefx-tmp`` file in the target
folder, then commits it with ``os.rename``, which fails if the target exists. It never uses
``os.replace`` or ``shutil.move`` (BR-01 to BR-05, ADR 0009).
"""

from __future__ import annotations
