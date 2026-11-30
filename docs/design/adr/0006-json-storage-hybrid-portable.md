# ADR 0006: Versioned JSON files, hybrid %APPDATA% or portable location

Status: Proposed (2026-11-30). The user confirmed the hybrid storage in the analysis Q&A.

## Context
The only persistent data is user profiles, app settings (recent folders, window state, export preferences) and logs. Profiles must round-trip exactly and survive upgrades (G6), and users must be able to share them as files. The user chose hybrid storage: `%APPDATA%` by default, and next to the exe when a portable marker is present.

## Decision
- **Format:** UTF-8 JSON with a top-level `"schema": "audio-effects/profile"` and an integer `"version"`. Migrations run on load, oldest to newest. Unknown effect IDs or parameters are kept but flagged in the UI, not silently dropped. One profile per file: `*.aefx.json`.
- **Location resolution** (one `AppPaths` service, resolved once at start-up):
  1. If `portable.txt` (or a `data\` folder) exists next to the exe → data root = `<exe dir>\data\`.
  2. Otherwise → `%APPDATA%\AudioEffects\`.
  3. If the portable location is not writable (e.g. a read-only share), fall back to `%APPDATA%` and show a notice.
- **Layout:** `profiles\*.aefx.json`, `settings.json`, `logs\audio-effects.log`.
- **Built-in profiles** ship read-only inside the exe as package data. To edit one, the user first saves a copy.
- **Writes are atomic:** write to `*.tmp` in the same folder, then `os.replace`. Overwriting is fine for app-owned files; this is *not* the export path.
- **Validation:** check the schema with dataclasses and a hand-written validator (no pydantic, to save size), clamp parameters to their declared ranges, reject files over 1 MB, and never use `eval` or pickle.

## Consequences
- + Human-readable, easy to diff and share, no database, works on a USB stick.
- + Versioning makes upgrades safe.
- − No concurrent-write protection. Acceptable because there is one app instance; enforce single-instance per data root with a lock file.
- The detailed schema belongs to the Data stage (04).
