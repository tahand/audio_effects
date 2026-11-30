# 05: Process Models

Status: Approved 2026-11-30

| | |
|---|---|
| Project | **Audio Effects** (working title) |
| Document | 05: Process modelling |
| Date | 2026-11-30 |
| Inputs | [00-brief.md](00-brief.md), [02-architecture.md](02-architecture.md), [03-use-cases.md](03-use-cases.md) (all approved) |
| Depth | Light |

**Gaps from the skipped stages:** there are no user stories or approved FR IDs. Processes are traced to the **use cases (UC-xx)** and the **provisional FR IDs** in 03 §0 instead. Rules below cite those IDs, so a later Requirements or Stories pass can adopt them without renumbering.

There is no as-is process. Today users either install a full editor or upload to an online converter (brief §2), so only the to-be process is modelled.

---

## 1. Process index

| ID | Process | Use cases | FRs | Rules |
|---|---|---|---|---|
| P1 | Apply effects to a file (end to end) | UC-10, UC-01, UC-02, UC-03, UC-06, UC-05 | FR-01–06, FR-09–10, FR-15–16 | BR-01, BR-08–BR-13, BR-17–BR-20 |
| P2 | Export with unique naming | UC-04 | FR-07, FR-08, FR-16 | BR-01–BR-08 |
| SD-1 | Export (sequence) | UC-04 | FR-07, FR-08 | BR-02–BR-05 |
| SD-2 | Launch (sequence) | UC-10 | FR-13, FR-15 | BR-14, BR-16–BR-18 |
| — | Preview render (sequence) | UC-03 | FR-06 | BR-11. Already modelled in [02 §3.2](02-architecture.md#32-preview-flow-critical-path-for-g3), not repeated here. |
| ST-1/2/3 | Preview, export job, profile lifecycles | UC-03, UC-04, UC-05–08 | FR-06–12 | see each diagram |

---

## 2. P1: Apply effects to a file (to-be)

Swimlanes: **User**, **App**, and the **external systems** (file system, audio device). The loop at the bottom is the core value of the product: tweak, listen, repeat.

```mermaid
flowchart TB
    subgraph U["User"]
        u1(["Run AudioEffects.exe"])
        u2["Open folder"]
        u3["Select a file"]
        u4["Add / adjust / bypass effects<br/>or apply a profile"]
        u5["Play, seek, toggle A/B"]
        u6{"Sounds right?"}
        u7["Export (P2)"]
        u8{"Keep this chain<br/>as a profile?"}
        u9["Enter profile name"]
        u10(["Next file or quit"])
    end

    subgraph APP["Audio Effects app"]
        a1["Resolve data root, take lock,<br/>load settings and profiles (SD-2)"]
        a2["List supported files by name,<br/>fill in metadata in background"]
        a3{"Decodes OK?"}
        a4["Friendly error,<br/>previous file stays loaded"]
        a5["Draw waveform; render preview<br/>if chain has effects"]
        a6["Clamp values; debounced re-render:<br/>playhead window, then full clip"]
        a7["Validate name; save versioned JSON"]
    end

    subgraph EXT["External systems"]
        fs[("File system<br/>library folder, data root")]
        ad["Audio device"]
    end

    u1 --> a1
    a1 -.->|"read / migrate"| fs
    a1 --> u2 --> a2
    a2 -.->|"read metadata"| fs
    a2 --> u3 --> a3
    a3 -->|"no"| a4 --> u3
    a3 -->|"yes"| a5 --> u5
    u5 -.->|"playback"| ad
    u5 --> u6
    u6 -->|"no"| u4 --> a6 --> u5
    u6 -->|"yes"| u7 --> u8
    u8 -->|"yes"| u9 --> a7
    a7 -.->|"write"| fs
    a7 --> u10
    u8 -->|"no"| u10
    u10 -.->|"chain kept (BR-12)"| u3
```

**Exceptions in P1** (handled as in 03): an unreadable folder keeps the previous folder (UC-01 3c); a render failure keeps the last good buffer and marks the preview *Stale* (UC-03 4b, ST-1); losing the audio device stops playback and retries on the next Play (UC-02 3a).

---

## 3. P2: Export with unique naming

```mermaid
flowchart TB
    subgraph U["User"]
        e1(["Click Export<br/>(enabled only per BR-08)"])
        e2{"Accept name<br/>and format?"}
        e3["Choose format override<br/>WAV / FLAC / MP3"]
        e4(["Cancel"])
        e5(["Show in folder / carry on"])
    end

    subgraph S["App: ExportService"]
        s1["Propose name:<br/>base_effect.ext, else lowest free _n<br/>(BR-02, BR-03)"]
        s2["Render full chain + limiter<br/>from current snapshot, chunked (BR-07, BR-09)"]
        s3["Stream-encode to hidden temp file<br/>in the target folder"]
        s4{"Cancelled<br/>or failed?"}
        s5["Delete temp file (BR-05)"]
        s6["Commit: rename temp → target,<br/>never replace (BR-04)"]
        s7{"Target appeared<br/>meanwhile?"}
        s8["Take next free _n"]
        s9["Report success,<br/>add file to list"]
        s10["Show error; offer<br/>Choose another folder (OQ-1)"]
    end

    subgraph FS["File system"]
        f1[("temp file")]
        f2[("new export file")]
    end

    e1 --> s1 --> e2
    e2 -->|"change format"| e3 --> s1
    e2 -->|"no"| e4
    e2 -->|"yes"| s2 --> s3
    s3 -.-> f1
    s3 --> s4
    s4 -->|"cancelled"| s5 --> e4
    s4 -->|"failed: read-only, disk full,<br/>encode error"| s5
    s5 -.->|"after failure"| s10
    s4 -->|"no"| s6 --> s7
    s7 -->|"yes"| s8 --> s6
    s7 -->|"no"| s9 --> e5
    s6 -.-> f2
```

---

## 4. Sequence diagrams

### SD-1 Export (UC-04)

```mermaid
sequenceDiagram
    actor U as User
    participant UI as UI thread
    participant ES as ExportService
    participant N as domain.next_export_name()
    participant W as Render worker
    participant FS as File system

    U->>UI: Export
    UI->>ES: request(snapshot, source, format?)
    ES->>N: base, ext, existing names
    N-->>ES: song_effect_2.mp3
    ES-->>UI: proposed name
    U->>UI: Confirm
    UI->>ES: start
    ES->>FS: create .song_effect.aefx-tmp (hidden)
    ES->>W: render+encode (chunked, cancellable)
    loop each chunk
        W->>FS: append to temp
        W-->>UI: progress %
    end
    ES->>FS: rename temp → song_effect_2.mp3 (no replace)
    alt target already exists (race)
        FS-->>ES: FileExistsError
        ES->>N: next free name
        ES->>FS: rename temp → song_effect_3.mp3
    end
    FS-->>ES: ok
    ES-->>UI: success(path)
    UI-->>U: "Saved song_effect_2.mp3" + Show in folder
```

On Windows `os.rename` fails if the destination exists, which gives the create-only commit (ADR 0009) without a lock. The temp file lives in the target folder so the rename stays on the same volume.

### SD-2 Launch (UC-10)

```mermaid
sequenceDiagram
    actor U as User
    participant APP as AudioEffects.exe
    participant P as AppPaths
    participant L as Instance lock
    participant R as ProfileRepository
    participant FS as File system

    U->>APP: run
    APP->>P: resolve data root
    P->>FS: portable marker next to exe?
    alt marker present and writable
        P-->>APP: exe-dir\data
    else
        P-->>APP: %APPDATA%\AudioEffects
    end
    APP->>L: acquire(data root)
    alt held by another instance
        L-->>APP: busy
        APP->>APP: signal other window to front, exit
    end
    APP->>R: load built-ins (bundled) + user profiles
    R->>FS: read *.aefx.json
    opt older schema
        R->>FS: back up to profiles.bak\, migrate, rewrite
    end
    R-->>APP: profiles (corrupt ones skipped + notice)
    APP->>FS: last folder exists?
    APP-->>U: main window ready (≤ 5 s, G7)
```

---

## 5. State diagrams

### ST-1 Preview (processed buffer) — UC-02, UC-03

```mermaid
stateDiagram-v2
    [*] --> NoFile
    NoFile --> Bypassed: file loaded, chain empty
    NoFile --> RenderingWindow: file loaded, chain has effects
    Bypassed --> RenderingWindow: chain edited (debounce 150 ms)
    RenderingWindow --> RenderingFull: window ready, swapped in
    RenderingFull --> Current: full buffer + peaks ready
    Current --> RenderingWindow: chain edited
    RenderingWindow --> RenderingWindow: newer edit (old generation dropped)
    RenderingFull --> RenderingWindow: newer edit (abort)
    RenderingWindow --> Stale: render failed
    RenderingFull --> Stale: render failed
    Stale --> RenderingWindow: chain edited
    Current --> Bypassed: all effects removed or bypassed
```

A/B is disabled in *NoFile* and *Bypassed*.

### ST-2 Export job — UC-04

```mermaid
stateDiagram-v2
    [*] --> Proposed: Export clicked
    Proposed --> Proposed: format changed (rename)
    Proposed --> [*]: user cancels
    Proposed --> Rendering: confirmed
    Rendering --> Committing: temp complete
    Rendering --> Cancelled: user cancels
    Rendering --> Failed: write / encode error
    Committing --> Committing: name taken, next _n
    Committing --> Done: rename succeeded
    Committing --> Failed: rename error
    Cancelled --> [*]: temp deleted
    Failed --> [*]: temp deleted, error shown
    Done --> [*]
```

### ST-3 Profile — UC-05 to UC-08

```mermaid
stateDiagram-v2
    [*] --> BuiltIn: shipped in exe
    [*] --> Validating: import file
    [*] --> User: save current chain
    Validating --> Rejected: too large / bad schema
    Validating --> User: valid (migrated if older)
    Validating --> ReadOnly: newer schema version
    BuiltIn --> User: Duplicate (copy)
    User --> User: rename / overwrite on save
    User --> Deleted: delete (confirmed)
    Rejected --> [*]
    Deleted --> [*]
```

All three kinds (*BuiltIn*, *User*, *ReadOnly*) can be applied and exported to a file. Only *User* can be renamed, overwritten or deleted.

---

## 6. Business rules

| ID | Rule | Enforced in | Traces to |
|---|---|---|---|
| BR-01 | Source files are opened read-only and never modified, moved or deleted. | P1, P2 | G4, FR-07 |
| BR-02 | Export name is `<base>_effect.<ext>`; if taken, `<base>_effect_<n>.<ext>` with the **lowest free n ≥ 1**. A source already named `x_effect` becomes `x_effect_effect` (no special case). | P2, SD-1 | FR-07, ADR 0009 |
| BR-03 | Name checks are **case-insensitive** (Windows) and use the **output** extension, i.e. after any format override. | P2 | FR-07, FR-08 |
| BR-04 | The export is committed by a rename that never replaces. If the target appeared in the meantime, take the next free n and retry (bounded, e.g. 1 000 attempts, then fail). | P2, SD-1 | G4 |
| BR-05 | No partial output is ever visible under the final name. On cancel or failure the temp file is deleted. | P2, ST-2 | G4, G8 |
| BR-06 | Output format = source format unless overridden to WAV/FLAC/MP3. Sample rate and channel count match the source. MP3 bitrate = max(source, 192 kbps), capped at 320. | P2 | G5, FR-08 |
| BR-07 | A peak-safe limiter at −1 dBFS is the last stage of every render (preview and export), on by default. | P1, P2 | G5 |
| BR-08 | Export is enabled only when a file is loaded and at least one effect is enabled. | P2 | FR-07 (03 assumption 3) |
| BR-09 | Export renders from the current chain snapshot, never from the preview buffer. | P2 | G6 |
| BR-10 | A new effect is appended enabled with default values. All parameter values are clamped to the spec's range. | P1 | FR-05 |
| BR-11 | Preview edits are debounced (150 ms). Render results from an older generation are discarded. | P1, ST-1 | G3, FR-06 |
| BR-12 | The chain is kept when the user switches files. | P1 | 03 assumption 1 |
| BR-13 | Applying a profile **replaces** the chain, after confirmation if the chain has unsaved edits (pending 03 OQ2). Unknown effect IDs are skipped with a warning. | P1, ST-3 | FR-10 |
| BR-14 | Profile names are unique case-insensitively and may not reuse a built-in name. Built-ins are read-only. | ST-3 | FR-09, FR-11 |
| BR-15 | Imported profiles must be ≤ 1 MB, pass schema validation, use only allow-listed effect IDs and contain no file paths. Values are clamped. | ST-3 | FR-12, 02 §7 |
| BR-16 | Older-schema profiles are migrated after a backup to `profiles.bak\`. Newer-schema profiles load read-only with a warning. | SD-2, ST-3 | G6, FR-15 |
| BR-17 | Data root = folder next to the exe if a portable marker exists **and** it is writable; otherwise `%APPDATA%\AudioEffects` (with a notice if falling back). | SD-2 | FR-15 |
| BR-18 | One app instance per data root; a second launch focuses the first and exits. | SD-2 | 02 assumption 5 |
| BR-19 | The library lists only `.wav .flac .ogg .mp3`, non-recursively, and hides the app's own temp files (`*.aefx-tmp`). | P1 | FR-01 |
| BR-20 | Any I/O, decode or render error shows a friendly message and leaves the previous state intact; the app never crashes on bad input. | P1, P2 | G8, FR-16 |

---

## Assumptions

1. The export temp file is a hidden file named `.<target-stem>.aefx-tmp` in the target folder (needed for a same-volume atomic rename). Leftovers from a crash are deleted the next time that folder is opened.
2. The proposed name is recomputed when the user changes the format override, and again at commit time (BR-04), so the confirmed name can still change if another file appears meanwhile. The success message shows the final name.
3. The *Bypassed* preview state also covers a chain whose effects are all bypassed; A/B is then disabled.
4. The limiter (BR-07) applies to preview too, so what the user hears matches what is exported.
5. The retry limit of 1 000 in BR-04 is a safety stop, not an expected path.

## Open questions

1. **Read-only export folder (carried from 03 OQ1).** P2 shows *Choose another folder…* as the recommended handling. Please confirm (b), or say if a plain error is enough.
2. **Unsaved-chain prompt (carried from 03 OQ2).** BR-13 assumes a confirmation prompt. Confirm or drop.
3. **Carried from 02:** the must-have effect set with parameter ranges (OQ1) and the long-file limit (OQ2). Neither changes these process models, but both are needed before the UI stage.
