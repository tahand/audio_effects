# Project Brief: Audio Effects for Windows

Status: Approved 2026-11-30

| | |
|---|---|
| Working title | **Audio Effects** (placeholder, can be renamed) |
| Document | 00 — Project brief |
| Date | 2026-11-30 |
| Next stage | 01 — Requirements |

---

## 1. Vision

A small, portable Windows desktop app that a home user can download as **one `.exe`**, point at a folder, pick an audio file, layer some standard effects on it (echo, reverse echo, reverb and so on), listen while adjusting them, and save the result next to the original without overwriting anything. Effect combinations the user likes can be saved as **profiles** and reused with one click.

> *"Open a folder, pick a sound, make it sound cool, save it. No install, no setup."*

## 2. Problem statement

Home users who want to add a quick effect to a voice memo, sample, podcast clip or song have two kinds of option today:

- **Full audio editors and DAWs** such as Audacity or Reaper. These are powerful but need an install and are built around timelines, tracks and destructive edits. That is more than most people need for "add some echo".
- **Online converters.** These need an upload, have size limits, are often covered in ads, raise privacy concerns, and seldom let you preview and tweak settings or save presets.

There is a gap for a **portable, preview-first, effects-only tool** that works on local files, never overwrites the original, and remembers favourite settings.

## 3. Target users and stakeholders

| Group | Description | Interest / needs |
|---|---|---|
| **Primary user: home user** | A non-technical or lightly technical Windows 10/11 user. Has audio files in a folder (downloads, recordings, samples). | Simple UI, instant preview, sensible default settings, no install, original files left untouched. |
| **Secondary user: hobbyist creator** | A podcaster, content creator or musician who wants repeatable effect chains. | Profiles, more effect parameters, batch-like reuse, good output quality. |
| **Owner / developer** | The repository owner (TAHand), building with Claude Code. | Python codebase that is easy to maintain, simple build into a single exe, low running cost (none). |
| **Distribution channel** | GitHub Releases (assumed). | A signed or at least reputable binary, release notes, licence compliance for bundled libraries. |

Only one user type actually uses the app, so separate persona work adds little (see §8).

## 4. Scope

### In scope (v1)

1. **Browse a folder.** Choose a directory and list the supported audio files in it, with name, duration and format. Filtering or search by name is optional.
2. **Select and preview.** Load one file and play, pause, stop and seek. Toggle between **original** and **processed** (A/B).
3. **Effect chain.** Add standard effects to an ordered chain. Each effect has:
   - an **on/off (bypass)** toggle,
   - adjustable parameters (sliders with numeric entry) with sensible defaults,
   - remove and reorder controls.
4. **Iterate.** Change settings and re-preview until the result sounds right.
5. **Export (non-destructive).** Write to the **same folder**, in the **same format**, named `<name>_effect.<ext>`. If that name exists, add a counter: `<name>_effect_1.<ext>`, `<name>_effect_2.<ext>`, … (exact pattern to confirm, see Open questions). Never overwrite.
6. **Profiles.** Save the current chain (effects, order, on/off state and settings) as a named profile. Load, apply, rename, delete, and import/export profiles as files for sharing. Ship a few built-in profiles (e.g. "Cave", "Radio voice", "Ghostly whisper").
7. **Single portable executable.** One `.exe` that needs no Python, runtime or codec install.

### Initial effect catalogue (v1 candidates, finalised in Requirements)

| Category | Effects |
|---|---|
| Time-based | Echo/Delay, **Reverse echo**, Reverb, Chorus, Flanger |
| Modulation | Tremolo, Phaser, Vibrato |
| Tone / filter | Low-pass, High-pass, 3-band EQ (bass/mid/treble) |
| Dynamics / level | Gain, Normalize, Compressor, Fade in/out |
| Character | Distortion/Overdrive, Bit-crusher, Telephone/Radio (band-pass preset) |
| Whole-clip | Reverse, Speed change (pitch follows speed) |

Pitch shift that keeps the tempo is a stretch goal, because it is harder to do well without heavy dependencies.

### Explicitly out of scope (v1)

- Waveform **editing**: cut, trim, splice, multi-track mixing, timeline.
- Recording from a microphone.
- **Batch processing** of many files at once (good candidate for v2, since profiles make it easy).
- Real-time live-input effects or VST/plugin hosting.
- Video files, or extracting audio from video.
- Formats that need FFmpeg (M4A/AAC, WMA) unless confirmed (see Risks R3).
- macOS/Linux builds, an installer (MSI), auto-update, cloud sync of profiles, user accounts.
- Localisation (English only).

## 5. Goals and success measures

| # | Goal | Success measure (target) |
|---|---|---|
| G1 | Zero-install distribution | A single `.exe` runs on a clean Windows 10 (22H2) and Windows 11 x64 machine with **no** extra installs. Verified on a clean VM. |
| G2 | Fast to first result | A new user can apply an effect and export in **≤ 60 seconds** and **≤ 6 clicks** after launch (hallway test with 3 people). |
| G3 | Preview-driven tweaking | After a setting change, the processed preview is audible in **≤ 1 s** for a 3-minute stereo 44.1 kHz file on a mid-range laptop. |
| G4 | Safe output | **0** cases of overwriting or modifying a source file. Unique-name logic is covered by automated tests. |
| G5 | Output quality | No clipping introduced by default settings (peak-safe limiter/normalise on export). Same sample rate and channel count as the source. MP3 export at ≥ 192 kbps or matching the source. |
| G6 | Reusable profiles | Profiles round-trip exactly (save → load → identical render). Profile files survive app upgrades (versioned format). |
| G7 | Reasonable footprint | Exe size **≤ 120 MB**. Cold start to usable window **≤ 5 s**. |
| G8 | Stability | No crash on unsupported or corrupt files: a friendly error is shown. Files up to 30 min / ~300 MB WAV can be processed. |

## 6. Constraints

| Constraint | Detail |
|---|---|
| **Deadline** | None stated. Assumed to be a personal project with no fixed date. Planning will propose an MVP-first milestone. |
| **Budget** | Assumed **£0/$0**: free and open-source libraries only, no paid services. Code signing certificate not budgeted (see R1). |
| **Team** | A single developer working with Claude Code. Python skills assumed. No dedicated designer or tester. |
| **Technology (mandated)** | **Python.** Output must be a **single self-contained Windows `.exe`**. |
| **Platform** | Windows 10/11, x64. Runs offline. |
| **Hosting** | None. A local desktop application. Distributed as a download (GitHub Releases assumed). No servers. |
| **Data and storage** | Audio files stay on the user's machine. Profiles and settings are stored as JSON under `%APPDATA%\AudioEffects\`. Optionally, a portable mode keeps them next to the exe. |
| **Compliance / regulatory** | No personal data is collected and there is no telemetry, so GDPR exposure is minimal. **Open-source licence compliance** of bundled libraries is the main obligation (e.g. LGPL for Qt/PySide6 and libsndfile/LAME). A licence/third-party notices screen is required. |
| **Accessibility** | Keyboard navigable and readable at 125–150 % Windows scaling (good practice, not regulated). |

## 7. Known risks

| # | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R1 | **Unsigned single-file exe triggers SmartScreen or antivirus false positives.** PyInstaller one-file builds are often flagged. | High | Medium | Document the "More info → Run anyway" step. Build with a fresh bootloader or consider Nuitka. Submit to AV vendors for whitelisting. Consider a code-signing certificate later (cost). |
| R2 | **Exe size and startup time.** One-file builds unpack to a temp folder on every launch, and Qt + NumPy/SciPy is large. | Medium | Medium | Trim Qt modules, exclude unused SciPy parts, use UPX carefully. Measure against G7 early (build spike in sprint 1). |
| R3 | **Format support without FFmpeg.** WAV/FLAC/OGG are easy. MP3 read/write relies on libsndfile ≥ 1.1 (bundled in recent `soundfile` wheels). M4A/AAC needs FFmpeg (large, licensing questions). | Medium | Medium | v1 = WAV, FLAC, OGG, MP3. Treat M4A/AAC as a v2 option with a bundled LGPL FFmpeg build if wanted. |
| R4 | **Preview latency on long files.** Re-rendering a whole file on every slider move may be slow. | Medium | High (core UX) | Debounced re-render. Preview the region around the playhead first, then render the full file in the background. NumPy/SciPy vectorised DSP. Validate in the analysis stage. |
| R5 | **Effect quality.** Hand-written reverb or chorus can sound poor. | Medium | Medium | Use proven algorithms (Freeverb, Schroeder) or a mature DSP library. See the licensing note in §9. |
| R6 | **Lossy re-encode quality loss** (MP3 → MP3). | Low | Low | Match or exceed the source bitrate. Optionally allow "export as WAV". |
| R7 | **Memory on very long files** (float32 stereo in RAM). | Low | Medium | Set a soft limit and warn. Use chunked processing for export. |
| R8 | **Scope creep** (editing, batch, more formats). | Medium | Medium | Hold to the out-of-scope list. Put extras in a v2 backlog. |

## 8. Recommended design stages and depth

This is a single-user, offline desktop utility with no regulatory burden. The weight should fall on **UI** (the product *is* the interaction) and **analysis** (packaging, audio stack and preview architecture are the real technical risks). Ceremony elsewhere is kept light.

| Stage | Include | Depth | Reason |
|---|---|---|---|
| Requirements | ✅ | standard | Turn the feature list into testable functional and non-functional requirements: effects and parameter ranges, naming rule, formats, performance targets. |
| Analysis | ✅ | standard | Key technical decisions: GUI toolkit, DSP library vs custom, preview/render architecture, single-exe packaging and licensing. |
| Use cases | ✅ | light | A handful of flows (browse, preview, tweak, export, manage profiles). Short use-case list with main and alternative paths. |
| Personas | ❌ | — | One homogeneous user group, already described in §3. A separate stage adds no new information. |
| Process | ✅ | light | One end-to-end user workflow plus the export/naming logic. A single diagram is enough. |
| Data | ✅ | light | Only persistent data is the profile/settings JSON schema (versioned) and the in-memory effect-chain model. |
| UI | ✅ | thorough | Core of the product: layout, effect panels, A/B preview, profile management, keyboard use, error states. Wireframes needed. |
| Handoff | ✅ | standard | Claude Code needs a clear module structure, build and packaging instructions, and a test strategy (DSP unit tests, naming tests). |
| Planning | ✅ | light | One developer, no deadline. An MVP → v1 milestone list with a packaging spike first is enough. |

```mermaid
flowchart LR
    B[Brief] --> R[Requirements<br/>standard]
    R --> A[Analysis<br/>standard]
    A --> U[Use cases<br/>light]
    U --> P[Process<br/>light]
    P --> D[Data<br/>light]
    D --> UI[UI<br/>thorough]
    UI --> H[Handoff<br/>standard]
    H --> PL[Planning<br/>light]
    style UI fill:#ffe9b3
    style A fill:#ffe9b3
```

## 9. Initial technology direction

This direction is opinionated and will be refined in Analysis.

| Area | Recommendation | Rationale |
|---|---|---|
| Language | **Python 3.12** | Mandated. 3.12 is well supported by every library below and by PyInstaller/Nuitka. |
| GUI | **PySide6 (Qt 6, LGPL)** | Modern native-looking widgets, good sliders, file dialogs and high-DPI support, and an official binding with a licence that suits bundling. Tkinter is smaller but looks dated and is weak for this kind of UI. |
| Audio I/O | **soundfile** (libsndfile, bundled in the wheel) | Reads and writes WAV/FLAC/OGG/**MP3** with no FFmpeg, keeping the exe self-contained. |
| Playback | **sounddevice** (PortAudio, bundled) | Simple low-latency playback from NumPy buffers, so A/B switching is straightforward. |
| DSP engine | **NumPy + SciPy**, with a small effect framework of our own | Every effect is a pure function `(audio, sr, params) → audio`. This is easy to test, gives full control (reverse echo needs custom logic anyway) and uses permissive licences. *Alternative:* Spotify's **pedalboard** provides high-quality effects quickly but is **GPLv3**. That is acceptable only if the app is released as open source under GPL (decision for Analysis). |
| Data store | **JSON files** in `%APPDATA%\AudioEffects\` (profiles, recent folders, settings) | There is no relational data. Human-readable, easy to share and version. No database needed. |
| Packaging | **PyInstaller `--onefile --windowed`** (Nuitka `--onefile` as a fallback) | Most mature route to a single exe from Python. Nuitka can give faster startup and fewer AV flags if R1/R2 bite. |
| Testing | **pytest** for DSP and naming logic, plus a smoke test of the built exe on a clean Windows VM | Covers G1, G4 and G6 cheaply. |
| Hosting / distribution | **GitHub Releases** (exe + checksum) | Free and matches where the repo already lives. No server needed. |

### High-level shape

```mermaid
flowchart TB
    subgraph EXE["AudioEffects.exe (single file)"]
        UI["UI layer<br/>PySide6"]
        CTRL["Controller<br/>chain state, debounce, A/B"]
        DSP["Effects engine<br/>NumPy/SciPy, effect registry"]
        IO["Audio I/O<br/>soundfile + sounddevice"]
        PROF["Profile store<br/>JSON"]
        UI <--> CTRL
        CTRL --> DSP
        CTRL <--> IO
        CTRL <--> PROF
    end
    FS[("User folder<br/>source + *_effect files")] <--> IO
    APPDATA[("%APPDATA%\\AudioEffects<br/>profiles/*.json")] <--> PROF
```

## 10. Assumptions

1. Windows 10/11 **x64** only. No ARM64 or 32-bit build.
2. A personal or hobby project with **no deadline and no budget**. Free/open-source dependencies only.
3. Distributed through **GitHub Releases**. The source will be public, though the licence is not yet chosen (MIT assumed unless pedalboard/GPL is adopted).
4. Supported input/output formats in v1: **WAV, FLAC, OGG, MP3**. Export uses the same format as the source.
5. One file is processed at a time. Batch processing is a v2 feature.
6. Export naming: `name_effect.ext`, then `name_effect_1.ext`, `name_effect_2.ext`, … if names are taken.
7. "Reverse echo" means the classic *reverse reverb/echo swell*: reverse the clip, apply echo/reverb, reverse back, so the echo builds up *before* each sound.
8. Profiles are saved per user in `%APPDATA%`. Built-in profiles ship read-only inside the exe.
9. Unsigned exe for v1. Users accept the SmartScreen warning.
10. English UI only. Light/dark theme follows Windows.

## 11. Open questions

1. **Naming pattern.** Confirm the counter format: `song_effect.mp3` → `song_effect_1.mp3` (assumed), or `song_effect1.mp3`, or always numbered (`song_effect_1.mp3` from the first export)?
2. **Formats.** Are WAV/FLAC/OGG/MP3 enough, or are **M4A/AAC** (e.g. phone recordings) needed? M4A means bundling FFmpeg: about +40–80 MB and LGPL obligations.
3. **Licence and pedalboard.** Are you happy for the app to be **GPL-licensed open source**? If so, pedalboard can supply studio-quality reverb, chorus, pitch shift and similar effects much faster. If not, effects are written in-house with NumPy/SciPy.
4. **Must-have effects.** Beyond echo and reverse echo, which effects from the catalogue in §4 are essential for v1, and are any missing?
5. **Preview.** Is a waveform display wanted (nice, adds UI work), or are transport controls with a seek bar enough?
6. **Export options.** Should there be an "export as WAV/MP3 instead" option, or always the same format as the source?
7. **Portable mode.** Should profiles live next to the exe (truly portable, e.g. on a USB stick) or in `%APPDATA%` (assumed)?
8. **Code signing.** Is buying a code-signing certificate later an option, to remove SmartScreen warnings?

---

## Portal data

```stages
{"stages": {"requirements": {"include": true, "depth": "standard", "reason": "Turn the feature list into testable functional and non-functional requirements: effect catalogue and parameter ranges, export naming rule, formats, performance and footprint targets."}, "analysis": {"include": true, "depth": "standard", "reason": "Main technical risks: GUI toolkit, DSP library vs custom (pedalboard GPL question), preview/render architecture for low latency, single-exe packaging and licence compliance."}, "usecases": {"include": true, "depth": "light", "reason": "A handful of straightforward single-user flows: browse, preview, tweak, export, manage profiles."}, "personas": {"include": false, "depth": "light", "reason": "One homogeneous home-user group already described in the brief. A separate persona stage adds no new information."}, "process": {"include": true, "depth": "light", "reason": "One end-to-end workflow plus export and unique-naming logic. A single diagram is enough."}, "data": {"include": true, "depth": "light", "reason": "Only persistent data is a versioned JSON schema for profiles and settings, plus the in-memory effect-chain model."}, "ui": {"include": true, "depth": "thorough", "reason": "The UI is the product: folder browser, effect chain panels with toggles and sliders, A/B preview, profile management, error states. Wireframes required."}, "handoff": {"include": true, "depth": "standard", "reason": "Claude Code needs module structure, effect plugin interface, build and packaging instructions and a test strategy."}, "planning": {"include": true, "depth": "light", "reason": "Single developer, no deadline. MVP-first milestone list with an early packaging spike is enough."}}, "summary": "A portable, single-exe Windows desktop utility in Python (PySide6 + NumPy/SciPy + soundfile/sounddevice, packaged with PyInstaller) for home users to browse a folder, apply and preview a toggleable chain of standard audio effects (echo, reverse echo, reverb, etc.), export non-destructively as name_effect[_n].ext, and save multi-effect profiles. Offline, no servers, no personal data. Main risks are single-exe packaging (size, startup, antivirus flags), preview latency and effect quality/licensing. Design effort concentrates on UI (thorough) and Analysis (standard). Personas are skipped and use cases, process, data and planning are kept light."}
```
