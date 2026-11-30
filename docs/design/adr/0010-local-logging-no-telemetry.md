# ADR 0010: Local rotating logs and crash reports, no telemetry

Status: Proposed (2026-11-30)

## Context
There are no servers and the app collects no personal data (brief §6). The developer still needs diagnostics when a user reports "it crashed on my file" (G8). `--windowed` builds have no console, so uncaught errors vanish.

## Decision
- Use Python `logging` with a `RotatingFileHandler` (1 MB × 3 files) in `<data root>\logs\`. Default level INFO; a `--debug` flag or a setting switches to DEBUG.
- Install `sys.excepthook` and `threading.excepthook` to log the traceback and show a friendly dialog with **"Copy details"** and **"Open log folder"**. Enable `faulthandler` to the log file to catch native crashes.
- Add an "About → Diagnostics" panel with the version, Python, Qt, pedalboard and PortAudio versions, the audio device and the data root.
- **No telemetry and no network calls of any kind** (no update checks in v1). Users choose what to share in a GitHub issue. Logs record file *names* only at DEBUG level.

## Consequences
- + Privacy by design, and nothing to host.
- − Crashes are visible only when users report them. That is acceptable for a hobby OSS tool; a GitHub issue template asks for the diagnostics text.
