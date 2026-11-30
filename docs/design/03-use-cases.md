# 03: Use Cases

Status: Approved 2026-11-30

| | |
|---|---|
| Project | **Audio Effects** (working title) |
| Document | 03: Use case modelling |
| Date | 2026-11-30 |
| Inputs | [00-brief.md](00-brief.md) (approved), [02-architecture.md](02-architecture.md) (approved) |
| Depth | Light |

---

## 0. Gap from the skipped Requirements stage

There are no approved FR IDs. To make the traceability below possible, this document uses **provisional FR IDs derived directly from the brief's §4 scope and the decisions in 02 §0**. They add no new scope. If a Requirements pass is done later, it should adopt or renumber these.

| ID | Provisional functional requirement | Source |
|---|---|---|
| FR-01 | Open a folder and list its supported audio files (WAV/FLAC/OGG/MP3) with name, duration and format; non-recursive; optional name filter | Brief §4.1 |
| FR-02 | Load one file; play, pause, stop and seek; waveform with click-to-seek | Brief §4.2, 02 §0 |
| FR-03 | A/B toggle between original and processed at the same playback position | Brief §4.2 |
| FR-04 | Add, remove and reorder effects in an ordered chain | Brief §4.3 |
| FR-05 | Per-effect bypass toggle and parameters (slider + numeric entry) with defaults, clamped to range | Brief §4.3 |
| FR-06 | Re-render the preview automatically after any chain change | Brief §4.4, G3 |
| FR-07 | Export to the source folder as `<name>_effect.<ext>`, then `_1`, `_2`, …; never overwrite | Brief §4.5, G4, ADR 0009 |
| FR-08 | Optional export format override (WAV/FLAC/MP3); default same as source | 02 §0 |
| FR-09 | Save the current chain as a named user profile | Brief §4.6 |
| FR-10 | Apply a profile (built-in or user) to the current chain | Brief §4.6 |
| FR-11 | Rename and delete user profiles; built-ins are read-only | Brief §4.6 |
| FR-12 | Import and export profiles as files, with validation | Brief §4.6, 02 §7 |
| FR-13 | Ship built-in profiles (e.g. Cave, Radio voice, Ghostly whisper) | Brief §4.6 |
| FR-14 | Show licences and third-party notices | Brief §6, 02 §7 |
| FR-15 | Resolve the data root (`%APPDATA%` or portable) and migrate data on start | 02 §0, ADR 0006 |
| FR-16 | Show a friendly error for unsupported, corrupt or unreadable files; never crash | G8 |

---

## 1. Actors

| Actor | Type | Description |
|---|---|---|
| **User** | Primary, human | Home user or hobbyist creator (brief §3). It is the only human role at runtime, and there are no permission differences between users. |
| **File system** | Secondary, external system | Windows folders: source audio (read-only), exports (create-only), data root (profiles, settings). |
| **Audio device** | Secondary, external system | The default Windows output device, reached through PortAudio. |

The owner/developer, GitHub and SmartScreen take part only in build and distribution (02 §2). They have **no runtime use cases**, so they are excluded from this model. The release flow is already covered in 02 §9.

---

## 2. Use case diagram

```mermaid
flowchart LR
    U(["👤 User"])
    FS[("File system")]
    AD[("Audio device")]

    subgraph SYS["Audio Effects (desktop app)"]
        UC10(["UC-10 Launch app"])
        UC01(["UC-01 Open folder"])
        UC02(["UC-02 Load & preview file"])
        UC03(["UC-03 Edit effect chain"])
        UC04(["UC-04 Export processed file"])
        UC05(["UC-05 Save profile"])
        UC06(["UC-06 Apply profile"])
        UC07(["UC-07 Manage profiles"])
        UC08(["UC-08 Import / export profile file"])
        UC09(["UC-09 View licences"])
        RR(["Re-render preview"])
        UN(["Generate unique name"])
        FO(["Override export format"])
        VP(["Validate profile"])
    end

    U --- UC10 & UC01 & UC02 & UC03 & UC04 & UC05 & UC06 & UC07 & UC08 & UC09

    UC03 -.->|"«include»"| RR
    UC06 -.->|"«include»"| RR
    UC04 -.->|"«include»"| UN
    FO -.->|"«extend»"| UC04
    UC08 -.->|"«include»"| VP
    UC10 -.->|"«include»"| VP

    UC01 --- FS
    UC02 --- FS
    UC04 --- FS
    UC08 --- FS
    UC10 --- FS
    UC02 --- AD
```

---

## 3. Use case specifications

Common precondition for UC-01 to UC-09: the app is running (UC-10 has completed).

### UC-01 Open folder
- **Goal:** see the audio files in a folder. **Actor:** User. **FRs:** FR-01, FR-16.
- **Trigger:** the user clicks *Open folder*, or picks one from the recent folders.
- **Main flow:**
  1. The system shows a folder picker.
  2. The user selects a folder.
  3. The system lists the supported files immediately by name, then fills in duration and format in the background.
  4. The system remembers the folder in the recent folders.
- **Alternative:** 3a. The user types in the filter box, and the list narrows by name.
- **Exceptions:** 3b. The folder has no supported files: show an empty state ("No WAV, FLAC, OGG or MP3 files here"). 3c. The folder cannot be read: show an error and keep the previous folder. 3d. One file's metadata fails: mark that row "unreadable" and continue.
- **Postcondition:** the file list shows the folder's contents. No files are changed.

### UC-02 Load & preview file
- **Goal:** hear a file and compare original vs processed. **Actor:** User; Audio device. **FRs:** FR-02, FR-03, FR-16.
- **Precondition:** a folder is open (UC-01).
- **Trigger:** the user selects a file in the list.
- **Main flow:**
  1. The system decodes the file and draws the waveform.
  2. If the chain is not empty, the system renders the preview (see *Re-render preview*).
  3. The user plays, pauses, stops or seeks (transport, or click on the waveform).
  4. The user toggles A/B, and playback switches between the original and processed audio without changing position.
- **Alternatives:** 2a. The chain is empty, so A and B sound identical and A/B is disabled. 1a. The file is longer than the soft limit (02 OQ2), so a warning is shown and loading continues.
- **Exceptions:** 1b. Decode fails or the format is unsupported: show a friendly error, and the previous file stays loaded. 3a. The audio device is unavailable or lost: stop playback, show "No audio output", and retry on the next Play.
- **Postcondition:** the file is loaded as the source (read-only). The current chain is **kept** across file changes.

### UC-03 Edit effect chain
- **Goal:** shape the sound. **Actor:** User. **FRs:** FR-04, FR-05, FR-06.
- **Precondition:** none (a chain can be edited before a file is loaded).
- **Main flow:**
  1. The user adds an effect from the catalogue. It is appended with default parameters and enabled.
  2. The user adjusts parameters by slider or numeric entry. Values are clamped to range.
  3. The user toggles bypass, reorders or removes effects as needed.
  4. After each change, the system includes **Re-render preview**: debounced, the window around the playhead first and then the full clip (02 §3.2). The waveform overlay updates.
- **Alternatives:** 2a. The user resets a parameter to its default. 4a. No file is loaded, so the change is kept and nothing is rendered.
- **Exceptions:** 4b. The render fails, for example out of memory: show an error, keep the last good processed buffer, and mark the preview "stale".
- **Postcondition:** the chain reflects the edits, and the processed buffer matches the latest chain.

### UC-04 Export processed file
- **Goal:** save the result without touching the original. **Actor:** User; File system. **FRs:** FR-07, FR-08, FR-16.
- **Precondition:** a file is loaded and the chain has at least one enabled effect.
- **Trigger:** the user clicks *Export*.
- **Main flow:**
  1. The system includes **Generate unique name** (`<name>_effect.<ext>`, or the lowest free `_n`) and shows it.
  2. The user confirms.
  3. The system renders the full chain plus the safety limiter, streams it to a temporary file, and creates the target atomically only if it does not already exist (ADR 0009). Progress is shown and can be cancelled.
  4. The system reports success with *Show in folder*, and the new file appears in the list.
- **Alternatives:** 1a. **«extend» Override export format:** the user picks WAV, FLAC or MP3, and the name's extension changes to match. 3a. The name was taken between steps 1 and 3: the system takes the next free number automatically. 3b. The user cancels: the temp file is deleted and nothing is created.
- **Exceptions:** 3c. The folder is read-only or the disk is full: show an error, delete the temp file, and leave the source untouched (see Open question 1). 3d. Encoding fails: same handling as 3c.
- **Postcondition:** exactly one new file exists. The source and all other existing files are unchanged (G4).

### UC-05 Save profile
- **Goal:** reuse a chain later. **Actor:** User. **FRs:** FR-09.
- **Precondition:** the chain has at least one effect.
- **Main flow:**
  1. The user clicks *Save as profile*.
  2. The user enters a name.
  3. The system saves the chain (order, bypass and parameters) as versioned JSON in the data root.
  4. The profile appears in the list.
- **Alternative:** 2a. The name already exists as a user profile: the system asks whether to overwrite or rename.
- **Exceptions:** 2b. The name is empty, or it clashes with a built-in profile: the system asks for another name. 3a. The write fails: show an error, and nothing is saved.
- **Postcondition:** the profile is stored. Saving and loading it gives an identical render (G6).

### UC-06 Apply profile
- **Goal:** get a known sound in one click. **Actor:** User. **FRs:** FR-10, FR-13, FR-06.
- **Main flow:**
  1. The user selects a built-in or user profile and clicks *Apply*.
  2. The system replaces the current chain with the profile's chain.
  3. The system includes **Re-render preview**.
- **Alternative:** 2a. The current chain has unsaved edits: the system asks for confirmation before replacing it.
- **Exception:** 2b. The profile references an unknown effect, or its values are invalid: skip or clamp them, warn the user, and apply the rest.
- **Postcondition:** the chain equals the profile.

### UC-07 Manage profiles
- **Goal:** keep the profile list tidy. **Actor:** User. **FRs:** FR-11.
- **Main flow:**
  1. The user selects a user profile.
  2. The user chooses *Rename* or *Delete*. Delete asks for confirmation.
  3. The system updates the file in the data root and refreshes the list.
- **Exceptions:** 2a. A built-in profile is selected: Rename and Delete are disabled (the user can *Duplicate* it instead). 3a. The file operation fails: show an error.
- **Postcondition:** the profile list reflects the change.

### UC-08 Import / export profile file
- **Goal:** share profiles. **Actor:** User; File system. **FRs:** FR-12.
- **Main flow (import):**
  1. The user chooses *Import* and picks a `.aefx.json` file.
  2. The system includes **Validate profile**: size ≤ 1 MB, schema check, allow-listed effect IDs, clamped values.
  3. The system copies the profile into the data root and lists it.
- **Main flow (export):**
  1. The user selects a profile and chooses *Export*.
  2. The user picks a location.
  3. The system writes the file.
- **Alternatives:** 2a. The imported name clashes with an existing profile: the system asks to rename or replace (replace is never allowed for built-ins). 2b. The profile uses an older schema version: it is migrated on import.
- **Exceptions:** 2c. The file is invalid or too large: reject it with a reason, and nothing is imported. 2d. The file comes from a newer schema version: import it read-only with a warning (02 §9).
- **Postcondition:** the profile is available, or the file was written.

### UC-09 View licences
- **Goal:** see the licence and third-party notices. **Actor:** User. **FRs:** FR-14.
- **Main flow:**
  1. The user opens *About → Licences*.
  2. The system shows the GPLv3 licence, the version, the source link and the third-party notices.
- **Postcondition:** none.

### UC-10 Launch app
- **Goal:** start ready to work. **Actor:** User; File system. **FRs:** FR-15, FR-13.
- **Main flow:**
  1. The user runs `AudioEffects.exe`.
  2. The system resolves the data root: portable if a marker exists next to the exe, otherwise `%APPDATA%`.
  3. The system acquires the single-instance lock.
  4. The system loads settings and profiles (built-ins from the exe, user profiles from disk, migrating them if needed with a backup).
  5. The system opens the last folder, if it still exists.
- **Alternatives:** 2a. Portable mode, but the folder is not writable: fall back to `%APPDATA%` with a notice. 5a. The last folder is missing: open with an empty library.
- **Exceptions:** 3a. Another instance already holds the lock: bring that window to the front and exit. 4a. A profile is corrupt: skip it, log it, and show a non-blocking notice.
- **Postcondition:** the main window is usable (target ≤ 5 s, G7).

---

## 4. Traceability

| Use case | FRs satisfied | Brief goals |
|---|---|---|
| UC-01 Open folder | FR-01, FR-16 | G2, G8 |
| UC-02 Load & preview | FR-02, FR-03, FR-16 | G2, G3, G8 |
| UC-03 Edit effect chain | FR-04, FR-05, FR-06 | G2, G3 |
| UC-04 Export | FR-07, FR-08, FR-16 | G2, G4, G5 |
| UC-05 Save profile | FR-09 | G6 |
| UC-06 Apply profile | FR-10, FR-13, FR-06 | G6 |
| UC-07 Manage profiles | FR-11 | — |
| UC-08 Import/export profile | FR-12 | G6 |
| UC-09 View licences | FR-14 | — (compliance) |
| UC-10 Launch app | FR-15, FR-13 | G1, G7 |

**Coverage check:** every provisional FR (FR-01 to FR-16) is covered by at least one use case.

**Not covered by any use case (by design):** these are non-functional goals, verified by tests and spikes rather than user flows (02 §5.9, §10):
- **G1** zero-install exe: a packaging property (S0, clean-VM check).
- **G5** output quality and sample rate: a DSP property (DSP tests). UC-04 only invokes it.
- **G7** size and start time: a packaging property (S0).
- **Effect catalogue, parameter ranges and defaults:** still unspecified (02 OQ1). UC-03 depends on them but cannot define them.

---

## Assumptions

1. The chain is **kept when the user switches files**, so one chain can be applied to several files in turn. This is the closest v1 gets to batch processing.
2. Applying a profile **replaces** the current chain. It does not append to it.
3. Export is enabled only when at least one effect is enabled. Exporting an empty chain would only duplicate the file.
4. Export always renders the full chain from the current snapshot. It does not reuse the preview buffer.
5. Profile names are unique, case-insensitively. User profiles cannot reuse built-in names.
6. There is no undo/redo in v1, beyond confirmation prompts on destructive profile actions and on replacing an edited chain.
7. Opening a file from the command line or "Open with" is **not modelled** (02 OQ4 is still open). If it is approved, it becomes an alternative entry point to UC-02.

## Open questions

1. **Read-only source folder on export (UC-04, 3c).** The brief requires saving to the same folder. When that folder is not writable (for example a protected location or a read-only USB stick), should the app (a) only show an error, or (b) offer *Choose another folder…*? **Recommendation: (b).** It is cheap, and the never-overwrite guarantee still applies.
2. **Unsaved-chain prompt (UC-06, 2a).** Is a confirmation prompt wanted, or is plain replacement acceptable? Plain replacement is simpler, but one click can then lose a carefully tuned chain.
3. **Carried over from 02:** the must-have effect set and parameter ranges (OQ1) and the long-file limit (OQ2). UC-02 and UC-03 depend on both.
