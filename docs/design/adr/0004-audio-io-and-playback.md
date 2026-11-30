# ADR 0004: pedalboard.io for file I/O, sounddevice for playback

Status: Proposed (2026-11-30). The MP3 encoding details must be verified in spike S1.

## Context
v1 formats are **WAV, FLAC, OGG and MP3** for both reading and writing, with no FFmpeg (user answer, Q2). Export defaults to the source format, with an optional WAV/FLAC/MP3 override (Q7). MP3 output must be at least 192 kbps or match the source (G5). Playback needs instant A/B switching at the same position, with low latency.

## Decision
- **File I/O:** use `pedalboard.io.AudioFile`. It is already a dependency (ADR 0002), reads all four formats without FFmpeg, supports streaming and seeking (needed for chunked export of long files), and exposes sample rate, channels and duration for the folder listing.
  - **Fallback:** `soundfile` (libsndfile ≥ 1.1, which supports MP3), behind the same `AudioCodec` port, if spike S1 finds gaps in pedalboard's MP3 or OGG writing, quality control or metadata.
  - The source MP3 bitrate is read from the frame header (a small reader of our own, or `mutagen`, which is GPL-2.0+ and compatible) so that output can match it. Output is never below 192 kbps.
- **Playback:** use `sounddevice` (PortAudio, MIT) with an `OutputStream` callback that reads from the **active buffer** (original or processed). A/B switching and preview updates swap the buffer reference atomically and keep the frame position.
- Play at the source sample rate on the default shared-mode host API (MME/DirectSound resample if needed). Validate in S1 that 44.1 kHz and 48 kHz files both play glitch-free.

## Consequences
- + One codec stack, no FFmpeg, and a small footprint.
- + A/B toggling is a pointer swap, so it is instant and sample-accurate.
- − The PortAudio host API needs testing on a few devices (Bluetooth headsets, USB DACs). Device changes while playing must be handled: catch the stream error and offer "Reopen device".
- − If neither codec library can set an MP3 bitrate precisely, G5's "match the source" falls back to "≥ 192 kbps VBR (V2 or better)".
