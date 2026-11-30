# ADR 0002: GPLv3 licence, with pedalboard as the DSP engine

Status: Proposed (2026-11-30). The user confirmed the licence choice in the analysis Q&A.

## Context
Effect quality (R5) and preview latency (R4/G3) are the main product risks. Hand-written NumPy/SciPy reverb, chorus and phaser are slow to build well, and pure-Python loops are too slow for feedback effects. Spotify's **pedalboard** (a JUCE-based C++ core) provides high-quality, fast, GIL-releasing effects: Reverb, Delay, Chorus, Phaser, Compressor, Limiter, Gain, Distortion, Bitcrush, low-pass/high-pass/shelf/peak filters, PitchShift and Resample. It is licensed **GPLv3**.

## Decision
- Release Audio Effects as **open source under GPLv3**.
- Use **pedalboard** for every effect it provides natively.
- Write a small set of **custom NumPy effects** where pedalboard has no equivalent or needs wrapping: Reverse echo (reverse → pedalboard Delay/Reverb → reverse), Reverse, Speed change, Tremolo, Vibrato, Flanger (if pedalboard Chorus settings do not suffice), Fade in/out, Normalize, and Telephone/Radio (a preset filter chain).
- Do **not** bundle SciPy unless a later effect really needs it (this saves about 30–50 MB, G7).

## Consequences
- + Studio-grade effects and fast rendering from day one, with much less DSP code to write and maintain.
- + Pitch shift that keeps the tempo (a stretch goal) becomes almost free.
- − The whole app must stay GPLv3-compatible. Every other dependency must be GPLv3-compatible (PySide6 LGPLv3, NumPy BSD, sounddevice MIT, PortAudio MIT, LAME/libsndfile LGPL: all compatible).
- − The repo must carry `LICENSE` (GPLv3) and `THIRD_PARTY_NOTICES`, and the app needs an About/Licences screen. Each release must point to the matching source tag.
- − We depend on pedalboard's release cadence and Windows wheels for Python 3.12. Pin the version and check it in CI.
