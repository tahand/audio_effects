# 08: Claude Code Handoff

Status: Approved 2026-11-30

| | |
|---|---|
| Project | **Audio Effects** (working title) |
| Document | 08: Prepare for Claude Code |
| Date | 2026-11-30 |
| Inputs | [00](00-brief.md), [02](02-architecture.md) + [ADRs](adr/), [03](03-use-cases.md), [05](05-process-models.md), [06](06-data-model.md), [07](07-ui-design.md) + [wireframes](ui/), all approved |
| Depth | Standard |
| Next stage | Planning (light): MVP → v1.0 milestones |

---

## 1. What was created

| File | Status | Contents |
|---|---|---|
| [`CLAUDE.md`](../../CLAUDE.md) | ✅ Written | What the system is, stack, planned directory structure, layering rules, commands, coding conventions, testing summary, **definition of done**, security rules, git workflow, and a reading guide to the design docs |
| [`docs/design/README.md`](README.md) | ✅ Written | Index and status of every design doc and ADR, a "where to look" table, and traceability FR → UC → process/BR → screens → data → planned tests, plus goal → verification |
| `.claude/portal-rules.json` | ⚠ **Not written: permission needed** | Protected `main`, branch and commit patterns, ff-only pulls, squash merges. Full content in [§9.1](#91-claudeportal-rulesjson). |
| `.claude/settings.json` | ⚠ **Not written: permission needed** | Allow-list for uv, pytest, ruff, pyright, import-linter, PyInstaller, read-only git and gh. Asks before pushes, dependency changes and releases. Denies force-push and direct push to `main`. Full content in [§9.2](#92-claudesettingsjson). |
| `docs/design/08-claude-handoff.md` | ✅ This document | Amendments register, module rules, implementation notes, testing strategy, first tasks |

The `.claude/` writes were blocked by the permission prompt. They are not lost: approve the write, or copy the JSON from §9 (there was no existing `settings.json`, so nothing needs merging).

---

## 2. Decisions and amendments recorded at handoff

07 was approved with some open questions still listed. **The user confirmed on 2026-11-30** that approval of 07 accepts its amendments (A1–A8 below), and that effect tails extend the file (07 OQ6). The other 07 recommendations (§2.2) are adopted as assumptions.

### 2.1 Amendments to approved documents

The approved documents themselves have not been edited, so that their approval hashes stay valid. **This register overrides them.**

| # | Approved text | Amended to | Source |
|---|---|---|---|
| A1 | BR-13, UC-06 2a: confirm before replacing an edited chain | Replace **immediately**, then show an **Undo** toast (and Ctrl+Z) | 07 §0, §6.6, §6.9 |
| A2 | 03 assumption 6: no undo in v1 | **Single-level undo** for *apply profile* and *remove effect* only. No redo. | 07 §6.9, R5 |
| A3 | UC-04 step 2, SD-1 "Confirm": a confirm step | Clicking **Export** is the confirmation, because the export bar always shows the name and format | 07 R1 |
| A4 | UC-05 2a: ask to overwrite or rename | An inline warning in D2, and the button becomes **Replace** | 07 R2 |
| A5 | BR-15: imports "must use only allow-listed effect IDs" (reads as reject) | Unknown effect IDs are **kept as inert data**, shown as flagged cards, skipped at render, and the import goes ahead **with a warning**. The registry is still the execution allow-list. | 06 OQ1, 07 §0 |
| A6 | 02 OQ2 / G8: long-file handling open | Warn above **15 min** (non-blocking). **Hard limit 30 min** (refuse). | 07 §0 |
| A7 | 03 OQ1 / 05 OQ1: read-only export folder | Error dialog D1 with **Choose another folder…** (that export only) | 07 §0, §6.7 |
| A8 | 02 §3.1 `ProfilesPanel` | Renamed to `ProfileMenu` plus the *Manage profiles* dialog (D3) | 07 §0 |

### 2.2 07 open questions: adopted recommendations (assumed; confirm in review)

| 07 OQ | Assumed decision | Effect on build |
|---|---|---|
| OQ1 Amendments | **Confirmed by the user (2026-11-30).** See §2.1. | — |
| OQ2 Restore the last chain on start-up | **Yes, in v1.0** (not MVP). Needs `settings.session_chain` (a small 06 change, done when the feature is built). | Not in the first tasks |
| OQ3 Screens below 960×600 | Accept that the window scrolls. No extra layout. | — |
| OQ4 High-contrast themes | Fall back to the system palette | `ui/theme` detects the contrast theme |
| OQ5 Catalogue | Appendix A **as written**: 13 MVP and 9 v1.0 effects | Registry contents |
| **OQ6 Effect tails** | **Confirmed by the user (2026-11-30):** append the tail until it falls below **−60 dBFS, capped at 10 s**, for time-based effects (delay, reverb, reverse echo, chorus, flanger, phaser). The exported file can be longer than the source. A/B uses the fraction-of-length rule (07 assumption 6). | `engine` tail stage (T6, T10) |
| OQ7 Chipmunk | Keep it as a fourth built-in | Seed data |

Other questions still open from earlier stages, assumed as follows: **02 OQ3** (SignPath code signing) is deferred until after v1 is public. **02 OQ4** ("Open with" / a file argument) is v1.x, and not in MVP; drag-and-drop (07 R4) covers the need. **02 OQ5**: parameters are static, with no automation.

### 2.3 Built-in profile UUIDs

07 Appendix B left the fixed UUIDs to Handoff. They are now part of the public contract:

| Profile | UUID |
|---|---|
| Cave | `3f1c2a7e-8d4b-4c1e-9a55-0b7e2d9c4f10` (as in the 06 example) |
| Radio voice | `9b2e61d4-37a8-4f0c-b1d2-5e8c7a0f3b26` |
| Ghostly whisper | `c47a0e95-1f3b-4d62-8e7f-2a9d6b1c5e83` |
| Chipmunk | `1e8d5c3a-b6f2-4a97-9c04-7d3e2f8a6b51` |

---

## 3. Module structure and dependency rules

The directory tree is in [CLAUDE.md](../../CLAUDE.md#planned-directory-structure). It maps the bounded contexts in 02 §1.2 one-to-one onto packages under `src/audio_effects/`. The application services from 02 §3.1 live in `services/`. `ExportService` lives in `export/`, as 02 §1.2 specifies.

```mermaid
flowchart TB
    subgraph QT["Qt allowed"]
        BOOT["bootstrap.py / __main__.py"]
        UI["ui/<br/>widgets, dialogs, viewmodels,<br/>theme, workers (QThread bridge)"]
    end
    subgraph CORE["Qt-free (import-linter enforced)"]
        SVC["services/<br/>EditingSession, RenderService,<br/>ProfileService, LibraryService"]
        EXP["export/"]
        LIB["library/"]
        STO["storage/"]
        PLY["playback/<br/>(only sounddevice user)"]
        ENG["engine/"]
        EFF["effects/<br/>registry, native, custom"]
        DOM["domain/<br/>pure, no I/O"]
        PLAT["platform/<br/>paths, lock, logging"]
    end
    BOOT --> UI --> SVC
    SVC --> EXP & LIB & STO & PLY & ENG
    EXP --> ENG
    ENG --> EFF --> DOM
    EXP & STO & LIB & SVC --> DOM
    STO & LIB & SVC & EXP --> PLAT
```

**import-linter contracts** (in `pyproject.toml`):
1. *Layers:* `ui` > `services` > `export | library | storage | playback` > `engine` > `effects` > `domain`.
2. *Forbidden:* `PySide6` from every package except `ui` (plus `bootstrap`, `__main__`). `sounddevice` outside `playback`. `pedalboard` outside `effects`, `engine` and the codec adapter in `library`/`export`.
3. *Independence:* `domain` imports nothing from `audio_effects`.

**Ports (Protocols) and adapters.** These are the seams for testing:

| Port (Protocol, defined in) | Real adapter | Test double |
|---|---|---|
| `AudioCodec` (`domain`) | `PedalboardCodec` (`library/codec.py`) | In-memory codec in `tests/fakes.py` |
| `Player` (`domain`) | `SoundDevicePlayer` (`playback/`) | `FakePlayer` (records swaps and position) |
| `ProfileRepository`, `SettingsRepository` (`storage`) | JSON on disk | `tmp_path` data root |
| `Clock` / `Debouncer` (`services`) | Real timer | Manual clock |

---

## 4. Tooling and configuration to scaffold

| Concern | Decision |
|---|---|
| Build backend | `hatchling`, `src/` layout. `uv sync` installs the project in editable mode. |
| Runtime dependencies | `PySide6-Essentials>=6.8` (smaller than the full `PySide6`, R2), `pedalboard`, `numpy`, `sounddevice`. Add `soundfile` **only** if spike S1 shows that pedalboard.io can't write OGG or MP3 at the required quality. |
| Dev group | `pytest`, `pytest-qt`, `pytest-cov`, `pytest-benchmark`, `hypothesis`, `ruff`, `pyright`, `import-linter`, `pyinstaller` |
| ruff | `line-length = 100`, `target-version = "py312"`, rules `E,F,W,I,UP,B,SIM,RUF,PTH,N,S` (bandit subset; allow `assert` in tests) |
| pyright | `strict` for `domain`, `effects`, `engine`, `export`, `storage`; `standard` elsewhere |
| pytest | Markers `dsp`, `slow`, `ui`, `perf`. `--strict-markers`. `tests/conftest.py` sets `QT_QPA_PLATFORM=offscreen` and provides `tmp_data_root` and audio fixture generators. |
| `.gitignore` fixes | **The current `.gitignore` ignores `*.spec`**, which would drop `packaging/AudioEffects.spec` (ADR 0007). Add `!packaging/AudioEffects.spec`. Also add `devdata/`. `uv.lock` must stay committed (it is commented out, so it is not ignored). |
| CI (`ci.yml`) | `windows-latest`, `astral-sh/setup-uv`, `uv sync --locked`, then ruff → pyright → lint-imports → pytest (perf with `continue-on-error`) → PyInstaller → `--self-test` → upload the exe as an artifact. `permissions: contents: read`. |
| Release (`release.yml`) | On tag `v*.*.*`: the same jobs, then a draft release with the exe, `SHA256SUMS.txt`, `THIRD_PARTY_NOTICES.txt`, and `actions/attest-build-provenance` (ADR 0008) |
| Dependabot | `uv` and `github-actions`, weekly |

---

## 5. Implementation notes (the tricky bits)

| Topic | Note | Source |
|---|---|---|
| Create-only commit | Use `os.rename(tmp, target)`. On Windows it raises `FileExistsError` if the target exists, so retry with the next free `_n` (≤ 1 000 tries). **Never use `os.replace`.** Keep the temp file in the target folder so the rename stays on one volume. | ADR 0009, BR-04 |
| Naming | `next_export_name(base, out_ext, existing_casefolded)` is pure, compares names with `casefold`, and uses the **output** extension. Test it exhaustively and with hypothesis. | BR-02, BR-03 |
| Generations | Every chain edit creates a snapshot with `generation += 1`. Any render result whose generation ≠ current is dropped. The full render checks for cancellation between chunks of about 1 s. | BR-11, 02 §3.2 |
| Whole-clip effects | `reverse`, `reverse_echo`, `speed` and `normalize` skip Phase A (windowed preview) and render the full clip. The chip shows "Updating preview…". | ADR 0005, 07 App. A |
| Tails | After the chain, render extra frames of silence through time-based effects until the level falls below −60 dBFS (cap 10 s) | §2.2 OQ6 (confirmed) |
| Limiter | Pedalboard `Limiter` at −1 dBFS as the last stage in **preview and export** when `limiter_enabled` | BR-07 |
| PortAudio callback | Hold the active buffer in one attribute and swap it with a single assignment (atomic under the GIL). The callback copies a slice and nothing else. On A/B swap, map the position by length fraction. | 02 §4, 07 §6.2 |
| Disabled-control tooltips | Qt does not show tooltips on disabled widgets. Use a small `DisabledReason` helper: an event filter on the parent that shows the reason on hover, and writes it to the status bar on focus. | 07 §7.5, §8.4 |
| Long paths and Unicode | Use `pathlib` throughout. Test names with emoji and non-Latin characters, and paths longer than 260 characters. | 02 §6 |
| `platform` package | `audio_effects.platform` is safe with absolute imports, but **never** use implicit relative imports or run modules from inside the package, because it would shadow the standard library `platform` module | 02 §1.2 |
| Data root | `--data-dir` overrides everything (dev and tests). Then a portable marker (`portable.txt` or a `data\` folder next to the exe) that is writable. Then `%APPDATA%\AudioEffects`. | BR-17 |
| Self-test | `--self-test` loads the bundled WAV, renders **every registered effect** plus every built-in profile, writes to a temp folder with the real export path, checks the output, prints a summary and exits 0 or 1. No window is shown. | ADR 0008 |
| Accessibility | Accessible names are set in widget constructors. A pytest-qt test walks all `QAbstractButton`s and fails on an empty name. Announcements use `QAccessibleAnnouncementEvent`. | 07 §10 |

---

## 6. Testing strategy

```mermaid
flowchart TB
    M["Manual per release:<br/>clean Win10 22H2 + Win11 VM,<br/>SmartScreen, cold start, NVDA/Narrator"]
    P["Packaged: exe --self-test (CI)"]
    U["UI: pytest-qt offscreen (key flows, a11y names)"]
    I["Integration: decode → render → encode per format,<br/>corrupt files, export race, read-only folder"]
    D["DSP: per-effect invariants + golden files"]
    UN["Unit: naming, chain, clamping, validation,<br/>migrations, data root, services with fakes"]
    M --- P --- U --- I --- D --- UN
```

| Level | Key cases | Gate |
|---|---|---|
| Unit | `next_export_name`: no clash, `_1` to `_n` gaps (lowest free), case-insensitive, override changes the extension, `x_effect` → `x_effect_effect`. Chain add, remove, reorder, bypass and clamp. Undo (A1/A2). Profile validation (size, schema, unknown IDs per A5, no paths). Migration v1 fixtures. Data root precedence. | Blocking. Coverage ≥ 90 % for domain, export and storage. |
| DSP | For **every** registry entry at its defaults and at min and max: shape `(channels, frames')`, dtype float32, rate unchanged, finite output. Disabled = identity. The limiter keeps the peak ≤ −1 dBFS. Reverse echo has energy *before* each transient. Tail decays below −60 dBFS within 10 s. Golden files (`tests/fixtures/golden/`, tolerance about 1e-4 RMS) are regenerated only by an explicit script. | Blocking |
| Integration | Round-trip WAV, FLAC, OGG and MP3 at 44.1 and 48 kHz, mono and stereo. MP3 bitrate = max(source, 192) ≤ 320. Truncated or corrupt files raise `AudioEffectsError`. Export commit race (pre-create the target between proposal and commit). Cancel leaves no file. Read-only folder → D1 path. | Blocking (`slow`) |
| UI | The G2 fast path (≤ 6 clicks), add effect → card focused, bypass, apply profile → undo toast, export enablement reasons, D2 validation messages | Blocking (`ui`) |
| Performance | 3-minute stereo 44.1 kHz with Reverb → Delay → EQ → Low-pass: Phase A ≤ 300 ms, full ≤ 3 s | Warn only in CI |
| Packaged | `--self-test`, exe size ≤ 120 MB | Blocking |

Test data is generated in code (sines, noise bursts, clicks) wherever possible. Small binary fixtures (< 200 KB each) are checked in only for codec edge cases.

---

## 7. Git and delivery workflow

```mermaid
flowchart LR
    B["branch<br/>feature/export-naming"] --> C["commits<br/>feat(export): …"]
    C --> L["local gate<br/>ruff · pyright · lint-imports · fast tests"]
    L --> PR["PR to main<br/>cites UC/BR/FR IDs"]
    PR --> CI["CI: lint · types · tests · build · self-test"]
    CI -->|green| SQ["squash merge"]
    SQ --> T["tag vX.Y.Z (owner)"] --> R["draft release → clean-VM check → publish"]
```

- `requireApprovalToMerge` is **false** (confirmed by the user, 2026-11-30). You are the only developer, and GitHub does not let you approve your own PR. **Green CI is the gate.**
- `.claude/portal-rules.json` enforces the rules locally. **You also need to set up GitHub branch protection** (see §10).

---

## 8. First tasks for Claude Code

The order follows 02 §9: **the packaging spike comes before any feature work.** Each task is one branch and one PR.

```mermaid
flowchart LR
    T1["T1 repo scaffold"] --> T2["T2 tooling config"] --> T3["T3 CI skeleton"] --> T4["T4 S0 packaging spike"]
    T4 --> T5["T5 S1 codec/playback spike"] --> T6["T6 S2 latency spike"]
    T4 --> T7["T7 domain: naming + chain"]
    T7 --> T8["T8 effects registry (MVP)"]
    T7 --> T9["T9 storage: profiles/settings"]
    T6 & T8 --> T10["T10 engine + RenderService"]
```

| # | Branch | Task | Done when |
|---|---|---|---|
| **T1** | `chore/scaffold` | `pyproject.toml` (hatchling, src layout, dependencies from §4), `.python-version` (3.12), `uv.lock`. Package skeleton: every package from CLAUDE.md with an `__init__.py` and a module docstring stating its responsibility. `__main__.py` parses `--data-dir`, `--self-test` and `--log-level`, and shows an empty `QMainWindow` titled "Audio Effects". GPLv3 `LICENSE`, a stub `THIRD_PARTY_NOTICES.txt`, `CHANGELOG.md`, `.gitignore` fixes (§4). Add the README privacy and SmartScreen notes. | `uv sync` works. `uv run python -m audio_effects --data-dir .\devdata` opens an empty window. |
| **T2** | `chore/tooling` | ruff, pyright and pytest configuration, and import-linter contracts (§3). `tests/conftest.py` with offscreen Qt, `tmp_data_root` and an audio generator. One smoke test per level. | The full local gate passes. A deliberate `import PySide6` in `domain` fails `lint-imports`. |
| **T3** | `ci/pipeline` | `ci.yml`, `dependabot.yml`. `release.yml` stubbed with a draft release, checksums and attestation. | CI is green on the PR. |
| **T4** | `spike/s0-packaging` | `packaging/AudioEffects.spec` (one-file, windowed, no UPX, excluded Qt modules, version info, splash). A hello-world window that imports pedalboard, NumPy and sounddevice. A minimal `--self-test`. A CI step that measures exe size. Record the results in `spikes/S0-results.md`. | Size ≤ 120 MB and `--self-test` passes in CI. **The owner** measures cold start ≤ 5 s on a clean VM and checks VirusTotal ≤ 2/70. If S0 fails, apply the ADR 0007 fallback (Nuitka). |
| **T5** | `spike/s1-codecs` | Round-trip WAV, FLAC, OGG and MP3 with pedalboard.io. Control the MP3 bitrate. sounddevice playback with a buffer hot-swap. Decide whether `soundfile` is needed, and update ADR 0004. | Every format round-trips. MP3 ≥ 192 kbps. Glitch-free swap (checked by ear by the owner). |
| **T6** | `spike/s2-latency` | Time Reverb → Delay → EQ → Reverse echo on 3- and 30-minute files, including the tail stage. Record the peak memory. | Phase A ≤ 300 ms, full ≤ 3 s (3 min). 30 min ≤ about 1.5 GB peak. Results are recorded, and ADR 0005 is updated if needed. |
| **T7** | `feature/domain-core` | `domain`: `ParameterSpec`, `EffectType`, `EffectInstance`, `Chain` operations, `ChainSnapshot` + generation, clamping, `next_export_name`, error types, ports. | Unit tests pass (including hypothesis naming). Coverage ≥ 90 %. |
| **T8** | `feature/effects-registry` | `effects/registry.py` with the **13 MVP effects** from Appendix A (IDs, specs, factories; the custom NumPy ones for `reverse_echo`, `reverse`, `speed`, `normalize`, `telephone`). | The DSP invariant suite passes for every registered effect. |
| **T9** | `feature/storage` | Profile and settings repositories, validation (A5), `migrations.py` (v1 baseline), data root and lock in `platform`, the 4 built-in profiles with the §2.3 UUIDs. | Round-trip, validation and built-in validity tests pass. |
| **T10** | `feature/render-service` | `engine.Renderer` (window, full, chunked, tail, limiter), `services.RenderService` (debounce, generations, cancel) with a fake clock and player. | Unit tests pass. The perf test meets the targets (or the gap is reported). |

After T10, the **Planning** stage should slice the UI work into vertical backlog items per use case (UC-01 → UC-10), following the MVP/v1.0 split in Appendix A.

---

## 9. Configuration file contents (pending permission)

### 9.1 `.claude/portal-rules.json`

```json
{
  "git": {
    "protectedBranches": ["main"],
    "blockDirectCommitToProtected": true,
    "blockDirectPushToProtected": true,
    "commitMessagePattern": "^((feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert|spike)(\\([a-z0-9._/-]+\\))?!?: \\S.{0,99}|Revert \".+\")",
    "branchNamePattern": "^(feature|fix|chore|docs|spike|ci|refactor|test)/[a-z0-9._-]+$",
    "pullStrategy": "ff-only"
  },
  "github": {
    "mergeMethod": "squash",
    "allowedMergeMethods": ["squash"],
    "requireApprovalToMerge": false
  },
  "projects": { "transitions": null },
  "claude": {
    "permissionMode": "acceptEdits",
    "allowedPermissionModes": ["plan", "default", "acceptEdits"]
  }
}
```

The commit pattern matches only the subject line (no `$` anchor), so multi-line bodies are fine. It accepts the default `Revert "…"` messages, and it adds a `spike` type for S0–S2.

### 9.2 `.claude/settings.json`

```json
{
  "permissions": {
    "allow": [
      "Bash(uv sync:*)", "Bash(uv lock --check:*)", "Bash(uv tree:*)", "Bash(uv pip list:*)",
      "Bash(uv run pytest:*)", "Bash(uv run ruff check:*)", "Bash(uv run ruff format:*)",
      "Bash(uv run pyright:*)", "Bash(uv run lint-imports:*)",
      "Bash(uv run python -m audio_effects:*)", "Bash(uv run python spikes/:*)",
      "Bash(uv run pyinstaller packaging/AudioEffects.spec:*)",
      "Bash(uv run pyinstaller packaging\\AudioEffects.spec:*)",
      "Bash(./dist/AudioEffects.exe --self-test:*)", "Bash(.\\dist\\AudioEffects.exe --self-test:*)",
      "Bash(git status:*)", "Bash(git diff:*)", "Bash(git log:*)", "Bash(git show:*)",
      "Bash(git branch:*)", "Bash(git switch:*)", "Bash(git checkout -b:*)",
      "Bash(git add:*)", "Bash(git commit:*)", "Bash(git fetch:*)", "Bash(git pull --ff-only:*)",
      "Bash(git stash:*)",
      "Bash(gh pr view:*)", "Bash(gh pr list:*)", "Bash(gh pr checks:*)",
      "Bash(gh run list:*)", "Bash(gh run view:*)"
    ],
    "ask": [
      "Bash(uv add:*)", "Bash(uv remove:*)", "Bash(uv lock:*)",
      "Bash(git push:*)", "Bash(git rebase:*)", "Bash(git reset:*)", "Bash(git tag:*)",
      "Bash(gh pr create:*)", "Bash(gh pr merge:*)", "Bash(gh release:*)"
    ],
    "deny": [
      "Bash(git push --force:*)", "Bash(git push -f:*)",
      "Bash(git push origin main:*)", "Bash(git push origin HEAD:main:*)",
      "Bash(uv publish:*)", "Bash(rm -rf:*)"
    ]
  }
}
```

Adding dependencies, pushing, tagging and merging always need your approval. Read-only and quality commands run without prompts.

---

## 10. Manual setup for the owner (outside the repo)

1. GitHub → Settings → Branches: protect `main`. Require a PR, require the status check `ci` to pass, block force-pushes, and allow **squash merge only** (turn off merge commits and rebase merges).
2. Settings → Actions: set the workflow permissions to **read-only** by default.
3. Enable Dependabot alerts and security updates.
4. Prepare a clean Windows 10 22H2 VM and Windows Sandbox (or a Windows 11 VM) for the S0 and release checks.

---

## 11. Gaps caused by skipped stages

| Skipped stage | Gap | Mitigation in this handoff |
|---|---|---|
| Requirements engineering | No approved FR/NFR IDs. The NFRs are only the brief's G1–G8 and 07's provisional UI targets (WCAG 2.2 AA, breakpoints). | Traceability uses the provisional FR-01 to FR-16 (03 §0). The DoD and tests cite UC, BR and G IDs. G-goals map to tests in README §2.2. |
| Personas & user stories | No story IDs and no per-story acceptance criteria | **UC main, alternative and exception paths are the acceptance criteria.** Planning should create backlog items per UC slice that cite FR/UC/BR IDs. The G2 hallway test (07 §3.3) is the only usability validation. |

---

## Assumptions

1. The approved documents are **not edited**. §2.1 is the authoritative register of amendments (confirmed by the user), and CLAUDE.md points to it.
2. The recommendations for 07 OQ2–OQ5 and OQ7 are adopted as listed in §2.2. OQ1 and OQ6 were confirmed by the user.
3. Package name `audio_effects`, distribution name `audio-effects`, exe name `AudioEffects.exe`, and `src/` layout.
4. `PySide6-Essentials` provides all the Qt modules needed (Widgets, Gui, Core, Svg). Qt Multimedia is not used.
5. Application services are Qt-free. Threading is bridged to Qt in `ui/workers.py`. This is a refinement of 02 §3.1, not a change.
6. Claude Code runs shell commands through the Bash tool. If it uses PowerShell instead, equivalent permission entries will be needed.
7. You are the only developer, so PR approval is not required. CI is the merge gate (confirmed).
8. Coverage thresholds (90 % / 80 %) and the golden-file tolerance (about 1e-4 RMS) are starting values that can be tuned after spike S2.

## Open questions

1. **`.claude/` files.** The user approved creating `.claude/portal-rules.json` and `.claude/settings.json` (2026-11-30), but the tool's permission check blocked the write twice. They need to be created from §9, either by granting the write permission when prompted or by copying the JSON manually.

The other questions (effect tails, amendments A1–A8 and merge approval) were answered by the user on 2026-11-30 and are recorded in §2 and §7.
