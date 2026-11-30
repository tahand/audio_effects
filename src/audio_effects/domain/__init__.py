"""Chain editing, the core domain.

Pure Python with no I/O and no imports from the rest of ``audio_effects``. Holds the
``Chain``, ``EffectInstance`` and ``ChainSnapshot`` (with its ``generation``), the
``EffectType`` and ``ParameterSpec`` dataclasses, value clamping, the ``next_export_name``
naming rule (BR-02, BR-03), the ``AudioEffectsError`` hierarchy, and the ``AudioCodec`` and
``Player`` ports (08 §3).
"""

from __future__ import annotations
