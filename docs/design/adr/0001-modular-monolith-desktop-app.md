# ADR 0001: Single-process modular monolith with a Qt-free core

Status: Proposed (2026-11-30)

## Context
Audio Effects is an offline Windows desktop utility. It is built by one developer with Claude Code, it has no servers and no budget, and it must ship as one `.exe` (brief §6). The NFRs that matter are preview latency (G3), start-up time and size (G7), stability (G8) and testability of the DSP and naming logic (G4, G6). Server-side styles (microservices, serverless) do not apply to this product.

## Decision
Build the app as one Python process: a **modular monolith in layers with ports and adapters**.

- The **core** packages (`domain`, `effects`, `engine`, `storage`) are pure Python plus NumPy and pedalboard, with **no Qt imports**. pytest can test them directly.
- The **UI** (PySide6) talks to the core through application services and view models in a Model-View-Presenter style.
- **Adapters** isolate the hardware and the operating system: the audio device (sounddevice), file codecs (pedalboard.io) and the file-system paths.
- Heavy work runs off the UI thread: rendering on a worker thread and playback in the PortAudio callback thread.
- The effect registry is a small in-process "microkernel". Each effect is a descriptor plus a factory. There is **no** loading of plugins from disk in v1.

## Consequences
- + This is the simplest structure that meets the NFRs, with one artefact to build, test and ship.
- + The DSP, naming and profile logic can be unit-tested without a display or an audio device.
- + The boundaries are clear enough for Claude Code to work on one module at a time.
- − Module boundaries are enforced only by convention. Mitigate with an import-linter rule (core must not import `PySide6`).
- − A crash in a native library (codec, PortAudio) takes down the whole app. This is acceptable for a desktop tool; mitigate with validation and a crash log (ADR 0010).
