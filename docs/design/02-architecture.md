# 02: Analysis & Architecture

Status: Approved 2026-11-30

| | |
|---|---|
| Project | **Audio Effects** (working title) |
| Document | 02: Analysis & design |
| Date | 2026-11-30 |
| Inputs | [00-brief.md](00-brief.md) (approved), plus the user's answers to the analysis questions (2026-11-30) |
| Depth | Standard |

---

## 0. Decisions confirmed in this stage

These answers close several open questions from the brief:

| Brief open question | Decision |
|---|---|
| OQ1 Naming | `song_effect.mp3`, then `song_effect_1.mp3`, `_2`, … (lowest free number) |
| OQ2 Formats | v1 supports **WAV, FLAC, OGG, MP3** only. No M4A/AAC and no FFmpeg. |
| OQ3 Licence | **GPLv3** open source, with **pedalboard** for the core effects |
| OQ5 Waveform | **Yes**: a simple waveform with original and processed overlay and click-to-seek |
| OQ6 Export format | Same format as the source by default, with an optional **WAV/FLAC/MP3 override** |
| OQ7 Storage | **Hybrid**: `%APPDATA%\AudioEffects\` by default, or next to the exe when a portable marker is present |
| Packaging | **PyInstaller `--onefile`**, with **Nuitka** as the fallback |

Still open from the brief: OQ4 (must-have effects) and OQ8 (code signing). See §11.

### Gaps from the skipped stages
- **Requirements engineering was skipped.** There are no numbered FR/NFR IDs, so this document traces to the brief's goals **G1–G8** instead. The effect catalogue, parameter ranges and defaults, and the long-file memory limit are **not yet specified**. They are needed before the UI and Handoff stages. I recommend a short "effect catalogue" table in the Data or UI stage, or as an appendix to Handoff.
- **Personas were skipped.** This is low risk: the brief's §3 user groups are enough.

---

## 1. Domain overview

The domain is small. A **user** opens a **source file** from a **folder**, builds an **effect chain**, **previews** it against the original, and **exports** a new file. Chains can be saved as **profiles**.

### 1.1 Ubiquitous language

| Term | Meaning |
|---|---|
| **Library folder** | The directory the user has opened. The app lists the supported audio files in it (no recursion in v1). |
| **Source file** | The audio file loaded for editing. It is always read-only. |
| **Clip** | The decoded audio of the source in memory: float32, shape `(channels, frames)`, sample rate. |
| **Effect type** | A catalogue entry (e.g. *Reverb*) with an ID, a category, parameter specs and a factory. |
| **Parameter spec** | Name, unit, min, max, default, step, and scale (linear, log or dB). |
| **Effect instance** | One use of an effect type in a chain: parameter values plus an **enabled (bypass)** flag. |
| **Effect chain** | An ordered list of effect instances. Order matters. |
| **Whole-clip effect** | An effect that needs the entire clip, such as Reverse, Reverse echo, Speed or Normalize. It cannot be rendered in windows. |
| **Chain snapshot** | An immutable copy of a chain with a generation number. This is what the renderer processes. |
| **Render** | Applying a snapshot to a clip. A *preview render* writes to memory; an *export render* streams to a file. |
| **A/B** | Switching playback between the original and processed buffers at the same position. |
| **Profile** | A named, saved chain (effects, order, bypass and parameters) in versioned JSON. It is either *built-in* (read-only) or *user*. |
| **Export** | Writing the processed audio to a new, never-existing file next to the source. |
| **Data root** | The folder that holds the profiles, settings and logs: `%APPDATA%` or the portable folder. |

### 1.2 Bounded contexts

The bounded contexts map to Python packages inside one process (ADR 0001).

| Context | Responsibility | Key concepts | Package |
|---|---|---|---|
| **Library** | List the supported files in a folder and read their metadata (duration, format, rate, channels) without loading the audio | Library folder, file entry | `library` |
| **Effects catalogue** | Define the effect types, parameter specs and factories, wrapping pedalboard plugins and the custom NumPy effects | Effect type, parameter spec | `effects` |
| **Chain editing** (core domain) | Edit the chain: add, remove, reorder, bypass, set parameters. Validation, clamping, undo-friendly immutable snapshots. | Effect chain, instance, snapshot | `domain` |
| **Rendering** | Turn a snapshot plus a clip into processed audio: windowed or full, streaming, cancellable. Also builds the waveform peak cache. | Render job, generation | `engine` |
| **Playback** | Transport (play, pause, stop, seek) and A/B buffer swapping on the audio device | Player, active buffer | `playback` |
| **Export** | Unique naming, choosing the format and encoder, and the safe "create if absent" write | Export request, target name | `export` (naming rule in `domain`) |
| **Profiles** | Save, load, rename, delete, import and export profiles; built-ins; schema migration | Profile, schema version | `storage` |
| **Platform** | Data root resolution, settings, logging, single-instance lock, diagnostics | App paths, settings | `platform` |

```mermaid
flowchart LR
    LIB["Library"] -->|"selected file"| PB["Playback"]
    LIB -->|"selected file"| RND["Rendering"]
    CAT["Effects catalogue"] -->|"effect types and specs"| CH["Chain editing<br/>(core domain)"]
    CH -->|"chain snapshot"| RND
    RND -->|"processed buffer, peaks"| PB
    CH -->|"chain"| PROF["Profiles"]
    PROF -->|"chain"| CH
    CH -->|"snapshot"| EXP["Export"]
    RND -->|"streaming render"| EXP
    PLAT["Platform<br/>paths, settings, logs"] -.-> PROF
    PLAT -.-> LIB
```

The relationships follow a conformist pattern: every context uses the **Effects catalogue**'s types. **Chain editing** is upstream of Rendering, Export and Profiles.

---

## 2. System context (C4 level 1)

```mermaid
flowchart TB
    user(["Home user / hobbyist creator<br/>(Person)"])
    dev(["Owner / developer<br/>(Person)"])

    app["Audio Effects<br/>(Software system)<br/>Portable Windows exe: browse, apply effects,<br/>preview A/B, export, profiles"]

    fs[("Windows file system<br/>(External)<br/>user audio folders")]
    audio["Windows audio subsystem<br/>(External)<br/>MME / DirectSound / WASAPI via PortAudio"]
    gh["GitHub<br/>(External)<br/>repo, Actions, Releases"]
    ss["SmartScreen / Defender<br/>(External)<br/>reputation and AV checks"]

    user -->|"downloads exe"| gh
    user -->|"uses"| app
    app -->|"reads source files, writes new *_effect files"| fs
    app -->|"plays audio"| audio
    ss -.->|"scans exe at first run"| app
    dev -->|"pushes code, tags releases<br/>(CI builds and publishes exe + checksums)"| gh
```

**Key point:** at runtime the app makes **no network connections**. GitHub matters only for distribution.

---

## 3. Containers (C4 level 2)

For a desktop app, the "containers" are the single exe process and the local data stores it owns. The build pipeline is shown separately because it is a separately run system.

```mermaid
flowchart TB
    user(["User"])

    subgraph PC["User's Windows 10/11 x64 PC"]
        subgraph EXE["AudioEffects.exe (Python 3.12 process, PyInstaller one-file)"]
            UI["Desktop UI<br/>PySide6 Qt Widgets<br/>main thread"]
            CORE["Application core<br/>domain, effects, engine, export, storage<br/>pure Python + NumPy + pedalboard"]
            RW["Render worker<br/>QThread, pedalboard releases GIL"]
            AUD["Audio output<br/>sounddevice / PortAudio callback thread"]
        end
        DATA[("Data root<br/>%APPDATA%\AudioEffects or exe-dir\data<br/>profiles/*.aefx.json, settings.json, logs/")]
        FOLDER[("User audio folder<br/>source files (read-only)<br/>*_effect files (create-only)")]
        TMP[("%TEMP%\_MEIxxxx<br/>PyInstaller unpack dir")]
        DEV["Audio device"]
    end

    user --> UI
    UI <-->|"commands / view models"| CORE
    CORE -->|"render jobs"| RW
    RW -->|"processed buffers"| CORE
    CORE -->|"buffer swap"| AUD
    AUD --> DEV
    CORE <-->|"JSON read/write"| DATA
    CORE <-->|"decode / encode (pedalboard.io)"| FOLDER
    EXE -.->|"unpacked at launch"| TMP

    subgraph CI["GitHub (build and distribution)"]
        GA["GitHub Actions<br/>windows-latest: lint, test, build, smoke test"]
        REL[("GitHub Releases<br/>exe, SHA256SUMS, notices, attestation")]
        GA --> REL
    end
    REL -.->|"download"| user
```

### 3.1 Component view (inside the process)

This view helps Handoff. The detailed module structure is defined there.

```mermaid
flowchart LR
    subgraph ui["ui (PySide6)"]
        MW["MainWindow"]
        LV["LibraryPanel"]
        CV["ChainPanel + EffectCards"]
        WV["WaveformWidget (QPainter)"]
        TV["Transport + A/B"]
        PV["ProfilesPanel"]
        VM["ViewModels / Presenters"]
    end
    subgraph app["application services"]
        SES["EditingSession<br/>(current file, chain, generation)"]
        RS["RenderService<br/>debounce, jobs, cancel"]
        ES["ExportService"]
        PS["ProfileService"]
        LS["LibraryService"]
    end
    subgraph core["core (no Qt)"]
        DOM["domain<br/>Chain, EffectInstance, Snapshot,<br/>next_export_name()"]
        REG["effects.registry<br/>native (pedalboard) + custom (NumPy)"]
        ENG["engine<br/>Renderer, chunking, peaks"]
    end
    subgraph adapters["adapters"]
        COD["AudioCodec port<br/>pedalboard.io (fallback soundfile)"]
        PLY["Player port<br/>sounddevice"]
        REPO["ProfileRepository / SettingsRepository<br/>JSON + AppPaths"]
    end
    MW --- LV & CV & WV & TV & PV
    LV & CV & WV & TV & PV --> VM --> SES
    SES --> RS & ES & PS & LS
    RS --> ENG --> REG
    SES --> DOM
    ES --> DOM
    ES --> ENG
    ES --> COD
    LS --> COD
    RS --> PLY
    PS --> REPO
```

### 3.2 Preview flow (critical path for G3)

```mermaid
sequenceDiagram
    actor U as User
    participant UI as UI thread
    participant S as EditingSession / RenderService
    participant W as Render worker
    participant P as Player (PortAudio cb)
    U->>UI: drag Reverb "room size"
    UI->>S: set_param(...) → snapshot gen=42
    Note over S: debounce 150 ms (newer edits replace gen)
    S->>W: render(gen 42, playhead window ≈10 s)
    W-->>S: window buffer (gen 42)
    S->>P: hot-swap processed buffer (keep position)
    Note over U,P: change audible, target ≤ 1 s
    S->>W: render(gen 42, full clip, chunked)
    loop each ~1 s chunk
        W->>S: newer gen? → abort
    end
    W-->>S: full buffer + peaks (gen 42)
    S->>P: swap full buffer
    S->>UI: update waveform overlay
```

---

## 4. Architecture style

| Option | Pros | Cons | Fit |
|---|---|---|---|
| **A. Single script / "big ball" Qt app** | Fastest start | DSP tangled with UI, hard to test, and hard for Claude Code to change safely | Poor |
| **B. Modular monolith: layered core plus adapters (MVP UI)** ✅ | One process and one artefact; the core is testable without Qt or audio hardware; clear module seams | Boundaries are kept by convention or linting only | **Best** |
| **C. Microkernel with effect plugins loaded from disk** | Third parties can add effects | Security risk (executing arbitrary code), packaging complexity, not needed for v1 | Over-engineered |

**Recommendation: B.** It is the simplest style that meets every NFR (G1–G8) for one developer. The effect registry provides the extensibility of C internally, without loading plugins at runtime. Microservices and serverless are not relevant to an offline desktop tool. See [ADR 0001](adr/0001-modular-monolith-desktop-app.md).

**Threading model:**

| Thread | Work | Rule |
|---|---|---|
| UI (main) | Qt widgets and view models | Must never decode, render or encode |
| Render worker (1) | Preview renders, peak cache, export | Pedalboard releases the GIL. Results are tagged with their generation. |
| Library scanner (pool, 2) | File metadata for the folder list | Cancellable when the folder changes |
| PortAudio callback | Copies frames from the active buffer | No allocation, no locks beyond an atomic reference read |

---

## 5. Technology stack

The brief fixes the language (Python), the platform (Windows x64), the budget (£0), the team (one Python developer plus Claude Code) and the hosting (none). The options below are judged against those constraints.

### 5.1 Summary

| Layer | Choice | ADR |
|---|---|---|
| Language / runtime | Python **3.12** x64, managed with `uv` and a lockfile | 0008 |
| Frontend (GUI) | **PySide6 6.8+** Qt Widgets, Fusion style, custom QPainter waveform | [0003](adr/0003-pyside6-gui.md) |
| "Backend" (app core) | In-process Python services, NumPy | [0001](adr/0001-modular-monolith-desktop-app.md) |
| DSP | **pedalboard** plus custom NumPy effects; no SciPy | [0002](adr/0002-gplv3-licence-and-pedalboard-dsp.md) |
| Audio file I/O | **pedalboard.io.AudioFile**, with `soundfile` as fallback | [0004](adr/0004-audio-io-and-playback.md) |
| Playback | **sounddevice** (PortAudio) | [0004](adr/0004-audio-io-and-playback.md) |
| Data store | **Versioned JSON** files, hybrid data root | [0006](adr/0006-json-storage-hybrid-portable.md) |
| Auth | **None.** Single-user local app; relies on the OS user account | §7 |
| Packaging | **PyInstaller `--onefile --windowed`**, Nuitka fallback | [0007](adr/0007-pyinstaller-onefile-packaging.md) |
| Hosting / distribution | **GitHub Releases** | [0008](adr/0008-github-actions-ci-and-releases.md) |
| CI/CD | **GitHub Actions** (`windows-latest`) | [0008](adr/0008-github-actions-ci-and-releases.md) |
| Observability | Local rotating log, crash dialog, `faulthandler`; no telemetry | [0010](adr/0010-local-logging-no-telemetry.md) |
| Testing | pytest, pytest-qt, golden-audio DSP tests, exe `--self-test`, clean-VM manual check | §5.9 |
| Quality tooling | ruff, pyright, import-linter | 0008 |

### 5.2 GUI

| Option | Pros | Cons | Size | Team fit |
|---|---|---|---|---|
| **PySide6** ✅ | Rich widgets, high-DPI support, accessibility, dark mode, LGPL | Largest dependency (+40–60 MB) | High | Good: well documented, and Claude Code knows it well |
| Tkinter / CustomTkinter | Tiny, built in | Dated look, weak sliders and DPI handling, a custom waveform is awkward | Very low | Good |
| Dear PyGui | Fast, GPU-drawn, good for audio UIs | Non-native look, weaker accessibility and keyboard navigation, smaller community | Low | Medium |

**Recommendation: PySide6.** The UI is the product, so the size cost is worth it.

### 5.3 DSP engine

| Option | Pros | Cons | Licence | Fit |
|---|---|---|---|---|
| **pedalboard + custom NumPy** ✅ | Studio-quality JUCE effects, fast C++, releases the GIL, streaming support, includes I/O | GPLv3 (accepted); about 15–30 MB | GPLv3 | Best for R4/R5 |
| NumPy + SciPy, all custom | Permissive licence, full control | Weeks of DSP work, quality risk, feedback effects slow in Python | BSD | Weak |
| pyo / SuperCollider bindings | Very capable | Real-time-server model, awkward packaging | LGPL/GPL | Poor |

**Recommendation: pedalboard.** The proposed mapping from catalogue to implementation is below. It is provisional until the catalogue and its parameters are agreed (§0 gap).

| Effect | Implementation |
|---|---|
| Echo/Delay, Reverb, Chorus, Phaser, Compressor, Gain, Distortion, Bit-crusher, Low-pass, High-pass, 3-band EQ (LowShelf, Peak, HighShelf), Limiter | pedalboard native |
| Reverse echo | Custom wrapper: reverse → pedalboard Delay or Reverb (wet) → reverse → mix *(whole-clip)* |
| Reverse, Speed change (resample), Normalize, Fade in/out | Custom NumPy *(whole-clip, except fades)* |
| Tremolo, Vibrato | Custom NumPy: LFO on gain, LFO-modulated fractional delay |
| Flanger | pedalboard Chorus with a short delay and feedback if it sounds right, otherwise a custom modulated delay |
| Telephone/Radio | A preset composed of HP, LP, Distortion and Compressor (exposed as an effect with a few macro parameters) |
| Pitch shift keeping tempo (stretch) | pedalboard PitchShift |

**Export safety (G5):** an always-on peak-safe stage at the end of the chain (pedalboard Limiter at −1 dBFS, which can be bypassed in advanced settings).

### 5.4 Audio I/O and playback

| Option | Pros | Cons | Fit |
|---|---|---|---|
| **pedalboard.io.AudioFile** ✅ | Already a dependency; WAV/FLAC/OGG/MP3 without FFmpeg; streaming and seek | MP3 bitrate control and OGG write need verifying (spike S1) | Best |
| soundfile (libsndfile ≥ 1.1) | Mature, MP3 read and write, tiny | Another dependency; MP3 bitrate control is coarse | Fallback |
| pydub + FFmpeg | Every format | +40–80 MB, LGPL/GPL FFmpeg build questions; ruled out for v1 | No |

| Playback option | Pros | Cons | Fit |
|---|---|---|---|
| **sounddevice** ✅ | Plays NumPy buffers directly, callback control for instant A/B, tiny | Host API and device quirks need testing | Best |
| Qt Multimedia `QAudioSink` | Stays in Qt | Newer Qt pulls FFmpeg backend DLLs (size); clumsier buffer swapping | Poor |
| PyAudio | Classic | Older API, needs manual buffer handling | OK |

### 5.5 Data store

| Option | Pros | Cons | Fit |
|---|---|---|---|
| **JSON files** ✅ | Shareable profiles (one file each), human-readable, no dependencies | No queries (none are needed) | Best |
| SQLite | Transactions, queries | Profiles are no longer simple shareable files; overkill | Poor |
| TOML / INI | Readable | Awkward for nested chains | OK |

### 5.6 Packaging

| Option | Pros | Cons | Fit |
|---|---|---|---|
| **PyInstaller one-file** ✅ | Mature, PySide6 and NumPy hooks, quick builds | Unpacks to %TEMP% each launch (start-up time), AV false positives | Primary |
| Nuitka one-file | Compiled; often faster start and fewer AV flags | Slow builds, needs MSVC, more hook edge cases | Fallback |
| cx_Freeze / Briefcase | Good with installers | No real single-file exe | No |

**Expected footprint (to verify in S0):** Python ≈ 15 MB, Qt core/gui/widgets ≈ 45 MB, NumPy ≈ 25 MB, pedalboard ≈ 20 MB, other ≈ 5 MB. That is about 110 MB uncompressed and roughly **60–80 MB compressed** in the one-file exe, within G7's 120 MB.

### 5.7 Hosting and distribution

| Option | Pros | Cons | Cost | Fit |
|---|---|---|---|---|
| **GitHub Releases** ✅ | Free, beside the code, checksums and attestations | Unsigned exe gets SmartScreen warnings | £0 | Best |
| winget manifest (later) | `winget install` convenience | Needs stable releases; still unsigned | £0 | v1.x add-on |
| Microsoft Store (MSIX) | Signed by the Store, no SmartScreen | Not a single exe, $19 developer fee, packaging work | ~$19 | Later, if wanted |

### 5.8 CI/CD

| Option | Pros | Cons | Fit |
|---|---|---|---|
| **GitHub Actions** ✅ | Free for public repos, Windows runners, attestations, Dependabot | Runner is not a "clean" machine | Best |
| Local builds | No setup | Not reproducible, "works on my machine" | Poor |

### 5.9 Observability and testing

- **Observability:** see [ADR 0010](adr/0010-local-logging-no-telemetry.md). Local logs only. Sentry and other telemetry are rejected because they would break the "no data collected" promise and need network access.
- **Testing pyramid:**

| Level | Tool | What it covers | Goal |
|---|---|---|---|
| Unit (core) | pytest, hypothesis | Naming function (exhaustive and property-based), chain operations, clamping, profile migration and round-trip | G4, G6 |
| DSP | pytest + NumPy | Per effect: output shape, rate and channel count preserved; bypass equals identity; no NaN or Inf; peak ≤ 0 dBFS after the limiter; golden-file comparison with tolerance; reverse echo pre-swell check | G5 |
| Performance | pytest-benchmark | 3-minute stereo 44.1 kHz with a typical 4-effect chain: Phase A ≤ 300 ms, full render ≤ 3 s on a CI runner | G3 |
| Integration | pytest | Decode → render → encode for each format; corrupt or truncated files raise a friendly error | G8 |
| UI | pytest-qt (offscreen) | Key flows: load, add effect, toggle bypass, export, save profile | G2 |
| Packaged exe | `AudioEffects.exe --self-test` in CI | The bundle is complete (codecs, Qt plugins, pedalboard) | G1 |
| Manual release check | Clean Windows 10 22H2 and 11 VM or Windows Sandbox | Cold start ≤ 5 s, SmartScreen path, playback | G1, G7 |

---

## 6. Integrations and external services

| Integration | Type | Direction | Notes |
|---|---|---|---|
| Windows file system | OS API | Read sources, create-only exports, R/W data root | Long paths (`\\?\`) and Unicode names must work, and read-only folders must be handled |
| Windows audio (PortAudio → MME/DirectSound/WASAPI) | Native library | Output | Default device; recover from device loss. No exclusive mode in v1. |
| Windows theme / DPI | Qt | Read | Dark/light mode via `QStyleHints.colorScheme`; per-monitor DPI v2 |
| GitHub Releases / Actions | Build-time only | Publish | No runtime connection. No update checks in v1. |
| Explorer (optional, v1.x) | `Open with…` / command-line argument | Inbound | `AudioEffects.exe <file>` opens the file's folder with the file selected. Cheap; recommended. |

There are no third-party APIs, accounts or cloud services.

---

## 7. Security architecture

The threat model is small: a local, offline, single-user app. The realistic threats are **hostile input files**, **hostile shared profiles**, **data loss through overwriting**, and **supply-chain tampering** with the distributed exe.

| Area | Design |
|---|---|
| **Authentication** | None. The app runs as the logged-in Windows user and gains no privileges. No admin rights are needed or requested (`asInvoker` manifest). |
| **Authorisation** | Relies on NTFS permissions. The app writes only to (a) the data root and (b) the source file's folder, and only creates new files there (ADR 0009). |
| **Data protection (user files)** | Sources are opened read-only. Export is create-only with an atomic rename (ADR 0009). Audio never leaves the machine and there are no network calls. |
| **Hostile audio files** | Decoding happens in mature native libraries (pedalboard and JUCE, or libsndfile). Each decode is wrapped in try/except with a friendly error. File size and duration limits are applied before full decode (metadata first). Dependabot keeps the codec libraries patched. |
| **Hostile profiles** | JSON only; no pickle, YAML tags or eval. Size limit 1 MB. Schema validation. Effect IDs come from an allow-list (the registry). Numbers are clamped to their parameter specs. Profiles hold no file paths, so they cannot cause writes elsewhere. |
| **Secrets** | None at runtime. In CI, only `GITHUB_TOKEN` with least-privilege `permissions:`. Any future signing keys go in a protected GitHub Environment with required reviewers, or are handled by SignPath and never stored in the repo. |
| **Supply chain** | `uv.lock` with hashes; Dependabot; builds in CI only; `SHA256SUMS.txt` plus **GitHub artifact attestation** on each release; release notes explain how to verify. |
| **Privacy** | No telemetry. Logs stay local and record file names only at DEBUG level. A short privacy statement goes in the README. |
| **Licence compliance** | GPLv3 `LICENSE`, `THIRD_PARTY_NOTICES` (PySide6/Qt LGPLv3, pedalboard/JUCE GPLv3, NumPy BSD, PortAudio MIT, LAME/libsndfile LGPL, etc.), an About → Licences dialog, and the source tag linked from each release. |

---

## 8. Environments

| Environment | Purpose | How |
|---|---|---|
| **Dev** | Daily development | Local Windows machine, `uv sync`, `uv run python -m audio_effects`. A dev data root (`--data-dir .\devdata`) keeps the real `%APPDATA%` clean. |
| **CI / test** | Automated checks on every push or PR | GitHub Actions `windows-latest`: lint, types, unit, DSP, perf (warn only), pytest-qt offscreen, PyInstaller build, `--self-test` |
| **Pre-release** | Human acceptance per release | A draft GitHub Release. The owner runs the exe on a **clean Windows 10 22H2 VM and Windows 11 / Windows Sandbox**: G1, G7, SmartScreen flow, playback on a real device |
| **Production** | Users | A published GitHub Release (`vX.Y.Z`). Pre-releases (`vX.Y.Z-beta.N`) are optional for testers. |

The data root is the only per-environment configuration. There are no servers and no feature flags.

---

## 9. Deployment approach

```mermaid
flowchart LR
    A["Commit / PR"] --> B["CI: lint · types · tests"]
    B --> C["PyInstaller build"]
    C --> D["exe --self-test"]
    D -->|"tag vX.Y.Z"| E["Draft GitHub Release<br/>exe · SHA256SUMS · notices · attestation"]
    E --> F["Manual clean-VM check"]
    F -->|"publish"| G["Users download"]
```

- **Versioning:** SemVer. The version is embedded in the exe resource, the About dialog and the profile `app_version` field.
- **Upgrade:** users download the new exe. Data in the data root is migrated on first load. A backup `profiles.bak\` copy is kept before any schema migration.
- **Rollback:** download the previous release. Profiles written by a newer schema load read-only in older versions with a warning, never silently corrupted.
- **First milestone = packaging spike** (S0), before any feature work. See §10.

---

## 10. Technical spikes to run first

| Spike | Question | Pass criteria |
|---|---|---|
| **S0 Packaging** | Hello-world PySide6 + NumPy + pedalboard + sounddevice as a PyInstaller one-file build | ≤ 120 MB, cold start ≤ 5 s on a clean VM, ≤ 2/70 VirusTotal hits; otherwise try Nuitka |
| **S1 Codecs and playback** | pedalboard.io read and write for WAV/FLAC/OGG/MP3; MP3 bitrate control; 44.1 and 48 kHz playback | Round-trip all formats; MP3 ≥ 192 kbps; glitch-free playback and A/B swap |
| **S2 Render latency and memory** | A 3-minute and a 30-minute file through Reverb → Delay → EQ → Reverse echo | Phase A ≤ 300 ms, full ≤ 3 s for 3 minutes; 30 minutes stays within the memory budget (≈ 1.5 GB peak) |

---

## 11. Architecture decision records

| # | Title | Status |
|---|---|---|
| [0001](adr/0001-modular-monolith-desktop-app.md) | Single-process modular monolith with a Qt-free core | Proposed |
| [0002](adr/0002-gplv3-licence-and-pedalboard-dsp.md) | GPLv3 licence, with pedalboard as the DSP engine | Proposed (licence confirmed by user) |
| [0003](adr/0003-pyside6-gui.md) | PySide6 Qt Widgets with a custom waveform widget | Proposed |
| [0004](adr/0004-audio-io-and-playback.md) | pedalboard.io for file I/O, sounddevice for playback | Proposed (verify in S1) |
| [0005](adr/0005-preview-render-pipeline.md) | Debounced, cancellable, windowed preview rendering | Proposed (verify in S2) |
| [0006](adr/0006-json-storage-hybrid-portable.md) | Versioned JSON, hybrid %APPDATA% or portable data root | Proposed (confirmed by user) |
| [0007](adr/0007-pyinstaller-onefile-packaging.md) | PyInstaller one-file, Nuitka fallback | Proposed (confirmed by user) |
| [0008](adr/0008-github-actions-ci-and-releases.md) | GitHub Actions CI and tag-driven Releases | Proposed |
| [0009](adr/0009-non-destructive-export-naming.md) | Non-destructive export with atomic create-if-absent naming | Proposed (pattern confirmed by user) |
| [0010](adr/0010-local-logging-no-telemetry.md) | Local logs and crash reports, no telemetry | Proposed |

---

## Assumptions

1. Python 3.12 x64 has current Windows wheels for pedalboard, PySide6, NumPy and sounddevice. Versions are pinned in `uv.lock`.
2. `pedalboard.io.AudioFile` can write OGG and MP3 with usable quality settings. If not, `soundfile` replaces it behind the same port (ADR 0004).
3. Pedalboard's effect set is good enough for the brief's catalogue. Only Reverse echo, Reverse, Speed, Tremolo, Vibrato, Fades, Normalize and possibly Flanger are custom.
4. SciPy is not needed. It will be added only if a custom effect really requires it.
5. One file is open at a time, with one app instance per data root (lock file).
6. The library folder listing is non-recursive.
7. A peak-safe limiter at −1 dBFS is on by default at the end of every chain (G5).
8. The portable marker is a `portable.txt` file or a `data\` folder next to the exe.
9. The default host API is used for playback. There is no device picker in v1, but a device menu is cheap to add if users ask.
10. The app is unsigned in v1. Users accept the SmartScreen "More info → Run anyway" step, which the README documents.
11. MP3 export bitrate = max(source bitrate, 192 kbps), capped at 320 kbps.

## Open questions

1. **Must-have effects (brief OQ4, still open).** Which catalogue effects are required for v1 MVP and which can come later? I suggest an MVP set of Echo, Reverse echo, Reverb, Low/High-pass, EQ, Gain/Normalize, Distortion, Reverse and Speed, with the rest in v1.0. This should be settled before the UI stage, together with the parameter ranges and defaults, because Requirements was skipped.
2. **Long-file limit.** A 30-minute stereo file needs about 1.4 GB of RAM while previewing (original plus processed). Is it acceptable to **warn above 15 minutes** and keep processing, or should we lower G8's 30-minute target, or invest in disk-backed or prefix-cached rendering?
3. **Code signing (brief OQ8).** Should we apply to the **SignPath Foundation** (free code signing for OSS projects) once v1 is public? It removes most SmartScreen and AV friction but adds a CI integration step.
4. **"Open with" integration.** Should passing a file on the command line (drag onto the exe, or "Open with") be in v1? It costs little and makes the tool feel native.
5. **Effect parameter automation.** Confirm that v1 parameters are static over the clip, with no envelopes or automation (assumed).
