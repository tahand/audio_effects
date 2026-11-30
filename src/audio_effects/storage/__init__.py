"""Storage: versioned JSON profiles (``*.aefx.json``) and ``settings.json``.

Holds ``ProfileRepository``, ``SettingsRepository``, schema validation and ``migrations.py``.
Profiles are untrusted input: parsed only with ``json``, size-limited, validated against the
schema and the effect registry, and clamped (BR-15, amendment A5, 06).
"""

from __future__ import annotations
