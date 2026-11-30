# CLAUDE.md: Audio Effects

## What this is

**Audio Effects** is a portable Windows 10/11 x64 desktop app, shipped as **one `.exe`**. A home user opens a folder, loads an audio file (WAV, FLAC, OGG or MP3), builds an ordered chain of effects, previews it with an Original/Processed A/B switch, and exports a **new** file named `<name>_effect[_n].<ext>`. Sources are never overwritten. Chains can be saved as versioned JSON **profiles**. The app is offline, collects no telemetry and is licensed GPLv3.

**Status:** the design is approved. The scaffold, tooling and CI (08 §8 T1–T3) are merged. Continue with the next open task in [docs/design/08-claude-handoff.md §8](docs/design/08-claude-handoff.md#8-first-tasks-for-claude-code).

## Technology stack

| Area | Choice |
|---|---|
| Language | Python **3.12** x64, managed with **uv** (`uv.lock` committed) |
| GUI | **PySide6 ≥ 6.8** (`PySide6-Essentials`), Qt Widgets, Fusion style plus design tokens, a custom QPainter waveform |
| DSP | **pedalboard** (GPLv3) plus custom **NumPy** effects. No SciPy unless a design change adds it. |
| Audio file I/O | `pedalboard.io.AudioFile` (with `soundfile` as fallback behind the same port, decided in spike S1) |
| Playback | **sounddevice** (PortAudio) |
| Storage | Versioned JSON (`*.aefx.json` profiles, `settings.json`) in the data root. No database and no pydantic. |
| Packaging | **PyInstaller `--onefile --windowed`** from `packaging/AudioEffects.spec`, with Nuitka as the fallback |
| CI/CD | GitHub Actions (`windows-latest`), tag-driven draft GitHub Releases |
| Quality | ruff (lint and format), pyright, import-linter, pytest, pytest-qt, hypothesis, pytest-benchmark, pytest-cov |

## Planned directory structure

```
pyproject.toml  uv.lock  .python-version  LICENSE  THIRD_PARTY_NOTICES.txt  CHANGELOG.md
src/audio_effects/
  __main__.py        # CLI entry: python -m audio_effects [--data-dir DIR] [--self-test] [--log-level]
  bootstrap.py       # composition root: builds adapters and services, starts Qt
  domain/            # Chain, EffectInstance, ChainSnapshot, EffectType/ParameterSpec dataclasses,
                     # clamping, next_export_name(); pure Python, no I/O
  effects/           # registry.py (allow-list), native/ (pedalboard wrappers), custom/ (NumPy)
  engine/            # Renderer, chunking, whole-clip handling, tail, limiter stage, peak cache
  library/           # folder scan, metadata probe
  playback/          # Player port + sounddevice adapter (A/B buffer swap)
  export/            # ExportService: temp file, create-only rename commit
  storage/           # ProfileRepository, SettingsRepository, schema validation, migrations.py
  platform/          # AppPaths/data root, single-instance lock, logging, crash handler
  services/          # EditingSession, RenderService, ProfileService, LibraryService (no Qt)
  ui/                # PySide6 only: main_window, widgets/, dialogs/, viewmodels/, theme/, workers.py
  builtin_profiles/  # Cave, Radio voice, Ghostly whisper, Chipmunk (*.aefx.json, package data)
  resources/         # icons (Lucide SVG), licences, notices, self-test WAV
tests/  unit/  dsp/  integration/  ui/  perf/  packaging/  fixtures/{audio,golden,profiles/v1}
packaging/  AudioEffects.spec  version_info.txt  app.ico  splash.png
spikes/     # throwaway S0–S2 spike code; never imported by src/
.github/    workflows/ci.yml  workflows/release.yml  dependabot.yml
docs/design/  # source of truth (see below)
```

**Layering** is enforced by import-linter, and breaking it fails CI:
`ui` → `services` → (`export`, `library`, `storage`, `playback`, `engine`) → `effects` → `domain`.
- **Only `ui/` and `bootstrap.py` may import PySide6.** Services stay Qt-free, and `ui/workers.py` bridges them to Qt signals and threads.
- `domain/` imports nothing from the project and does no I/O.
- Only `playback/` imports `sounddevice`. Only `effects/`, `engine/` and the codec adapter import `pedalboard`.

## Commands (PowerShell, from the repo root)

| Task | Command |
|---|---|
| Install or sync | `uv sync` |
| Run (dev data root) | `uv run python -m audio_effects --data-dir .\devdata` |
| All tests | `uv run pytest` |
| Fast tests (inner loop) | `uv run pytest -m "not slow and not perf and not ui"` |
| UI tests | `uv run pytest tests/ui` (conftest sets `QT_QPA_PLATFORM=offscreen`) |
| Coverage | `uv run pytest --cov=audio_effects --cov-report=term-missing` |
| Lint and format check | `uv run ruff check .` and `uv run ruff format --check .` |
| Auto-fix and format | `uv run ruff check --fix .` and `uv run ruff format .` |
| Type check | `uv run pyright` |
| Layer check | `uv run lint-imports` |
| Build the exe | `uv run pyinstaller packaging\AudioEffects.spec --noconfirm --clean` |
| Smoke-test the exe | `.\dist\AudioEffects.exe --self-test` (exit code 0 = pass) |

The full local gate (run it before you push) is ruff check, ruff format --check, pyright, lint-imports and the fast tests.

## Coding conventions

- **Types everywhere.** pyright runs in `strict` mode for `domain`, `effects`, `engine`, `export` and `storage`, and in `standard` mode elsewhere. No `Any` leaks out of adapters.
- **Style.** ruff format (line length 100). Use `pathlib.Path`, f-strings, and `from __future__ import annotations`.
- **Domain objects.** Use `@dataclass(frozen=True, slots=True)`. Chain edits return new objects, and snapshots are immutable and carry a `generation`.
- **Audio arrays.** `np.float32`, shape **`(channels, frames)`**, with an `int` sample rate. Never change the channel count or sample rate (G5).
- **Effects** are registered in `effects/registry.py` with an ID, `ParameterSpec`s and a factory. **Effect IDs and parameter names are a public contract** (stored in profiles): never rename or reuse one without a schema migration. The catalogue is defined in [07 Appendix A](docs/design/07-ui-design.md#appendix-a-effect-catalogue-v1).
- **Errors.** Raise subclasses of `AudioEffectsError` that carry a `user_message` (plain English, sentence case, per 07 §8/§12) plus technical detail for the log. Never let an exception reach Qt's event loop unhandled.
- **Threads.** The UI thread never decodes, renders, encodes or does file I/O. The PortAudio callback never allocates, locks, logs or calls Python-heavy code: it only reads an atomic buffer reference.
- **Logging.** Use `logging.getLogger(__name__)`, never `print`. File names and paths are logged **only at DEBUG**.
- **UI.** Use the colour, type and spacing tokens from 07 §7 (in `ui/theme/`), never hard-coded colours. Every interactive widget gets an accessible name. Every disabled control shows its reason (07 §8.4). UI copy is sentence case.
- **Docstrings** on public classes and functions. Comments explain *why*, not *what*.
- **Dependencies.** Add one only if the design allows it. Use `uv add`, and record any new runtime dependency in `THIRD_PARTY_NOTICES.txt` and the About dialog.

## Testing strategy (summary; full detail in 08 §6)

| Level | Location | Marker | Must cover |
|---|---|---|---|
| Unit | `tests/unit` | — | `next_export_name` (exhaustive + hypothesis), chain ops, clamping, profile validation, migrations, data root |
| DSP | `tests/dsp` | `dsp` | Every registered effect: shape, rate and channels preserved, no NaN/Inf, bypass = identity, limiter peak ≤ −1 dBFS, golden files |
| Integration | `tests/integration` | `slow` | Decode → render → encode for WAV/FLAC/OGG/MP3; corrupt files; the export commit race; read-only folder |
| UI | `tests/ui` | `ui` | pytest-qt flows: load, add effect, bypass, export, save/apply profile, undo; every button has an accessible name |
| Performance | `tests/perf` | `perf` | 3-min stereo, 4-effect chain: Phase A ≤ 300 ms, full ≤ 3 s (CI warns only) |
| Packaged | CI step | — | `AudioEffects.exe --self-test` |

Rules: write the test with the code (test first for `domain` and `export`). Never use real user folders: use `tmp_path`. Generate audio fixtures in code where possible. Tests must not need an audio device (use a fake `Player`). Coverage of at least **90 %** for `domain`, `export` and `storage`, and at least **80 %** for the rest of the core. UI is not gated.

## Definition of done

A change is done when **all** of these are true:
1. It implements the behaviour in the referenced design section (UC, BR, screen or ADR), and the PR description cites those IDs.
2. Tests at the right level are added or updated and pass locally. Coverage gates hold.
3. `ruff check`, `ruff format --check`, `pyright` and `lint-imports` are clean.
4. CI is green on `windows-latest`, **including the PyInstaller build and `--self-test`**.
5. Every new user-visible state has its empty, loading and error handling (07 §8), keyboard access and an accessible name.
6. No source-file write path was added. Export still goes through `ExportService` (BR-01 to BR-05).
7. Design docs, `CHANGELOG.md` (under *Unreleased*) and `THIRD_PARTY_NOTICES.txt` are updated where affected.
8. It is merged to `main` through a squash-merged PR with a Conventional Commit title.

## Security and safety rules (non-negotiable)

- **Never modify, move or delete a source audio file.** Open sources read-only. Exports are written to a hidden `.<stem>.aefx-tmp` in the target folder, then committed with `os.rename` (which **fails if the target exists** on Windows). **Never use `os.replace` or `shutil.move` for exports.** On cancel or failure, delete the temp file (BR-01 to BR-05, ADR 0009).
- The app deletes only its own `*.aefx-tmp` leftovers and its own data-root files.
- **No network access at runtime.** No HTTP clients, update checks or telemetry. The only exception is opening the source URL in the user's browser from About.
- **Profiles are untrusted input.** Parse them only with `json` (never pickle, eval or YAML). Reject files over 1 MB. Validate the schema, use the registry as the allow-list for effect IDs, clamp every value, and accept no file paths in profiles (BR-15). Unknown effects are kept as inert data and never executed.
- **Audio files are untrusted input.** Probe metadata before a full decode. Enforce the 30-minute hard limit and the 15-minute warning. Wrap every decode in error handling that shows a friendly message.
- Request no admin rights (`asInvoker`). Write only to the data root and to export targets.
- Commit no secrets. CI uses `GITHUB_TOKEN` with least-privilege `permissions:` only.
- Keep `uv.lock` hash-pinned. Do not add dependencies with GPL-incompatible licences.

## Git workflow

- `main` is protected. Work on a branch named `feature/…`, `fix/…`, `chore/…`, `docs/…`, `spike/…`, `ci/…`, `refactor/…` or `test/…` (lower-case, `[a-z0-9._-]`), then open a PR, which is **squash-merged**.
- Use Conventional Commits, for example `feat(export): commit with create-only rename`. Scopes are package names, or `packaging`, `ci`, `deps`, `docs` or `spike`.
- Pull with `--ff-only`. Never force-push to `main`. Rules are in `.claude/portal-rules.json`.

## Design documents are the source of truth

The files in `docs/design/` define what to build. **If the code and a doc disagree, the doc wins.** If a doc looks wrong, ask the user. Do not silently diverge. **When a design decision changes, update the affected doc (and its ADR) in the same PR**, and add a row to the amendments register in 08 §2.

| Doc | Read before working on |
|---|---|
| [README.md](docs/design/README.md) | Index, status and traceability (FR → UC → screens → data → tests) |
| [00-brief.md](docs/design/00-brief.md) | Anything scope-related. Goals **G1–G8** are the acceptance targets. Check the out-of-scope list (§4). |
| [02-architecture.md](docs/design/02-architecture.md) + [adr/](docs/design/adr/) | Module boundaries, threading, preview pipeline (§3.2, ADR 0005), packaging (ADR 0007), CI (ADR 0008), security (§7) |
| [03-use-cases.md](docs/design/03-use-cases.md) | Any user-facing flow. FR-01 to FR-16 and the UC main, alternative and exception paths are the acceptance criteria. |
| [05-process-models.md](docs/design/05-process-models.md) | Export and naming (P2, SD-1, ST-2), launch (SD-2), preview states (ST-1), **business rules BR-01 to BR-20** |
| [06-data-model.md](docs/design/06-data-model.md) | Profile and settings JSON, validation, migrations, built-in profiles |
| [07-ui-design.md](docs/design/07-ui-design.md) + [ui/](docs/design/ui/) wireframes | Any widget, dialog, copy, shortcut, accessibility or state work. **Appendix A is the effect catalogue.** |
| [08-claude-handoff.md](docs/design/08-claude-handoff.md) | Amendments to approved docs (§2), implementation notes (§5), testing detail (§6), first tasks (§8) |
