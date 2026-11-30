# Design documents: index and traceability

Project: **Audio Effects** (working title), a portable single-exe Windows audio-effects app.
These documents are the **source of truth** for implementation (see [CLAUDE.md](../../CLAUDE.md)). If the code and a document disagree, the document wins. Change the document first, in the same PR.

## 1. Document index

| # | Document | Stage | Status | Purpose |
|---|---|---|---|---|
| 00 | [00-brief.md](00-brief.md) | Brief | ✅ Approved 2026-11-30 | Vision, scope, out-of-scope list, goals **G1–G8**, risks R1–R8 |
| 01 | — | Requirements engineering | ⏭ Skipped | Provisional **FR-01 to FR-16** are defined in [03 §0](03-use-cases.md#0-gap-from-the-skipped-requirements-stage). Provisional UI NFRs are in [07 §0](07-ui-design.md#gaps-from-the-skipped-stages). |
| 02 | [02-architecture.md](02-architecture.md) | Analysis & design | ✅ Approved 2026-11-30 | Bounded contexts, C4 views, threading, stack, security, environments, spikes S0–S2 |
| — | [adr/](adr/) (0001–0010) | Analysis & design | Proposed (accepted with 02) | Architecture decision records |
| 03 | [03-use-cases.md](03-use-cases.md) | Use cases | ✅ Approved 2026-11-30 | Provisional FRs, UC-01 to UC-10 with main, alternative and exception paths |
| 04 | — | Personas & user stories | ⏭ Skipped | Brief §3 user groups are the design target. There are no story IDs. |
| 05 | [05-process-models.md](05-process-models.md) | Process modelling | ✅ Approved 2026-11-30 | P1, P2, SD-1, SD-2, ST-1 to ST-3, **business rules BR-01 to BR-20** |
| 06 | [06-data-model.md](06-data-model.md) | Data modelling | ✅ Approved 2026-11-30 | Profile and settings JSON schemas, keys, migrations, seed data |
| 07 | [07-ui-design.md](07-ui-design.md) | UI design | ✅ Approved 2026-11-30 | Layout, interactions, design tokens, accessibility, **Appendix A effect catalogue**, **Appendix B built-in profiles** |
| — | [ui/](ui/) (01–11 `.html`) | UI design | ✅ Approved with 07 | Low-fidelity static wireframes |
| 08 | [08-claude-handoff.md](08-claude-handoff.md) | Handoff | 📝 Draft, awaiting review | What Claude Code needs: amendments register, module rules, testing, first tasks |
| 09 | [09-delivery-plan.md](09-delivery-plan.md) | Planning | 📝 Draft, awaiting review | Scope and MVP, milestones M0–M4, estimates, Gantt, risks, release plan, backlog |

### Architecture decision records

| ADR | Title |
|---|---|
| [0001](adr/0001-modular-monolith-desktop-app.md) | Single-process modular monolith with a Qt-free core |
| [0002](adr/0002-gplv3-licence-and-pedalboard-dsp.md) | GPLv3 licence, with pedalboard as the DSP engine |
| [0003](adr/0003-pyside6-gui.md) | PySide6 Qt Widgets with a custom waveform widget |
| [0004](adr/0004-audio-io-and-playback.md) | pedalboard.io for file I/O, sounddevice for playback |
| [0005](adr/0005-preview-render-pipeline.md) | Debounced, cancellable, windowed preview rendering |
| [0006](adr/0006-json-storage-hybrid-portable.md) | Versioned JSON, hybrid %APPDATA% or portable data root |
| [0007](adr/0007-pyinstaller-onefile-packaging.md) | PyInstaller one-file, Nuitka fallback |
| [0008](adr/0008-github-actions-ci-and-releases.md) | GitHub Actions CI and tag-driven Releases |
| [0009](adr/0009-non-destructive-export-naming.md) | Non-destructive export with atomic create-if-absent naming |
| [0010](adr/0010-local-logging-no-telemetry.md) | Local logs and crash reports, no telemetry |

### Where to look for…

| Topic | Primary source |
|---|---|
| Effect IDs, parameters, ranges, defaults, MVP/v1.0 split | [07 Appendix A](07-ui-design.md#appendix-a-effect-catalogue-v1) |
| Built-in profile chains and fixed UUIDs | [07 Appendix B](07-ui-design.md#appendix-b-built-in-profiles-seed-values) + [08 §2.3](08-claude-handoff.md#23-built-in-profile-uuids) |
| Export naming and commit rules | [05 BR-02 to BR-05](05-process-models.md#6-business-rules), [ADR 0009](adr/0009-non-destructive-export-naming.md) |
| Preview pipeline and states | [02 §3.2](02-architecture.md#32-preview-flow-critical-path-for-g3), [05 ST-1](05-process-models.md#st-1-preview-processed-buffer--uc-02-uc-03), [ADR 0005](adr/0005-preview-render-pipeline.md) |
| JSON schemas and migrations | [06 §2, §6](06-data-model.md) |
| Copy, error messages, disabled reasons | [07 §8, §12](07-ui-design.md#8-empty-loading-and-error-states) |
| Shortcuts and accessibility | [07 §10](07-ui-design.md#10-accessibility) |
| Changes made to approved docs after approval | [08 §2 amendments register](08-claude-handoff.md#2-decisions-and-amendments-recorded-at-handoff) |

## 2. Traceability

There are **no user stories**, because the Personas & user stories stage was skipped. Requirements were also skipped, so the chain is **provisional FR → use case → process and business rules → screens → data → tests**. When Planning creates backlog items, each item should cite the FR and UC IDs below. Those items then take the place of stories.

### 2.1 Functional requirements

| FR | Requirement (short) | Use cases | Process / rules | Screens (wireframe) | Data | Planned tests |
|---|---|---|---|---|---|---|
| FR-01 | Open folder, list supported files | UC-01 | P1, BR-19 | Toolbar, library (01, 02, 07) | `Settings.recent_folders`, `last_folder`; `LibraryEntry` | `unit/library`, `ui/test_open_folder` |
| FR-02 | Load, play, pause, stop, seek, waveform | UC-02 | P1, ST-1 | Waveform, transport (02, 07) | `Clip` (runtime) | `integration/test_decode`, `ui/test_transport` |
| FR-03 | A/B original vs processed | UC-02 | ST-1 | A/B control, status chip (02) | — | `unit/playback` (fake player), `ui/test_ab` |
| FR-04 | Add, remove, reorder effects | UC-03 | P1, BR-10 | Cards, M1, overflow menu (02, 03) | `Chain`, `EffectInstance` | `unit/domain/test_chain`, `ui/test_chain_edit` |
| FR-05 | Bypass and parameters, clamped | UC-03 | BR-10 | Effect card (02) | `ParameterSpec`, `params` | `unit/domain/test_clamp`, `dsp/test_bypass_identity` |
| FR-06 | Auto re-render preview | UC-03, UC-06 | ST-1, BR-07, BR-11 | Status chip, waveform overlay (02, 07) | `ChainSnapshot.generation` | `unit/services/test_render_service`, `perf/` |
| FR-07 | Export `_effect[_n]`, never overwrite | UC-04 | P2, SD-1, ST-2, BR-01 to BR-05, BR-08, BR-09 | Export bar, D1 (04) | — (`next_export_name`) | `unit/domain/test_naming` (hypothesis), `integration/test_export_commit` |
| FR-08 | Export format override | UC-04 | BR-03, BR-06 | Format ▾ (04) | `Settings.export_format_override` | `integration/test_formats` |
| FR-09 | Save profile | UC-05 | ST-3, BR-14 | M2, D2 (03, 05) | `Profile` | `unit/storage/test_profile_repo`, `ui/test_save_profile` |
| FR-10 | Apply profile | UC-06 | BR-13 (amended, 08 §2.1) | M2, quick-start chips, undo toast (01, 03, 07) | `Profile`, `LoadedProfile` | `unit/services/test_apply_undo` |
| FR-11 | Rename and delete user profiles | UC-07 | ST-3, BR-14 | D3, D4 (06) | `Profile` | `unit/storage/test_rename_delete` |
| FR-12 | Import and export profile files | UC-08 | ST-3, BR-15, BR-16 | M2, D3 (03, 06) | `Profile`, `storage/migrations.py` | `unit/storage/test_validation`, `unit/storage/test_migrations` |
| FR-13 | Built-in profiles | UC-06, UC-10 | — | M2, chips (01, 03) | `builtin_profiles/*.aefx.json` (07 App. B) | `unit/storage/test_builtins_valid` |
| FR-14 | Licences and notices | UC-09 | — | D6 (09) | — | `ui/test_about` |
| FR-15 | Data root and migration on start | UC-10 | SD-2, BR-16 to BR-18 | D5 data folder (08) | `Settings`, data root | `unit/platform/test_app_paths`, `integration/test_launch` |
| FR-16 | Friendly errors, never crash | UC-01, UC-02, UC-04 | BR-20 | States gallery, D1 (04, 07) | — | `integration/test_corrupt_files`, `ui/test_error_states` |

### 2.2 Goals (non-functional) → verification

| Goal | Verified by |
|---|---|
| G1 Zero-install exe | CI `--self-test`, plus a manual clean-VM check per release (02 §8) |
| G2 ≤ 60 s and ≤ 6 clicks | Hallway test script (07 §3.3), plus `ui/test_fast_path` (click count) |
| G3 Preview ≤ 1 s | `perf/test_preview_latency` (Phase A ≤ 300 ms in CI), spike S2 |
| G4 Never overwrite | `unit/domain/test_naming`, `integration/test_export_commit` (race, read-only, cancel) |
| G5 Output quality | `dsp/` suite (limiter peak, rate and channels preserved, MP3 bitrate) |
| G6 Profile round-trip | hypothesis save → load identity, migration fixtures plus a golden render |
| G7 Size and start time | Spike S0, CI size check (≤ 120 MB), manual cold-start check |
| G8 Stability | `integration/test_corrupt_files`, 30-min limit test, crash dialog |

### 2.3 Use case → screen coverage

Use case to screen coverage is maintained in [07 §13](07-ui-design.md#13-traceability-and-coverage). Every UC and FR has at least one screen.
