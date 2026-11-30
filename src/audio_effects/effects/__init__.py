"""Effects catalogue.

``registry.py`` is the allow-list of effect types: each has a stable ID, its
``ParameterSpec``s and a factory. Effect IDs and parameter names are a public contract stored
in profiles (07 Appendix A). ``native/`` wraps pedalboard plugins and ``custom/`` holds the
NumPy effects.
"""

from __future__ import annotations
