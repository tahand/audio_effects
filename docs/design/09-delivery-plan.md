# 09: Scope and Delivery Plan

Status: Approved 2026-11-30

| | |
|---|---|
| Project | **Audio Effects** (working title) |
| Document | 09: Scope and delivery plan (light) |
| Date | 2026-11-30 |
| Inputs | [00](00-brief.md), [02](02-architecture.md), [03](03-use-cases.md), [05](05-process-models.md), [06](06-data-model.md), [07](07-ui-design.md), [08](08-claude-handoff.md), all approved |
| Planning basis | 1 developer (the owner) plus Claude Code · **~10 h/week ≈ 2 ideal days/week** · start **Mon 2026-12-07** · no deadline · **25 % contingency** · £0 budget |

---

## 1. Scope

**In scope (v1.0).** Everything in brief §4 "In scope" as refined by 03 (FR-01 to FR-16, UC-01 to UC-10), 07 (screens, Appendix A catalogue of 22 effects), and the 08 §2 amendments (A1–A8, effect tails, 30-minute hard limit).

**Out of scope (v1.0).** Brief §4 list unchanged: editing/trimming/timeline, recording, batch processing, live input/VST, video, M4A/AAC (FFmpeg), macOS/Linux, an installer, auto-update, cloud sync, localisation. Also deferred: code signing (02 OQ3), "Open with"/file argument (v1.x), parameter automation. New ideas go into a **v2 backlog** label, not into a milestone (risk R8).

### 1.1 Minimum viable product (MVP = release v0.1.0)

The smallest release that delivers the brief's core promise, *"open a folder, pick a sound, make it sound cool, save it"*, safely, as one exe:

| In the MVP | Deferred to v1.0 |
|---|---|
| UC-10 Launch (data root, lock, logging, crash handler, built-ins) | UC-07 Manage profiles (D3: rename, delete) |
| UC-01 Open folder · UC-02 Load and preview with waveform and A/B | UC-08 Import/export profile files |
| UC-03 Edit chain (add, remove, reorder, bypass, params, undo A1/A2) | 9 v1.0 effects (chorus, flanger, tremolo, phaser, vibrato, fade, bitcrush, pitch_shift *stretch*) |
| UC-04 Export (create-only rename, format override FR-08, D1) | Settings dialog, restore last chain (07 OQ2) |
| UC-05 Save profile · UC-06 Apply profile (4 built-ins) | Shortcuts dialog, compact layout polish, high-contrast fallback |
| UC-09 About and licences (needed for any GPL release) | |
| **13 MVP effects** (07 Appendix A), limiter, tails, `--self-test` | |

MVP exit = goals **G1, G3, G4, G5, G7, G8** met, plus G2 hallway test run (results feed v1.0). G6 is met for save/apply, and fully at v1.0 with import/export.

---

## 2. Phases and milestones

| Phase | Contents | Milestone (likely date) | Exit criteria |
|---|---|---|---|
| **P0 Foundation** | T1–T3 (08 §8) | M0 *Pipeline green* (~2026-12-17) | `uv sync` works; local gate passes; CI green on `windows-latest`; deliberate layer break fails `lint-imports` |
| **P1 Spikes** | T4 S0, T5 S1, T6 S2 | **M1 *Risks retired*** (~2027-01-12) | S0: exe ≤ 120 MB, cold start ≤ 5 s on clean VM, VirusTotal ≤ 2/70 (else Nuitka decided). S1: 4 formats round-trip, MP3 ≥ 192 kbps, glitch-free swap. S2: Phase A ≤ 300 ms, full ≤ 3 s, 30 min ≤ 1.5 GB. ADRs 0004/0005/0007 updated. **Go/no-go gate.** |
| **P2 Core** | T7–T10 | M2 *Headless engine* (~2027-02-09) | Domain/storage/export coverage ≥ 90 %; DSP invariant suite green for 13 effects; perf test within target or gap recorded |
| **P3 MVP UI** | US-01 to US-09 | **M3 *MVP v0.1.0*** (~2027-04-30 incl. contingency) | All MVP UC main/alt/exception paths covered by tests; full `--self-test` in CI; clean-VM check on Win10 22H2 and Win11; G2 hallway test done; draft release published as **pre-release** |
| **P4 v1.0** | US-10 to US-15 | **M4 *v1.0.0*** (~2027-06-11 incl. contingency) | All 22 effects (pitch_shift may slip to v1.1 — stretch); UC-07/08 done; NVDA/Narrator pass; G1–G8 verified per README §2.2; CHANGELOG and notices final |

---

## 3. Work breakdown and estimates

Estimates are **ideal days of the owner's time** (one ideal day ≈ 5 focused hours), as best / likely / worst.

**How Claude Code changes the effort profile.** Writing code, tests, config and boilerplate is quick. What stays the same: reading and reviewing each PR, listening to effects and tuning them by ear, clean-VM and SmartScreen checks, accessibility checks with a screen reader, and decisions when a spike or design question comes back. The estimates therefore weight **review, verification and decisions** more heavily than typing. Worst cases mainly cover spike failure (Nuitka fallback, swapping in `soundfile`) and DSP that needs re-tuning.

| Epic | Item (branch) | Best | Likely | Worst |
|---|---|---|---|---|
| **E0 Foundation** | T1 Scaffold · T2 Tooling · T3 CI | 1.5 | 2.5 | 4.5 |
| **E1 Spikes** | T4 S0 packaging (1 / 1.5 / 4) · T5 S1 codecs (0.5 / 1 / 2.5) · T6 S2 latency (0.5 / 1 / 2.5) | 2 | 3.5 | 9 |
| **E2 Core** | T7 Domain (1 / 1.5 / 2) · T8 Registry, 13 effects (1.5 / 2.5 / 4) · T9 Storage (1 / 1.5 / 2.5) · T10 Engine + RenderService (1.5 / 2.5 / 4) | 5 | 8 | 12.5 |
| **E3 MVP UI** | US-01 Shell and theme (1 / 1.5 / 2.5) · US-02 Launch (0.5 / 1 / 2) · US-03 Open folder (0.5 / 1 / 2) · US-04 Preview and A/B (1.5 / 2.5 / 4) · US-05 Edit chain (2 / 3 / 4.5) · US-06 Export (1.5 / 2 / 3) · US-07 Save and apply profile (1 / 1.5 / 2.5) · US-08 About (0.5 / 0.5 / 1) · US-09 MVP hardening (1.5 / 2 / 3.5) | 10 | 15 | 25 |
| **MVP subtotal** | | **18.5** | **29** | **51** |
| **E4 v1.0** | US-10 v1.0 effects (1.5 / 2.5 / 4) · US-11 Manage profiles (1 / 1 / 2) · US-12 Import/export (1 / 1.5 / 2) · US-13 Settings and restore chain (1 / 1.5 / 2.5) · US-14 Shortcuts, compact, high contrast (0.5 / 1 / 2) · US-15 v1.0 hardening (1.5 / 2 / 3) | 6.5 | 9.5 | 15.5 |
| **Total** | | **25** | **38.5** | **66.5** |

**Plan figure:** likely + 25 % = **36 days for the MVP** (≈ 18 working weeks) and **48 days for v1.0** (≈ 24 working weeks). The worst case (66.5 days ≈ 33 weeks) falls outside the contingency. If M1 shows S0 or S2 failing badly, re-plan at that gate.

---

## 4. Timeline and critical path

Calendar durations = ideal days × 3.5 (2 ideal days a week), worked in sequence. A two-week holiday break is assumed.

```mermaid
gantt
    title Audio Effects delivery plan (likely + 25% contingency)
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section P0 Foundation
    T1 Scaffold                :t1, 2026-12-07, 2d
    T2 Tooling                 :t2, after t1, 4d
    T3 CI pipeline             :t3, after t2, 4d
    M0 Pipeline green          :milestone, m0, after t3, 0d
    section P1 Spikes
    T4 S0 packaging            :crit, s0, after t3, 5d
    Holiday break              :hol, 2026-12-23, 12d
    T5 S1 codecs and playback  :crit, s1, after hol, 4d
    T6 S2 latency and memory   :crit, s2, after s1, 4d
    M1 Risks retired (go/no-go):milestone, crit, m1, after s2, 0d
    section P2 Core
    T7 Domain                  :t7, after s2, 5d
    T8 Effects registry (13)   :t8, after t7, 9d
    T9 Storage                 :t9, after t8, 5d
    T10 Engine + RenderService :crit, t10, after t9, 9d
    M2 Headless engine         :milestone, m2, after t10, 0d
    section P3 MVP UI
    US-01 Shell and theme      :u1, after t10, 5d
    US-02 Launch               :u2, after u1, 4d
    US-03 Open folder          :u3, after u2, 4d
    US-04 Preview and A/B      :crit, u4, after u3, 9d
    US-05 Edit chain           :crit, u5, after u4, 11d
    US-06 Export               :crit, u6, after u5, 7d
    US-07 Save/apply profile   :u7, after u6, 5d
    US-08 About and licences   :u8, after u7, 2d
    US-09 MVP hardening        :crit, u9, after u8, 7d
    MVP contingency (25%)      :c1, after u9, 25d
    M3 MVP v0.1.0              :milestone, crit, m3, after c1, 0d
    section P4 v1.0
    US-10 v1.0 effects         :u10, after c1, 9d
    US-11 Manage profiles      :u11, after u10, 4d
    US-12 Import/export        :u12, after u11, 5d
    US-13 Settings + restore   :u13, after u12, 5d
    US-14 Shortcuts, compact   :u14, after u13, 4d
    US-15 v1.0 hardening       :u15, after u14, 7d
    v1.0 contingency (25%)     :c2, after u15, 8d
    M4 v1.0.0                  :milestone, crit, m4, after c2, 0d
```

**Critical path.** With one developer the whole schedule runs in sequence, so every slip moves the end date. The *technical* critical path, made of items that could invalidate the design, is **S0 → S1 → S2 → T10 → US-04 Preview → US-05 Chain → US-06 Export → US-09 Hardening → M3** (marked `crit`). Do these first and don't cut them short. Small parallel work is possible when Claude Code drafts the next PR while you review the current one, but nothing in this plan counts on it.

---

## 5. Risks, dependencies and owners

| # | Risk | L | I | Mitigation | Owner |
|---|---|---|---|---|---|
| D1 | S0 fails: exe > 120 MB, slow start or AV flags (brief R1/R2) | M | H | Spike first (M1 gate); ADR 0007 Nuitka fallback; worst case +2.5 days already in the estimate | Owner |
| D2 | Owner availability drops below 10 h/week (holidays, work) | M | M | No deadline; milestones are scope-based; re-forecast at each milestone from actual velocity | Owner |
| D3 | Review becomes the bottleneck: Claude Code PRs are large or arrive faster than you can check them | M | M | One task = one PR, under about 400 lines where possible; CI as the gate; the DoD in CLAUDE.md | Owner + Claude Code |
| D4 | Preview latency misses G3 (brief R4) | M | H | S2 before UI; ADR 0005 windowed Phase A; perf test runs on every PR (warns only) | Claude Code (measure), Owner (decide) |
| D5 | pedalboard.io can't write OGG/MP3 well enough (ADR 0004) | L | M | S1 decides; `soundfile` sits behind the same port | Owner |
| D6 | DSP sounds poor or needs repeated tuning by ear (brief R5) | M | M | pedalboard native effects first; golden files freeze the approved sound | Owner |
| D7 | Scope creep, e.g. batch or M4A (brief R8) | M | M | Out-of-scope list in §1; a `v2` label; pitch_shift is explicitly a stretch item | Owner |
| D8 | Dependency or wheel breakage (PySide6, pedalboard on 3.12) | L | M | `uv.lock` pinned; Dependabot weekly; CI builds the exe on every PR | Claude Code |
| D9 | SmartScreen puts off early users | H | L | README "Run anyway" steps; signing deferred (02 OQ3) | Owner |

**External dependencies:** GitHub (repo, Actions, Releases); clean Win10 22H2 and Win11 VMs or Windows Sandbox (08 §10), needed **by T4**; VirusTotal for S0 and release checks; the upstream wheels for pedalboard, PySide6-Essentials, sounddevice and NumPy.

---

## 6. Release and environment plan

| Environment | Purpose | Data | Promotion |
|---|---|---|---|
| **Dev** (owner's PC) | Claude Code sessions, local gate, by-ear checks | `--data-dir .\devdata` (git-ignored) | PR |
| **CI** (`windows-latest`) | Lint, types, layers, tests, PyInstaller build, `--self-test`, size check | `tmp_path` only | Green → squash merge; exe kept as a workflow artifact |
| **Staging** (draft GitHub Release) | Tag `vX.Y.Z` → release.yml builds the exe, `SHA256SUMS.txt`, notices, attestation | Clean VMs: Win10 22H2, Win11/Sandbox | Owner's manual checklist: cold start, SmartScreen, VirusTotal, smoke flow, screen reader (v1.0) |
| **Production** (published Release) | Users download the exe | User's `%APPDATA%` or portable data root | Publish the draft. Roll back by un-listing the release; users run the previous exe (02 §9) |

**Versioning (SemVer).** `v0.0.x` are internal spike/CI builds (draft only, never published) · **`v0.1.0` MVP** published as a GitHub *pre-release* · `v0.x` fixes and v1.0 increments · **`v1.0.0`** · `v1.x` for deferred items (Open with, code signing). The profile schema stays at v1 throughout. Any change goes through `migrations.py` and a backup (06).

---

## 7. Gaps from skipped stages

- **Requirements engineering:** the FR IDs are still the provisional FR-01 to FR-16 (03 §0). Backlog items cite them together with UC/BR/G IDs, so traceability holds. There is no separate NFR baseline: G1–G8 serve as the NFRs.
- **Personas and user stories:** there are no story IDs from that stage. The **US-xx items in this plan are delivery slices**, one per use case, not user-research stories. Their acceptance criteria are the UC main, alternative and exception paths. The G2 hallway test at MVP is the only usability validation.

---

## Assumptions

1. 1 ideal day ≈ 5 focused owner hours; ~2 per week, averaged across the year. Holiday break 2026-12-23 to 2027-01-03.
2. The estimates count owner time (prompting, review, verification and decisions). Claude Code's own run time is not the constraint.
3. The MVP/v1.0 split of *use cases* in §1.1 is this plan's proposal. 07 Appendix A fixed only the split of *effects*. UC-07 and UC-08 move to v1.0 because the MVP built-ins and save/apply already deliver the core value.
4. MVP is published publicly as a GitHub pre-release (v0.1.0) to get early feedback.
5. Contingency is held as one buffer at the end of each release, not spread across tasks.
6. The clean VMs (08 §10) are ready before T4 starts.

## Open questions

1. **MVP scope (assumption 3):** are you happy for *Manage profiles* (UC-07) and *Import/export profiles* (UC-08) to wait for v1.0? The alternative is to add about 2.5 likely days and move M3 about 1.5 weeks later.
2. **Public MVP (assumption 4):** should v0.1.0 be a public pre-release, or should it stay a private draft until v1.0.0?

---

## Portal data

```backlog
{"items": [
{"title": "T1 Repo scaffold", "body": "Branch chore/scaffold. pyproject (hatchling, src layout, deps per 08 §4), .python-version 3.12, uv.lock, package skeleton with docstrings, __main__ with --data-dir/--self-test/--log-level and an empty 'Audio Effects' window, GPLv3 LICENSE, notices stub, CHANGELOG, .gitignore fixes (!packaging/AudioEffects.spec, devdata/). AC: uv sync works; the app opens an empty window. Ref 08 §8 T1.", "phase": "Foundation", "estimateDays": 0.5, "labels": ["epic:foundation"]},
{"title": "T2 Tooling config", "body": "Branch chore/tooling. ruff, pyright (strict/standard split), pytest markers, import-linter contracts (08 §3), conftest with offscreen Qt, tmp_data_root and an audio generator; one smoke test per level. AC: local gate passes; a deliberate PySide6 import in domain fails lint-imports.", "phase": "Foundation", "estimateDays": 1, "labels": ["epic:foundation"]},
{"title": "T3 CI pipeline", "body": "Branch ci/pipeline. ci.yml (windows-latest, uv sync --locked, ruff, pyright, lint-imports, pytest, PyInstaller, --self-test, artifact), dependabot.yml, release.yml stub with draft release, SHA256SUMS and attestation. Least-privilege permissions. AC: CI green on the PR. Ref ADR 0008.", "phase": "Foundation", "estimateDays": 1, "labels": ["epic:foundation", "ci"]},
{"title": "T4 Spike S0 packaging", "body": "Branch spike/s0-packaging. AudioEffects.spec (onefile, windowed, no UPX, Qt excludes, version info, splash); hello-world importing pedalboard, NumPy, sounddevice; minimal --self-test; CI size check; results in spikes/S0-results.md. AC: <=120 MB, self-test passes in CI; owner verifies cold start <=5 s on a clean VM and VirusTotal <=2/70; otherwise Nuitka fallback (ADR 0007). Goals G1, G7. GATE M1.", "phase": "Spikes", "estimateDays": 1.5, "labels": ["epic:spikes", "critical-path"]},
{"title": "T5 Spike S1 codecs and playback", "body": "Branch spike/s1-codecs. Round-trip WAV/FLAC/OGG/MP3 via pedalboard.io at 44.1/48 kHz; MP3 bitrate control; sounddevice buffer hot-swap. Decide on soundfile and update ADR 0004. AC: all formats round-trip; MP3 >=192 kbps; glitch-free swap checked by ear.", "phase": "Spikes", "estimateDays": 1, "labels": ["epic:spikes", "critical-path"]},
{"title": "T6 Spike S2 latency and memory", "body": "Branch spike/s2-latency. Time Reverb -> Delay -> EQ -> Reverse echo on 3- and 30-minute files including the tail stage; record peak memory; update ADR 0005 if needed. AC: Phase A <=300 ms, full <=3 s (3 min); 30 min <=~1.5 GB. Goal G3, G8.", "phase": "Spikes", "estimateDays": 1, "labels": ["epic:spikes", "critical-path"]},
{"title": "T7 Domain core", "body": "Branch feature/domain-core. ParameterSpec, EffectType, EffectInstance, Chain ops, ChainSnapshot + generation, clamping, next_export_name, AudioEffectsError types, ports. Test first. AC: unit + hypothesis naming tests pass; coverage >=90%. Ref BR-02, BR-03, BR-11, FR-04, FR-05, FR-07.", "phase": "Core", "estimateDays": 1.5, "labels": ["epic:core"]},
{"title": "T8 Effects registry (13 MVP effects)", "body": "Branch feature/effects-registry. registry.py with the 13 MVP effects from 07 Appendix A (IDs, specs, factories; custom NumPy reverse_echo, reverse, speed, normalize, telephone). AC: DSP invariant suite green for every effect at default/min/max; reverse echo energy precedes transients; golden files approved by ear.", "phase": "Core", "estimateDays": 2.5, "labels": ["epic:core", "dsp"]},
{"title": "T9 Storage, data root and built-ins", "body": "Branch feature/storage. Profile/settings repositories, validation (1 MB cap, schema, allow-list, A5 inert unknowns, no paths), migrations.py v1, data root precedence and single-instance lock in platform, 4 built-in profiles with 08 §2.3 UUIDs. AC: round-trip, validation and built-in validity tests; coverage >=90%. Ref BR-15, BR-17, FR-13, FR-15.", "phase": "Core", "estimateDays": 1.5, "labels": ["epic:core"]},
{"title": "T10 Engine and RenderService", "body": "Branch feature/render-service. engine.Renderer (window, full, chunked, tail -60 dBFS cap 10 s, limiter -1 dBFS), services.RenderService (debounce, generations, cancel) with fake clock and player. AC: unit tests pass; perf test meets Phase A <=300 ms / full <=3 s or the gap is reported. Ref ADR 0005, BR-07, BR-11, G3, G5.", "phase": "Core", "estimateDays": 2.5, "labels": ["epic:core", "critical-path"]},
{"title": "US-01 App shell and theme", "body": "Main window layout per 07 and wireframes 01/02, design tokens in ui/theme (light/dark per system), status bar, DisabledReason helper, ui/workers.py bridge, accessible-name test over all buttons. AC: empty, first-run state matches wireframe 01; the a11y-name test passes. Ref 07 §7, §8.4, §10.", "phase": "MVP", "estimateDays": 1.5, "labels": ["epic:mvp-ui"]},
{"title": "US-02 Launch app (UC-10)", "body": "bootstrap composition root; data-root resolution and migration on start; single-instance lock; logging and crash handler (ADR 0010); built-ins available; splash. AC: UC-10 main/alt/exception paths covered; second instance handled; corrupt settings recovered. Ref FR-15, FR-13, G7.", "phase": "MVP", "estimateDays": 1, "labels": ["epic:mvp-ui"]},
{"title": "US-03 Open folder (UC-01)", "body": "Folder picker and drag-and-drop, non-recursive library scan with name/duration/format via metadata probe, name filter, empty and error states. AC: UC-01 paths; unsupported or corrupt files show friendly messages. Ref FR-01, FR-16, G8.", "phase": "MVP", "estimateDays": 1, "labels": ["epic:mvp-ui"]},
{"title": "US-04 Load and preview with A/B (UC-02)", "body": "Probe then decode off the UI thread with the 15-min warning and 30-min hard limit (A6); QPainter waveform with click-to-seek and peak cache; transport play/pause/stop/seek; SoundDevicePlayer; A/B toggle keeping position by length fraction; preview state chip (ST-1). AC: UC-02 paths; FakePlayer tests; G3 by-ear check. Ref FR-02, FR-03, FR-16.", "phase": "MVP", "estimateDays": 2.5, "labels": ["epic:mvp-ui", "critical-path"]},
{"title": "US-05 Edit effect chain (UC-03)", "body": "Add-effect popup with search and keyboard; effect cards with bypass, sliders plus numeric entry, clamping, reorder, remove; auto re-render (FR-06); 'Updating preview…' for whole-clip effects; single-level undo for remove (A2). AC: UC-03 paths; new card focused; undo works. Ref FR-04, FR-05, FR-06, BR-10.", "phase": "MVP", "estimateDays": 3, "labels": ["epic:mvp-ui", "critical-path"]},
{"title": "US-06 Export processed file (UC-04)", "body": "ExportService: temp .<stem>.aefx-tmp in the target folder, os.rename create-only commit with _n retry, cleanup on cancel/failure; export bar showing name/format (A3); format override FR-08; MP3 bitrate rule; read-only folder D1 with 'Choose another folder…' (A7); progress and cancel. AC: UC-04 paths; export race and cancel integration tests; never overwrites. Ref FR-07, FR-08, BR-01..BR-05, ADR 0009, G4, G5.", "phase": "MVP", "estimateDays": 2, "labels": ["epic:mvp-ui", "critical-path"]},
{"title": "US-07 Save and apply profile (UC-05, UC-06)", "body": "Save-profile dialog D2 with inline name validation and Replace (A4); ProfileMenu (A8) listing built-in and user profiles; apply replaces the chain immediately with Undo toast + Ctrl+Z (A1). AC: UC-05/UC-06 paths; save -> apply renders identically (G6). Ref FR-09, FR-10, FR-13, BR-13, BR-14.", "phase": "MVP", "estimateDays": 1.5, "labels": ["epic:mvp-ui"]},
{"title": "US-08 About and licences (UC-09)", "body": "About dialog D6 with version, GPLv3, THIRD_PARTY_NOTICES, source URL opened in the browser (the only network-adjacent action). AC: UC-09 paths; notices complete for all bundled deps. Ref FR-14.", "phase": "MVP", "estimateDays": 0.5, "labels": ["epic:mvp-ui"]},
{"title": "US-09 MVP hardening and v0.1.0 release", "body": "Full --self-test (every effect and built-in through the real export path); keyboard and error-state sweep (07 §8); perf check; clean-VM check on Win10 22H2 and Win11; VirusTotal; G2 hallway test with 3 people; README SmartScreen and privacy notes; tag v0.1.0 as a pre-release. AC: M3 exit criteria in 09 §2.", "phase": "MVP", "estimateDays": 2, "labels": ["epic:release", "critical-path"]},
{"title": "US-10 v1.0 effects", "body": "Add chorus, flanger, tremolo, phaser, vibrato, fade, bitcrush (07 Appendix A), plus pitch_shift as a stretch item that may slip to v1.1. AC: DSP invariant suite and golden files for each; tails for time-based effects; self-test covers them.", "phase": "v1.0", "estimateDays": 2.5, "labels": ["epic:v1", "dsp"]},
{"title": "US-11 Manage profiles (UC-07)", "body": "Manage profiles dialog D3: rename and delete user profiles; built-ins read-only. AC: UC-07 paths; accessible names; disabled reasons for built-ins. Ref FR-11.", "phase": "v1.0", "estimateDays": 1, "labels": ["epic:v1"]},
{"title": "US-12 Import/export profile files (UC-08)", "body": "Import with full untrusted-input validation (1 MB, schema, allow-list, clamping, no paths, unknown effects kept inert with a warning per A5); export to *.aefx.json. AC: UC-08 paths; malicious and oversized fixtures rejected. Ref FR-12, BR-15, G6.", "phase": "v1.0", "estimateDays": 1.5, "labels": ["epic:v1", "security"]},
{"title": "US-13 Settings dialog and restore last chain", "body": "Settings dialog per wireframe 08; restore last chain on start (07 OQ2) via settings.session_chain with a 06 doc update and migration. AC: settings persist; the chain is restored; 06 updated.", "phase": "v1.0", "estimateDays": 1.5, "labels": ["epic:v1"]},
{"title": "US-14 Shortcuts, compact layout, high contrast", "body": "Shortcuts dialog (wireframe 10), compact layout (wireframe 11), high-contrast fallback to the system palette (07 OQ4). AC: all shortcuts listed and working; usable at 125-150% scaling.", "phase": "v1.0", "estimateDays": 1, "labels": ["epic:v1", "a11y"]},
{"title": "US-15 v1.0 hardening and release", "body": "NVDA/Narrator pass, clean-VM checks, VirusTotal, verify G1-G8 per README §2.2, final notices and CHANGELOG, tag v1.0.0. AC: M4 exit criteria in 09 §2.", "phase": "v1.0", "estimateDays": 2, "labels": ["epic:release"]}
]}
```
