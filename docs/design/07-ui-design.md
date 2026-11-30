# 07: User Interface Design

Status: Approved 2026-11-30

| | |
|---|---|
| Project | **Audio Effects** (working title) |
| Document | 07: User interface design |
| Date | 2026-11-30 |
| Inputs | [00-brief.md](00-brief.md), [02-architecture.md](02-architecture.md), [03-use-cases.md](03-use-cases.md), [05-process-models.md](05-process-models.md), [06-data-model.md](06-data-model.md) (all approved), plus the user's answers to the UI questions (2026-11-30) |
| Depth | Thorough |
| Wireframes | [`docs/design/ui/`](ui/): 11 static HTML files (§5) |

---

## 0. Decisions confirmed in this stage

| Topic | Decision | Effect on earlier documents |
|---|---|---|
| Branding | None. A neutral palette with **one accent colour**, in light and dark variants (the theme follows Windows, brief assumption 10). | — |
| Target devices | Laptop and desktop with **mouse and keyboard**. Minimum window **960×600 logical px**. Touch works but is not optimised. | — |
| Main layout | **Single window.** File list on the left; waveform, transport and effect chain on the right. Profiles live in a **dropdown menu above the chain**, not in a panel. | 02 §3.1 listed a `ProfilesPanel`. It becomes a `ProfileMenu` (a tool button with a menu) plus a *Manage profiles* dialog. This is a naming change only. |
| Effect catalogue | Defined in **Appendix A** of this document, with each effect tagged **MVP** or **v1.0**. | Closes 02 OQ1 and 06 OQ2 once you approve it. |
| Chain display | A **vertical stack of collapsible cards**. Several can be open at once. A drag handle reorders them. | — |
| Apply over an edited chain | **Replace immediately, then show an "Undo" notification.** | **Changes approved BR-13 and UC-06 2a** (they specified a confirmation prompt) and **03 assumption 6** ("no undo in v1"). See §6.9. Please confirm that I should record this as an amendment for Handoff. |
| Read-only export folder | Show an error and offer **Choose another folder…** | Closes 03 OQ1 and 05 OQ1. P2 already shows this path. |
| Long files | A **non-blocking warning banner above 15 min**. Processing continues. **Hard limit 30 min**: longer files are refused with a friendly message. | Closes 02 OQ2. G8 stays at 30 min. |
| Unknown effect IDs (06 OQ1) | 06's recommendation is adopted as an assumption: keep unknown entries in the file, show them as a flagged card, skip them when rendering, and **import with a warning rather than reject**. | Clarifies BR-15 for Handoff. |
| Limiter (06 OQ3) | Kept as a **global setting** (06 assumption 3), shown in Settings and as a hint in the export bar when it is off. | — |

### Small refinements to approved flows (no new scope)

| # | Refinement | Why | Approved doc affected |
|---|---|---|---|
| R1 | **Export without a confirmation dialog.** The export bar always shows the proposed name and format, so clicking **Export** is the confirmation (UC-04 step 2). | It saves a click and a modal; G2 needs ≤ 6 clicks (§3.3). | UC-04 step 2 and SD-1 "Confirm" are still satisfied, just inline. |
| R2 | **Overwriting a same-named user profile** is handled by an inline warning in the Save dialog, with the button changing to **Replace**, instead of a second dialog. | One dialog instead of two. Same outcome. | UC-05 2a |
| R3 | **Quick-start chips**: when the chain is empty, the built-in profiles are offered as one-click buttons in the empty chain area. | G2 (≤ 6 clicks). They duplicate an existing action (UC-06). | — |
| R4 | **Drag and drop**: dropping a folder or a supported file on the window opens it (a file opens its folder and selects the file). | Saves the folder-picker clicks. It is the in-window equivalent of 02 OQ4 ("Open with"), which stays open. | UC-01 alternative entry |
| R5 | **Remove effect** also offers **Undo** through the same mechanism as R-apply. | Consistent behaviour, and removal is the other one-click destructive chain edit. | 03 assumption 6 (with the decision above) |

### Gaps from the skipped stages

- **Personas & user stories were skipped.** There are no story IDs, so screens are mapped to **use cases (UC-xx)** and the **provisional FR IDs** from 03 §0 instead (§2.3 and §13). The brief's §3 user description is the design target: a non-technical home user first, and a hobbyist creator second. The design treats "obvious to the home user" as the tie-breaker.
- **Requirements engineering was skipped.** There are no numbered usability or accessibility NFRs. This document sets the UI targets itself: WCAG 2.2 AA for contrast, focus, target size and keyboard use (§10), and the breakpoints (§11). These should be treated as provisional NFRs at Handoff.
- **No usability-test protocol exists** for G2's "hallway test with 3 people". §3.3 gives the scripted task and the click budget so that the test can be run on the MVP.

---

## 1. Design principles

1. **One screen, one loop.** Everything needed for *open → pick → tweak → listen → export* is visible in one window. Dialogs are used only for naming, settings, managing profiles and blocking errors.
2. **Hearing beats reading.** Preview is always one key away (Space / Ctrl+Space). A/B is a single, large toggle. The waveform shows what changed.
3. **Safe by construction.** Nothing in the UI can overwrite a source file. The export name is visible *before* you click. Destructive chain edits can be undone. Profile deletions are confirmed.
4. **Sensible defaults, progressive detail.** New effect cards open with defaults that already sound like the effect. Collapsed cards show a one-line summary. Advanced options (limiter, logging) are in Settings.
5. **Always say what's happening.** Every background activity (scanning, decoding, rendering, exporting) has a visible and announced state, and every disabled control explains why in a tooltip.
6. **Native and calm.** Qt Fusion style with our tokens, the Segoe UI system font, no custom chrome, greyscale plus one accent colour, and minimal motion.

---

## 2. Information architecture

### 2.1 Content and object model (what the user sees and manipulates)

```mermaid
flowchart LR
    F["Folder<br/>(library)"] -->|contains| AF["Audio file<br/>name · length · format"]
    AF -->|"selected = loaded"| SRC["Source<br/>(read-only)"]
    SRC --> WF["Waveform<br/>original + processed"]
    CH["Effect chain<br/>(ordered cards)"] -->|"renders"| WF
    CH --> EC["Effect card<br/>on/off · parameters"]
    CAT["Effect catalogue<br/>(Add effect menu)"] -->|"adds"| EC
    PR["Profile<br/>built-in / mine / read-only"] -->|"apply replaces"| CH
    CH -->|"save as"| PR
    CH -->|"export"| OUT["New file<br/>name_effect[_n].ext"]
    SRC --> OUT
```

### 2.2 Sitemap

The app has one main window. Everything else is a menu, a popup or a modal dialog that returns to it.

```mermaid
flowchart TB
    MW["S1 Main window"]

    subgraph TB["Toolbar"]
        OF["Open folder ▾<br/>(split button)"]
        RF["Recent folders menu<br/>+ Clear recent folders"]
        AM["App menu ≡"]
    end

    subgraph LIB["Library pane"]
        FLT["Filter box"]
        FL["File list (table)"]
    end

    subgraph WS["Workspace"]
        FH["File header"]
        WV["Waveform"]
        TR["Transport + A/B + preview status"]
        CT["Chain toolbar"]
        PM["M2 Profile menu ▾"]
        AE["M1 Add effect menu"]
        CS["Effect card stack"]
        EB["Export bar"]
    end

    MW --> TB & LIB & WS
    OF --> FP["System folder picker"]
    OF --> RF
    AM --> SET["D5 Settings"]
    AM --> KS["D7 Keyboard shortcuts"]
    AM --> AB["D6 About & licences"]
    CT --> PM & AE
    PM --> SP["D2 Save profile"]
    PM --> MP["D3 Manage profiles"]
    PM --> IMP["System open-file dialog<br/>(import .aefx.json)"]
    MP --> RN["Inline rename"]
    MP --> DC["D4 Confirm delete"]
    MP --> EXF["System save-file dialog<br/>(export profile)"]
    EB --> ERR["D1 Export error<br/>(+ Choose another folder…)"]
    ERR --> FP2["System folder picker"]
    MW --> T["Notifications (toasts)<br/>and banners"]
```

### 2.3 Screen inventory

There are no user stories (skipped stage), so screens are mapped to use cases and the provisional FRs.

| ID | Screen / surface | Type | Use cases | FRs | Wireframe |
|---|---|---|---|---|---|
| S1 | Main window: first run / no folder | Window state | UC-10, UC-01 | FR-01, FR-15 | [01](ui/01-main-first-run.html) |
| S1 | Main window: editing | Window state | UC-01, UC-02, UC-03, UC-04, UC-06 | FR-01–08, FR-10 | [02](ui/02-main-editing.html) |
| M1 | Add effect menu | Popup menu with search | UC-03 | FR-04 | [03](ui/03-menus.html) |
| M2 | Profile menu | Dropdown menu | UC-05, UC-06, UC-08 | FR-09, FR-10, FR-12, FR-13 | [03](ui/03-menus.html) |
| M3 | Effect card overflow menu, Open folder ▾ menu, App menu ≡ | Menus | UC-01, UC-03, UC-09 | FR-01, FR-04, FR-14 | [03](ui/03-menus.html) |
| — | Export bar states (ready, disabled, running, done) | Region states | UC-04 | FR-07, FR-08 | [04](ui/04-export.html) |
| D1 | Export error dialog | Modal | UC-04 3c/3d | FR-16 | [04](ui/04-export.html) |
| D2 | Save profile | Modal | UC-05 | FR-09 | [05](ui/05-save-profile.html) |
| D3 | Manage profiles | Modal | UC-07, UC-08 | FR-11, FR-12 | [06](ui/06-manage-profiles.html) |
| D4 | Confirm delete profile | Modal (small) | UC-07 | FR-11 | [06](ui/06-manage-profiles.html) |
| — | Empty, loading and error states | Region states | all | FR-16 | [07](ui/07-states.html) |
| D5 | Settings | Modal | UC-10 (data root), — | FR-15 | [08](ui/08-settings.html) |
| D6 | About & licences | Modal (tabs) | UC-09 | FR-14 | [09](ui/09-about.html) |
| D7 | Keyboard shortcuts | Modal | — (accessibility) | — | [10](ui/10-shortcuts.html) |
| S1c | Main window, compact (960×600) | Responsive state | all | — | [11](ui/11-compact.html) |

---

## 3. Navigation flow

### 3.1 Screen-to-screen flow

```mermaid
flowchart LR
    start(["Launch<br/>UC-10"]) --> lock{"Other instance<br/>running?"}
    lock -->|yes| focus(["Focus the other window, exit"])
    lock -->|no| last{"Last folder<br/>exists?"}
    last -->|no| S1a["S1 first-run state<br/>(wireframe 01)"]
    last -->|yes| S1b["S1 editing state<br/>(wireframe 02)"]

    S1a -->|"Open folder / drop folder<br/>/ recent"| FP["Folder picker"] --> S1b
    S1b -->|"select file"| S1b
    S1b -->|"Add effect"| M1["M1 Add effect menu"] -->|"pick"| S1b
    S1b -->|"Profile ▾"| M2["M2 Profile menu"]
    M2 -->|"apply profile"| S1b
    M2 -->|"Save current chain…"| D2["D2 Save profile"] -->|"Save / Cancel"| S1b
    M2 -->|"Manage profiles…"| D3["D3 Manage profiles"]
    M2 -->|"Import…"| OPEN["Open-file dialog"] --> S1b
    D3 -->|"Delete"| D4["D4 Confirm delete"] --> D3
    D3 -->|"Export…"| SAVE["Save-file dialog"] --> D3
    D3 -->|"Close / Apply"| S1b
    S1b -->|"Export"| RUN["Export running<br/>(inline progress)"]
    RUN -->|"success"| S1b
    RUN -->|"error"| D1["D1 Export error"]
    D1 -->|"Choose another folder…"| FP2["Folder picker"] --> RUN
    D1 -->|"Close"| S1b
    S1b -->|"≡ Settings"| D5["D5 Settings"] --> S1b
    S1b -->|"≡ About"| D6["D6 About & licences"] --> S1b
    S1b -->|"F1 / ≡ Shortcuts"| D7["D7 Shortcuts"] --> S1b
```

All dialogs are **application-modal**, close with **Esc**, and return focus to the control that opened them.

### 3.2 Main window states

```mermaid
stateDiagram-v2
    [*] --> NoFolder
    NoFolder --> FolderOpen: folder opened
    FolderOpen --> FileLoaded: file decoded
    FileLoaded --> FileLoaded: other file selected (chain kept, BR-12)
    FileLoaded --> Exporting: Export
    Exporting --> FileLoaded: done / cancelled / failed
    FolderOpen --> NoFolder: folder becomes unreadable
    FileLoaded --> FolderOpen: loaded file deleted externally

    state FileLoaded {
        [*] --> Bypassed
        Bypassed --> Rendering: chain has an enabled effect
        Rendering --> Current
        Current --> Rendering: chain edited
        Rendering --> Stale: render failed
        Stale --> Rendering: retry / edit
        Current --> Bypassed: no enabled effects
    }
```

The inner states are ST-1 from 05 §5. They drive the **preview status chip** and the A/B and Export enablement (§6.3, §6.7). **The chain can be edited in every state**, including *NoFolder* (UC-03 4a).

### 3.3 Fast path for G2 (≤ 6 clicks, ≤ 60 s)

The scripted hallway-test task: *"Open the Samples folder, make `voice.mp3` sound like it's in a cave, and save it."*

```mermaid
flowchart LR
    c1["① Open folder"] --> c2["② Select folder<br/>(picker)"] --> c3["③ Select Folder<br/>(picker OK)"] --> c4["④ voice.mp3<br/>in list"] --> c5["⑤ 'Cave' quick-start chip<br/>(or Profile ▾ → Cave = 2)"] --> c6["⑥ Export"]
```

That is 6 clicks with the quick-start chip (R3), or 7 through the profile menu. Dropping the folder onto the window (R4) removes clicks ②–③, and a remembered last folder removes ①–③. **Pass criterion:** 3 out of 3 first-time users complete the task in ≤ 60 s without help.

### 3.4 Keyboard focus order (Tab cycle in the main window)

```mermaid
flowchart LR
    t1["Toolbar<br/>Open folder ▾ · App menu"] --> t2["Filter box"] --> t3["File list"] --> t4["Waveform<br/>(seek slider)"] --> t5["Transport<br/>Play · Stop · A/B"] --> t6["Chain toolbar<br/>Profile ▾ · Save · Add effect"] --> t7["Effect cards<br/>(header, then controls, in order)"] --> t8["Export bar<br/>Format ▾ · Export"] --> t1
```

F6 / Shift+F6 jumps between the four **regions** (toolbar, library, workspace, export bar), following the Windows convention. This lets keyboard users skip long card stacks.

---

## 4. Main window layout specification

### 4.1 Regions (at the default 1280×720 logical size)

```
┌ Title bar: "voice.mp3 — Audio Effects" ──────────────────────────────────────────────┐
│ Toolbar: [Open folder ▾]  D:\Samples\Podcast (elided middle)            [⌨] [≡]     │
├──────────────────────┬────────────────────────────────────────────────────────────────┤
│ Library (300 px,     │ File header: voice.mp3 · 3:12 · MP3 192 kbps · 44.1 kHz stereo │
│ resizable 220–480)   │ Waveform (140 px)                                              │
│ [Filter…        ]    │ Transport: [▶] [■] 0:42 / 3:12  [Original|Processed]  ●status  │
│ Name   Length Format │ Chain toolbar: Effect chain  [Profile: Cave • modified ▾]      │
│ …file rows…          │                [Save as profile…] [+ Add effect]               │
│                      │ Card stack (scrolls)                                           │
│                      ├────────────────────────────────────────────────────────────────┤
│                      │ Export bar: Saves as voice_effect.mp3 [Format ▾]  [Export]     │
├──────────────────────┴────────────────────────────────────────────────────────────────┤
│ Status bar: 12 audio files · Limiter on · Portable mode                              │
└───────────────────────────────────────────────────────────────────────────────────────┘
```

| Region | Qt implementation hint | Size rules | Content |
|---|---|---|---|
| Toolbar | `QToolBar`, not movable | 44 px high | *Open folder* split button (`QToolButton` with `MenuButtonPopup`), current folder path (elided in the middle, full path as tooltip, selectable text), *Keyboard shortcuts* icon, *App menu* ≡ (Settings, Keyboard shortcuts, About & licences, Quit) |
| Library pane | `QSplitter` left side; `QTableView` + `QSortFilterProxyModel` | 300 px default, 220–480, remembered in `window_geometry`; collapsible below 1100 px (§11) | Filter box, a 3-column table (Name, Length, Format), and an empty/scan state overlay |
| File header | `QLabel`s | 1 line | File name (bold), length, format and bitrate, sample rate, channels; long-file banner below it when relevant |
| Waveform | Custom `QWidget` (QPainter) with an accessible slider role | 140 px (96 px when the window height is < 700) | Time ruler, original (grey fill), processed (accent outline), playhead, hover time tooltip |
| Transport | `QToolButton`s + `QLabel` + segmented `QButtonGroup` | 40 px | Play/Pause, Stop, position / length (tabular numerals), **A/B segmented control** (*Original* / *Processed*), **preview status chip** |
| Chain toolbar | `QHBoxLayout` | 40 px | "Effect chain" heading with a count ("4 effects"), **Profile ▾**, *Save as profile…*, **+ Add effect** |
| Card stack | `QScrollArea` with a `QVBoxLayout` of `EffectCard` widgets | Fills the remaining height; scrolls | Cards (§6.4), or the empty state with quick-start chips |
| Export bar | Bottom of the workspace, always visible | 52 px | "Saves as **voice_effect.mp3** in D:\Samples\Podcast", Format ▾, limiter-off hint, **Export** (primary) / progress + Cancel |
| Status bar | `QStatusBar` | 24 px | File count and scan progress, limiter state, portable-mode indicator, transient messages |
| Notifications | Overlay anchored to the bottom right of the workspace, above the export bar | 360 px wide, up to 3 stacked | Toasts (§8.5) |

### 4.2 Menus

| Menu | Items |
|---|---|
| **Open folder ▾** | Up to 10 recent folders (path elided in the middle; a missing folder is shown disabled with "(not found)"), separator, *Clear recent folders* |
| **App menu ≡** | Settings… (Ctrl+,), Keyboard shortcuts (F1), About & licences, separator, Quit (Ctrl+Q) |
| **Profile ▾** (M2) | Section "Built-in" (Cave, Radio voice, Ghostly whisper, Chipmunk), section "My profiles" (alphabetical; read-only ones marked "🔒 read-only", unknown-effect ones marked "⚠"), separator, *Save current chain as profile…* (Ctrl+Shift+S), *Import profile…*, *Manage profiles…*. When there are no user profiles: "No saved profiles yet" (disabled). The current profile is shown with a check mark. |
| **Add effect** (M1) | A search field ("Search effects") at the top, then categories as section headers: Time-based, Modulation, Tone & filter, Dynamics & level, Character, Whole-clip. Each item shows the name, a one-line description, and a "whole clip" badge where relevant. Typing filters the list; Enter adds the highlighted effect. |
| **Card overflow ⋯** (M3) | Move up (Alt+↑), Move down (Alt+↓), Duplicate, Reset to defaults, separator, Remove (Delete) |
| **File list context menu** | Load, Show in folder, Copy path, separator, Refresh list (F5) |
| **Slider/number context menu** | Reset to default (value shown), Copy value |

---

## 5. Wireframes

All wireframes are self-contained static HTML files: an inline `<style>` block only, no JavaScript, no external assets. They are greyscale and low-fidelity. In every file, **interactive elements have a solid dark outline** (buttons, fields, sliders, switches, menus), static text has none, and **numbered black markers ①** refer to the annotations listed under each wireframe. Sample content is realistic (a podcast samples folder).

| # | File | What it shows |
|---|---|---|
| 01 | [`ui/01-main-first-run.html`](ui/01-main-first-run.html) | The main window on first launch: no folder, a library empty state with *Open folder* and the drop hint, a workspace "No file loaded" state, and an empty chain with **quick-start profile chips**. Also shows the disabled Export with its reason. |
| 02 | [`ui/02-main-editing.html`](ui/02-main-editing.html) | **The key screen.** A folder open with 12 files (one unreadable row, one exported file), `voice.mp3` loaded, a waveform with the processed overlay and playhead, transport with A/B on *Processed*, the status chip "Preview up to date", Profile "Cave • modified", four cards (Reverb expanded, Echo expanded, Low-pass collapsed with a summary, High-pass bypassed), the export bar with the proposed name, and the status bar. |
| 03 | [`ui/03-menus.html`](ui/03-menus.html) | The **Add effect** menu (search + categories + whole-clip badges), the **Profile** menu (built-in, mine, read-only, unknown-effect markers, actions), the card overflow menu, the *Open folder ▾* recent list, and the App menu. |
| 04 | [`ui/04-export.html`](ui/04-export.html) | The export bar in its five states (disabled with reason, ready, ready with format override and limiter-off hint, running with progress and Cancel, done) plus the success toast, and the **D1 Export error** dialog for a read-only folder with *Choose another folder…*, and the disk-full variant. |
| 05 | [`ui/05-save-profile.html`](ui/05-save-profile.html) | **D2 Save profile** in three states: default, a validation error (name clashes with a built-in), and the replace warning for an existing user profile (button reads *Replace*). |
| 06 | [`ui/06-manage-profiles.html`](ui/06-manage-profiles.html) | **D3 Manage profiles**: a list with built-in, user, read-only and unknown-effect profiles, a details pane showing the chain summary, and actions (Apply, Duplicate, Rename (inline), Delete, Export…, Import…), with the built-in row showing disabled Rename/Delete. Also **D4 Confirm delete**. |
| 07 | [`ui/07-states.html`](ui/07-states.html) | A gallery of **empty, loading and error states** for each region: library (scanning, empty folder, no filter match, unreadable folder), workspace (decoding, decode failed, long-file banner, over the hard limit), preview chip (all five states), chain (unknown effect card, 32-effect limit), audio device lost, and the toast types (info, success, warning with action, error). |
| 08 | [`ui/08-settings.html`](ui/08-settings.html) | **D5 Settings**: the safety limiter, single-key shortcuts, data folder (mode, path, Open data folder), privacy (Clear recent folders), and diagnostics (detailed logging, Open logs folder). |
| 09 | [`ui/09-about.html`](ui/09-about.html) | **D6 About & licences**: tabs About / Licence (GPLv3) / Third-party notices, with the version, source link and a copy-version button. |
| 10 | [`ui/10-shortcuts.html`](ui/10-shortcuts.html) | **D7 Keyboard shortcuts**: a full reference grouped by area. |
| 11 | [`ui/11-compact.html`](ui/11-compact.html) | The main window at the **minimum 960×600**: the library collapsed to a rail with a *Files* toggle, the waveform at 96 px, collapsed cards, and the export bar still visible. Also shows the library as an overlay drawer. |

---

## 6. Interaction specification

### 6.1 Library (UC-01)

| Behaviour | Specification |
|---|---|
| Open | *Open folder* shows the system folder picker (`QFileDialog.getExistingDirectory`), starting at the current folder or else the user's Music folder. Dropping a folder or a supported file on the window does the same (R4). Unsupported dropped files show the toast "That file type isn't supported. Use WAV, FLAC, OGG or MP3." |
| Listing | File names appear **immediately**. Length and Format fill in progressively from the background scanner ("…" placeholder, §8.2). The default sort is by name (natural sort: `take2` before `take10`). Clicking a column header sorts by it. |
| Filter | Case-insensitive substring match on the name, applied as the user types (no debounce needed for ≤ 10 000 rows). Esc clears it. The count in the status bar shows "4 of 12 audio files". |
| Load | **Single click** or Enter loads the file. Moving with the arrow keys moves the selection and loads after a **300 ms** pause, so scrolling through the list doesn't decode every file. The loaded file's row is shown in bold with a ▶ marker, separate from keyboard selection. |
| Unreadable rows | Shown with a ⚠ icon and "Unreadable" in the Length column; the tooltip gives the reason. They can still be selected, which shows the decode-error state. |
| New exports | After an export, the new file appears in the list (sorted into place) with a "New" tag until the folder is reopened. It is not auto-loaded. |
| Refresh | F5 or the context menu re-scans. The list also refreshes when the window regains focus if the folder's modification time has changed (cheap; no file watcher in v1). |
| Hidden items | `*.aefx-tmp` files and other unsupported files are never listed (BR-19). |
| Long names | Elided in the middle (`my-very-long-pod…ode-12.mp3`) with the full name as a tooltip. |

### 6.2 Waveform and transport (UC-02)

| Element | Specification |
|---|---|
| Waveform | The original is drawn as a grey filled envelope and the processed version as an accent outline on top. The playhead is a 2 px line. The ruler shows labels every 15 s, 30 s or 1 min depending on length. Hovering shows a time tooltip. **Click** seeks; **drag** scrubs (playback continues from the release point). While Phase B (the full render) is running, only the rendered part has a processed overlay, and the rest shows a light hatched band. |
| Speed / Reverse | If the processed audio has a different length (Speed), the processed overlay is drawn **time-scaled to the same width**, and the header adds "Processed: 2:08 (speed 1.5×)". |
| Play / Pause | One toggle button. Space (in non-input contexts), Ctrl+Space (everywhere), or the keyboard media Play/Pause key. At the end, playback stops and the playhead returns to the start. Loop is out of scope. |
| Stop | Stops and returns to 0:00. |
| Seek by keyboard | When the waveform has focus: ←/→ ±5 s, Shift+←/→ ±1 s, Home/End start/end. PageUp/PageDown ±30 s. |
| **A/B** | A two-segment control, **Original | Processed**. B (in non-input contexts) or Ctrl+B toggles it. Switching keeps the playback position (the same fraction of the length when the lengths differ, assumption 6). It is disabled with the tooltip "Add or enable an effect to compare" in the *Bypassed* and *NoFile* states (ST-1). After a new file is loaded, A/B resets to **Processed**. |
| Position display | `0:42 / 3:12` with tabular numerals; `1:02:03` style above 60 min (cannot occur in v1, but formatted anyway). |
| Preview status chip | A small chip beside A/B. **Up to date** (✓), **Updating preview…** (spinner; Phase A), **Rendering full clip 45 %** (Phase B), **Preview failed – Retry** (⚠, a button; *Stale*), **No effects** (Bypassed). Colour plus an icon plus text (never colour alone). |

### 6.3 Chain toolbar

| Control | Specification |
|---|---|
| Heading | "Effect chain" plus a count: "4 effects (1 off)". |
| **Profile ▾** | The label shows the current state: "Profile: None", "Profile: Cave", "Profile: Cave • modified" (the chain differs from the applied profile; `dirty` in 06 §2.5), or "Profile: Night drive 🔒" (read-only). Opens M2. Ctrl+P opens it from anywhere. |
| *Save as profile…* | Opens D2. It is disabled when the chain is empty (UC-05 precondition), with the tooltip "Add an effect first". |
| **+ Add effect** | Opens M1. Ctrl+Shift+A. Disabled at 32 effects with the tooltip "A chain can have up to 32 effects" (06 §2.1). |

### 6.4 Effect card (UC-03)

**Anatomy (header row, left to right):** drag handle ⠿ · expand chevron ▸/▾ · effect name (bold) · position "2" (screen readers only) · collapsed summary (e.g. "Room 50 % · Wet 33 %") · *Whole clip* badge if applicable · **On/Off switch** · overflow ⋯ · Remove ✕.

**Body (expanded):** one row per parameter: label (with unit) · slider · number field with unit suffix · reset ↺ (visible only when the value differs from the default). Enum parameters use a segmented control (≤ 3 options) or a combo box. Bool parameters use a checkbox. Rows are in one column below 1280 px and in two columns at 1280 px and above (§11). Effects with no parameters (Reverse) show "No settings — reverses the whole clip."

| State | Appearance and behaviour |
|---|---|
| Expanded / collapsed | Click the chevron or the name, or press Enter/Space on the focused header. Several cards can be open. New cards open **expanded** and receive focus; other cards keep their state. The expanded state is session-only (not saved in profiles). |
| **Off (bypassed)** | The switch reads **Off**, the header text is secondary-coloured, the body is shown at reduced emphasis **but stays editable** (you can tune it before turning it on), and the summary gains "(off)". Not conveyed by colour alone: the switch label and the "(off)" text carry the meaning. |
| Hover / focus | Hover shows a subtle surface tint. Keyboard focus on the header shows the 2 px focus ring around the whole header. |
| Dragging | The card lifts (shadow token), a 2 px accent insertion line shows the drop position, and the list auto-scrolls near the edges. Esc cancels the drag. Dropping re-renders. |
| Keyboard reorder | Alt+↑ / Alt+↓ on a focused card header, or the overflow menu. Screen readers hear "Reverb moved to position 1 of 4". |
| Remove | ✕ or Delete on the header. **No confirmation**; the card disappears and the toast "Removed Reverb · Undo" appears (R5). |
| Unknown effect | Dashed border, a ⚠ icon, the title "Unknown effect: `shimmer`", and the body text "This profile was made with a newer version of Audio Effects. This effect will be skipped." Only Remove and reorder are available. It is not counted as an enabled effect for Export enablement. |
| Whole-clip effect | A "Whole clip" badge with the tooltip "This effect needs the whole file, so preview updates can take a little longer." |
| Values changed during a render | Allowed; debouncing and generations handle it (BR-11). The UI never blocks input. |

**Parameter controls**

| Behaviour | Specification |
|---|---|
| Slider | Mapped to the spec's scale: linear, **log** (frequencies, times, rates) or **dB**. Arrow keys move one step; PageUp/PageDown move 10 steps; Home/End go to min/max. Mouse-wheel changes only when the slider has focus (this prevents accidental changes while scrolling the card stack). |
| Number field | Typing commits on Enter, Tab or blur. Out-of-range values are **clamped** and the field shows the hint "Max is 2000 ms" for 3 s. Non-numeric text reverts to the last valid value. The unit suffix is part of the field ("350 ms"). |
| Reset | ↺ button, double-click on the label, or the context menu → *Reset to default (350 ms)*. *Reset to defaults* in the overflow menu resets the whole card. |
| Re-render | Every committed change (slider moves continuously; number on commit) produces a snapshot, debounced by 150 ms (BR-11). |

### 6.5 Add effect (M1)

A popup anchored to **+ Add effect**, 320 px wide and up to 480 px tall. The search field has focus on open. Arrow keys move through items (headers are skipped), Enter adds, and Esc closes. The new effect is **appended to the end** of the chain, enabled with defaults (BR-10), expanded, scrolled into view and focused. Duplicate effect types are allowed (06 cardinality). Effects tagged *v1.0* in Appendix A simply don't appear in MVP builds; there are no "coming soon" placeholders.

### 6.6 Profiles (M2, D2, D3, D4)

| Action | Specification |
|---|---|
| **Apply** (UC-06) | Choosing a profile in M2 replaces the chain **immediately** (decision 6). If the replaced chain was non-empty and differs from the profile, the toast "Applied Cave · Undo" appears. Ctrl+Z also undoes it (§6.9). Unknown effects are kept as flagged cards (§6.4), and a warning toast says "1 effect in this profile isn't available and will be skipped." Out-of-range values are clamped silently, and the log records it. |
| Quick-start chips (R3) | Shown only in the empty-chain state: one chip per built-in profile, and a *Browse all profiles ▾* link that opens M2. |
| **Save** (D2, UC-05) | Fields: **Name** (required, pre-filled with the current profile's name if it is a user profile, otherwise empty) and **Description** (optional, multi-line, ≤ 500). Buttons: **Save** (default) / Cancel. Validation in §9. On success: toast "Saved profile 'Podcast warm'", the profile label updates, and `dirty` clears. |
| **Manage** (D3, UC-07/08) | A list on the left (sections: Built-in, My profiles) and details on the right (name, description, "4 effects: Reverb → Echo → Low-pass → High-pass (off)", created/updated dates, origin). Buttons: **Apply**, Duplicate, Rename, Delete, Export…, and Import… (at the bottom of the list). For built-ins, Rename and Delete are **disabled** with the tooltip "Built-in profiles can't be changed. Duplicate it to make your own copy." For read-only (newer schema) profiles, Rename and Delete are allowed (it is the user's file), but a banner says "Made with a newer version. It can be applied but not changed." **Rename** edits inline in the list (F2), with the same validation as Save; Enter commits and Esc cancels. |
| **Delete** (D4) | "Delete profile 'Podcast warm'? This can't be undone." Buttons: **Delete** (danger) / Cancel, with **Cancel as the default** button. |
| **Import** | The open-file dialog filters `Audio Effects profile (*.aefx.json)`. On success: toast "Imported 'Night drive'". If the name clashes: a small dialog "A profile called 'Night drive' already exists." with **Keep both** (suffix " (2)") / Replace / Cancel; Replace is hidden when the clash is with a built-in (UC-08 2a). Rejection reasons are specific (§8.4). |
| **Export profile** | A save-file dialog, defaulting to `<slug>.aefx.json` in Documents. Toast "Exported to …" with *Show in folder*. |

### 6.7 Export (UC-04, P2)

| Element | Specification |
|---|---|
| Proposed name | The export bar always shows "Saves as **voice_effect.mp3** in D:\Samples\Podcast" (folder path elided in the middle). It is recomputed when the file, the format or the folder contents change (05 assumption 2). The name is **not editable** (naming rule, ADR 0009). |
| Format ▾ | *Same as source (MP3)* · WAV · FLAC · MP3. The last choice is pre-selected (`export_format_override`). If the source is OGG, OGG appears only as "Same as source". The tooltip on MP3 says "192–320 kbps, matched to the source." |
| Limiter hint | When the limiter is off in Settings: "⚠ Limiter off – may clip", with a link to Settings. |
| Enablement (BR-08) | Disabled unless a file is loaded **and** at least one known effect is enabled. The tooltip/hint text explains which condition is missing ("Load a file to export", "Turn on at least one effect to export"). Also disabled while another export is running. |
| Running | The button area becomes a determinate progress bar ("Exporting voice_effect.mp3… 42 %") with **Cancel** (Esc while the bar has focus). The rest of the UI stays usable: the user can keep editing (the export uses the snapshot taken at the start, BR-09, and the bar says so in a tooltip) and switch files. Whole-clip chains show an indeterminate phase "Preparing…" first. |
| Done | Toast "Saved **voice_effect_2.mp3**" (always the **final** name, 05 assumption 2) with **Show in folder**. The export bar's proposed name moves on to the next free name. |
| Cancelled | Toast "Export cancelled. Nothing was saved." (BR-05) |
| Failed | **D1 dialog** (blocking, because the user has to decide). Read-only folder / access denied: "Can't save to D:\Samples\Podcast. The folder is read-only or you don't have permission." Buttons: **Choose another folder…** (default) / Close. Disk full: "There isn't enough space on D: to save this file (about 34 MB needed)." Buttons: Choose another folder… / Close. Encoder error: "Couldn't encode the file as MP3." Details (expandable, copyable), Try as WAV / Close. In every case the dialog also says "Your original file hasn't been changed." |
| Another folder | The chosen folder applies to **this export only**. The name is recomputed for that folder, and the success toast shows the full path. The library doesn't change. |
| Closing during export | A confirmation "An export is still running. Cancel it and quit?" with Keep exporting (default) / Cancel export and quit. |

### 6.8 Settings, About and shortcuts (D5–D7)

| Dialog | Contents |
|---|---|
| D5 Settings | **Audio:** Safety limiter at −1 dBFS (switch, on by default) with help text "Prevents clipping in preview and export. Turn off only if you'll master the file elsewhere." **Keyboard:** Single-key shortcuts (Space, B, T) on/off (WCAG 2.1.4). **Data folder:** the mode ("Standard (%APPDATA%)" / "Portable (next to the app)"), the full path (selectable), and *Open data folder*. **Privacy:** *Clear recent folders* (immediate, toast). **Diagnostics:** Detailed logging (DEBUG, includes file names) switch and *Open logs folder*. There is no theme setting: it follows Windows (brief assumption 10). Changes apply immediately; the dialog has only **Close**. |
| D6 About & licences | Tabs: **About** (name, version, "Free software under GPLv3", the source code URL as a link that opens the default browser, *Copy version info*), **Licence** (full GPLv3 text, read-only, scrollable), **Third-party notices** (a list of components with their licences; selecting one shows its text). |
| D7 Keyboard shortcuts | A read-only table grouped as in §10.2. |

### 6.9 Undo model (new, from decision 6 and R5)

- **Single level** of undo, for two actions only: **apply profile** and **remove effect**. The app keeps the previous chain snapshot (cheap: it is a small immutable object).
- Undo is available from the toast's **Undo** button and from **Ctrl+Z**, until the **next chain edit of any kind** (the toast is then dismissed early).
- Undo restores the chain (order, bypass, values) and the profile label and `dirty` flag, then re-renders.
- Ctrl+Z inside a text or number field keeps its native meaning (text undo).
- There is no redo. This is not a general undo stack; that remains out of scope (03 assumption 6, amended).

### 6.10 Window lifecycle

| Event | Behaviour |
|---|---|
| Launch | The window restores its geometry and splitter sizes (`window_geometry`). It reopens `last_folder`; if that folder is missing, the library shows the empty state with "Your last folder (D:\Old) is no longer available." |
| Second instance | The existing window is restored and brought to the front (BR-18); the second process exits silently. |
| Close | No prompt for an unsaved chain (the chain is not persisted between sessions; see Open question 2). A prompt appears only while an export is running. |
| Theme change | A Windows light/dark switch is applied live (`QStyleHints.colorSchemeChanged`). |
| Monitor or DPI change | Per-monitor DPI v2; layouts are in logical px, so nothing is reflowed except at the breakpoints. |

---

## 7. Design system

### 7.1 Colour tokens

One accent colour (blue). Two themes, chosen from the Windows setting. The values below are the **tokens**; Qt uses them through a `QPalette` plus a small QSS file. Contrast ratios were calculated with the WCAG 2.x relative-luminance formula and should be re-checked with a contrast tool when the theme is implemented.

| Token | Use | Light | Dark | Contrast (light / dark) against |
|---|---|---|---|---|
| `bg.window` | Window background | `#FFFFFF` | `#1B1B1F` | — |
| `bg.surface` | Panes, cards, toolbar | `#F7F7F8` | `#26272B` | — |
| `bg.surface-hover` | Card / row hover | `#EEEEF0` | `#303136` | — |
| `bg.selected` | Selected row | `#E3ECF8` | `#2A3A52` | — |
| `text.primary` | Body text, labels | `#1B1B1F` | `#ECECEF` | 17.1 : 1 / 14.6 : 1 on `bg.window` ✅ |
| `text.secondary` | Metadata, hints, bypassed card text | `#5C5F66` | `#A8ABB2` | 6.4 : 1 / 7.5 : 1 on `bg.window`; 6.0 / 6.5 on `bg.surface` ✅ |
| `text.disabled` | Disabled labels | `#8A8D93` | `#7C7F87` | 3.3 : 1 / 3.8 : 1 (WCAG exempts disabled controls; still kept readable) |
| `accent` | Primary button fill, links, processed waveform, focus ring, slider fill, selected A/B segment | `#0B5FBF` | `#6AA8F0` | 6.2 : 1 on white / 6.9 : 1 on `#1B1B1F` ✅ (text and non-text) |
| `on-accent` | Text and icons on accent fill | `#FFFFFF` | `#0B1B2E` | 6.2 : 1 / 7.6 : 1 ✅ |
| `accent.hover` | Primary button hover | `#094C99` | `#8DBDF4` | ≥ 8 : 1 / ≥ 8 : 1 |
| `border.control` | Outlines of inputs, switches, secondary buttons (essential boundaries) | `#8A8D93` | `#7C7F87` | 3.3 : 1 / 3.7 : 1 on surfaces ✅ (1.4.11 ≥ 3 : 1) |
| `border.divider` | Pane dividers, card outlines (decorative) | `#D9DADD` | `#3A3B41` | decorative; exempt |
| `waveform.original` | Original envelope fill | `#8A8D93` | `#7C7F87` | 3.3 : 1 / 3.8 : 1 ✅ |
| `waveform.processed` | Processed outline | = `accent` | = `accent` | ✅ |
| `focus.ring` | 2 px ring + 1 px `bg.window` inner gap | = `accent` | = `accent` | ≥ 3 : 1 against adjacent colours ✅ (2.4.13) |
| `status.success` | Icons and text for success | `#1E7B34` | `#7DD38F` | 5.3 : 1 / 9.9 : 1 ✅ |
| `status.warning` | Warning text and icons | `#8A5300` | `#F5C26B` | 6.2 : 1 / 11.0 : 1 ✅ |
| `status.warning-bg` | Warning banner background | `#FFF4E0` | `#3A2E12` | text.primary on it ≥ 15 : 1 ✅ |
| `status.danger` | Error text, danger buttons | `#B3261E` | `#F2B8B5` | 6.6 : 1 / 10.4 : 1 ✅ |
| `status.danger-bg` | Error banner background | `#FCE8E6` | `#3B1F1E` | text.primary on it ≥ 14 : 1 ✅ |
| `status.info-bg` | Info banner background | `#E3ECF8` | `#22324A` | ✅ |
| `scrim` | Behind the library drawer (compact) | `rgba(0,0,0,.32)` | `rgba(0,0,0,.5)` | — |

**Rules**
- Colour is never the only signal: every status has an icon and text, and the bypass state has the switch label and "(off)".
- **Windows contrast themes** (High Contrast): when `QStyleHints`/the system reports a contrast theme, the app **drops its tokens and uses the system palette** so that the user's chosen colours win. The waveform then uses `WindowText` for the original and `Highlight` for the processed outline. (Verify in implementation; see Open question 4.)

### 7.2 Typography

Font: **Segoe UI** (Segoe UI Variable on Windows 11), the system font. Nothing is bundled. Sizes are in points, which is what Qt uses and how Windows scales; logical px at 100 % are in brackets.

| Token | Size / weight | Use |
|---|---|---|
| `type.caption` | 8 pt (≈ 11 px) regular | Badges, ruler labels, status bar |
| `type.body-sm` | 9 pt (12 px) regular | Metadata, hints, table rows, tooltips |
| `type.body` | 10 pt (≈ 13 px) regular | Default UI text, buttons, fields |
| `type.label` | 10 pt semibold | Card titles, parameter labels in focus, column headers |
| `type.title` | 12 pt (16 px) semibold | Section headings ("Effect chain"), dialog titles, file name in the header |
| `type.display` | 16 pt (≈ 21 px) semibold | Empty-state headlines only |
| `type.mono-num` | 10 pt **Segoe UI with tabular figures**; fallback Consolas | Time display, numeric fields (stops digits jittering while playing) |

Line height is 1.4 for body text. Minimum text size is 8 pt, used only for non-essential labels. All text scales with the Windows display scaling (100–200 %).

### 7.3 Spacing, sizing, shape and elevation

| Token | Value (logical px) | Use |
|---|---|---|
| `space.1` | 4 | Icon-to-label gap, inline gaps |
| `space.2` | 8 | Control gaps within a row, card body padding (compact) |
| `space.3` | 12 | Card padding, pane padding |
| `space.4` | 16 | Between groups, dialog padding |
| `space.5` | 24 | Between major regions, empty-state spacing |
| `space.6` | 32 | Dialog outer margin, empty-state top spacing |
| `size.control` | 32 high (28 in compact density) | Buttons, fields, combo boxes |
| `size.target-min` | **24×24** absolute minimum (WCAG 2.5.8); **32×32** preferred | Icon buttons (✕, ⋯, ↺) are 28×28 with a 32×32 hit area |
| `size.slider-thumb` | 16×16 visual, 24×24 hit | Sliders |
| `radius.sm` / `radius.md` | 4 / 6 | Controls / cards, dialogs, toasts |
| `elevation.1` | 1 px `border.divider` | Cards at rest |
| `elevation.2` | 0 2 8 rgba(0,0,0,.18) | Menus, toasts, a dragged card |
| `elevation.3` | 0 8 24 rgba(0,0,0,.28) | Dialogs |

### 7.4 Icons

Monochrome line icons drawn in `text.primary` / `accent` and re-tinted per theme. **Recommendation:** bundle a small set of SVGs from **Lucide** (ISC licence: compatible with GPLv3; add it to *Third-party notices*). About 25 icons are needed: folder-open, chevron-down/right, grip-vertical, play, pause, square (stop), plus, x, more-horizontal, rotate-ccw (reset), check, alert-triangle, alert-circle, info, loader, lock, keyboard, menu, external-link, copy, upload, download, trash, pencil, files. Every icon-only button has a text tooltip and an accessible name.

### 7.5 Component inventory and states

All interactive components have **rest, hover, pressed, focus-visible and disabled** states unless noted. Focus-visible is always the 2 px `focus.ring` with a 1 px gap, at least the size of the component's outline (WCAG 2.4.11 / 2.4.13).

| Component | Variants | States and rules |
|---|---|---|
| **Button** | Primary (accent fill), Secondary (outline `border.control`), Ghost/text (no border; links and minor actions), Danger (danger fill, only in D4), Icon (28×28, 32 hit) | Hover: `accent.hover` or a surface tint. Pressed: one step darker. Disabled: `text.disabled` with no fill; **keeps its tooltip with the reason** (Qt: disabled widgets don't show tooltips by default, so wrap them or use a hint label; see Handoff). Busy: label replaced by a spinner + "Exporting…", width preserved. One primary button per region. |
| **Split button** | *Open folder ▾* | **One** tab stop: Enter/Space runs the main action; Alt+↓ or F4 opens the menu (Qt `MenuButtonPopup` behaviour). The arrow part is a separate click target of at least 24 px. |
| **Toggle switch** | On/Off (card bypass, Settings) | It has a visible "On"/"Off" text label next to it. Space toggles. Role: checkbox/switch, with the accessible name "Reverb enabled". |
| **Segmented control** | A/B; enum params with ≤ 3 options | Arrow keys move the selection (radio-group semantics); the selected segment has the accent fill and `on-accent` text, plus a ✓ for the non-colour cue. Disabled as a whole with a reason. |
| **Slider + number field** | Linear, log, dB scales | Thumb hover/pressed enlarge by 2 px. The filled track uses accent (bypassed card: `text.secondary`). Focus ring around the thumb. The number field shows a clamped hint (§6.4). The pair shares one label (the slider has the accessible name; the field is described by the same label with "value"). |
| **Text field** | Single line (filter, profile name), multi-line (description) | Error: `status.danger` border **plus** an error message below with an ⚠ icon. Placeholder text is `text.secondary` and is never used as the label. The filter has a clear ✕ when not empty. |
| **Combo box / dropdown** | Format ▾, Profile ▾ (tool button with menu), enum params | The open list follows menu styling. Typeahead works. |
| **Table (file list)** | Sortable columns, a single-select row | Row states: rest, hover, selected (`bg.selected`), **loaded** (bold + ▶ marker), unreadable (⚠ + secondary text), new (tag "New"), placeholder "…" while scanning. The header shows a sort arrow. 28 px rows (24 compact). |
| **List (profiles)** | Sections Built-in / My profiles | Row badges: 🔒 read-only, ⚠ unknown effects, "Built-in". Inline edit for rename. |
| **Effect card** | Normal, off (bypassed), unknown, dragging, focused header | See §6.4. |
| **Menu / popup** | Plain menu, menu with search (M1), sections | Items: rest, highlighted, disabled (with reason as secondary text), checked (✓). Keyboard: arrows, Enter, Esc, typeahead. |
| **Dialog** | Standard (title, body, buttons right-aligned in Windows order: **primary first**, then Cancel), confirm (small), tabbed (D6) | Modal, Esc = Cancel/Close, Enter = default button. The default button is never destructive (D4's default is Cancel). Focus goes to the first field or else the default button. Minimum width 400 px. |
| **Banner (inline)** | Info, warning, error | Lives inside a region (long-file warning, read-only profile, unreadable folder). It has an icon, text, an optional action, and an optional dismiss ✕. It persists until the cause goes away or it is dismissed. |
| **Toast (notification)** | Info, success, warning, error; with or without action | §8.5. |
| **Progress** | Determinate bar (export, Phase B), indeterminate spinner (decode, Phase A), inline row placeholder ("…") | Has an accessible name and value; announced at start and finish, not per percent. |
| **Status chip** | Preview states (§6.2) | Icon + text; the Retry chip is a button. |
| **Tooltip** | Standard Qt | Appears after 500 ms; also on keyboard focus for icon buttons. Never the only place essential info lives, except disabled-reason hints, which are also given in the status bar on focus. |
| **Empty state** | Region-level | Icon, headline (`type.display` or `type.title`), one sentence, one primary action, optionally a secondary action. |

### 7.6 Motion

Motion is minimal and functional: menu fade (100 ms), card expand/collapse (120 ms height), toast slide-in (150 ms), drag-lift. When Windows **"Animation effects" is off** (`SPI_GETCLIENTAREAANIMATION`), all of these become instant. The playhead moves continuously during playback (that is information, not decoration). Nothing flashes more than 3 times per second.

---

## 8. Empty, loading and error states

The rule for every error (BR-20): **say what happened, say that the original is safe where relevant, offer the next step, and keep the previous state.** Messages are in plain English with no error codes in the main text; technical details go into an expandable *Details* section and the log.

### 8.1 Empty states

| Where | Trigger | Content | Action |
|---|---|---|---|
| Library | No folder (first run) | 📁 "Open a folder of audio files" / "WAV, FLAC, OGG and MP3 files will be listed here. You can also drag a folder onto this window." | **Open folder** |
| Library | Last folder missing | As above, plus the line "Your last folder (D:\Old) is no longer available." | Open folder |
| Library | Folder has no supported files (UC-01 3b) | "No WAV, FLAC, OGG or MP3 files here" / "Other files and subfolders aren't shown." | Open another folder |
| Library | Filter has no match | "No files match 'interviw'" | Clear filter |
| Workspace | No file loaded | Waveform area: "Select a file on the left to hear it." Transport disabled. | — |
| Chain | Empty chain | "Start with a profile or add an effect" + quick-start chips (R3) + **+ Add effect** | Chips, Add effect |
| Profile menu | No user profiles | "No saved profiles yet" (disabled item) | — |
| Manage profiles | No user profiles | The "My profiles" section shows "Profiles you save appear here." | Import… |

### 8.2 Loading states

| Where | What runs | Indicator | Max wait before more feedback |
|---|---|---|---|
| Launch | Data root, profiles, last folder | The window appears with skeletons; the library shows "Opening D:\Samples…" | Target ≤ 5 s (G7) |
| Library | Metadata scan (UC-01 step 3) | Names appear at once; Length/Format show "…" per row; the status bar shows "Reading file details… 34 / 120" | — (progressive) |
| Workspace | Decode | Waveform area shows a spinner and "Loading voice.mp3…". After 1 s, a determinate bar if the codec reports progress. The previous file stays playable until the new one is ready. | Cancel on selecting another file |
| Waveform | Peak cache | Original envelope drawn first; processed overlay follows (hatched while Phase B runs) | — |
| Preview | Phase A / Phase B (ST-1) | Status chip: "Updating preview…" → "Rendering full clip 45 %" → "Up to date" | Phase A target ≤ 1 s (G3) |
| Export | Render + encode | Inline progress in the export bar | Cancelable at any time |
| Import profile | Validation | Instant (≤ 1 MB); no indicator | — |

**No layout jumps:** placeholders keep their final size, so the list and the cards don't shift when data arrives.

### 8.3 Error states (in-region)

| Where | Trigger | Presentation | Copy | Actions |
|---|---|---|---|---|
| Library | Folder unreadable (UC-01 3c) | Error toast; the previous folder stays | "Can't open D:\Locked. You may not have permission to read it." | — |
| Library | Folder disappears (USB removed) | Error banner over the list | "This folder is no longer available." | Open folder |
| Library row | Metadata fails (UC-01 3d) | ⚠ row, "Unreadable" | Tooltip: "This file couldn't be read. It may be damaged or not really an MP3." | — |
| Workspace | Decode fails (UC-02 1b) | Error banner under the file header; the previous file stays loaded | "Couldn't open take3.mp3. The file may be damaged or in an unsupported format. Your previous file is still loaded." | Details |
| Workspace | Zero-length file | Same banner | "take4.wav doesn't contain any audio." | — |
| Workspace | Long file > 15 min | **Warning banner** (non-blocking, decision 8) | "This file is 24 minutes long. Previews may be slower and use more memory (about 1.1 GB)." | Dismiss ✕ |
| Workspace | Over 30 min (hard limit) | Error banner; the file is not loaded | "Files longer than 30 minutes aren't supported yet. interview-full.wav is 47 minutes." | — |
| Workspace | Loaded file deleted or moved externally | Warning banner; playback continues from memory; Export still works into the folder if it exists | "voice.mp3 was moved or deleted. You can keep listening and export, but you can't reload it." | — |
| Preview | Render fails (UC-03 4b, *Stale*) | Status chip "Preview failed – Retry"; the last good buffer stays playable; the waveform overlay is dimmed and labelled "Out of date" | Tooltip: "Couldn't update the preview (not enough memory). You're hearing the last working version." | Retry |
| Playback | No device / device lost (UC-02 3a) | Warning toast; Play shows "Retry" state on the next press | "No audio output found. Check your speakers or headphones, then press Play." | — |
| Chain | Unknown effect | Flagged card (§6.4) | — | Remove |
| Chain | 32-effect limit | Add effect disabled + tooltip | "A chain can have up to 32 effects." | — |
| Export | All failures | D1 dialog (§6.7) | — | Choose another folder…, Close |
| Launch | Corrupt profile skipped (UC-10 4a) | Warning toast | "1 profile couldn't be read and was skipped. Details are in the log." | Open logs folder |
| Launch | Portable folder not writable (UC-10 2a) | Info toast + status bar "Standard mode" | "The app's folder is read-only, so settings are saved in your user profile instead." | — |
| Launch | Profiles migrated | Info toast (once) | "Your profiles were updated for this version. A backup was kept." | Open data folder |
| Import | Rejected (UC-08 2c) | Error dialog | Specific reasons: "This isn't an Audio Effects profile." / "The file is larger than 1 MB." / "The profile is damaged: 'chain' is missing." | OK |
| Import | Newer schema (UC-08 2d) | Warning toast | "Imported 'Night drive' as read-only. It was made with a newer version of Audio Effects." | — |
| Save / rename | Write fails (UC-05 3a, UC-07 3a) | Error shown in the dialog (banner above the buttons); the dialog stays open | "Couldn't save the profile. The data folder may be read-only." | Try again, Cancel |
| Anywhere | Unexpected exception | Crash dialog (ADR 0010): "Something went wrong. Your original files are safe." | — | Copy details, Open logs folder, Close |

### 8.4 Disabled-control reasons (tooltip and status bar text)

| Control | Reason text |
|---|---|
| Play, Stop, waveform | "Select a file to play" |
| A/B | "Add or turn on an effect to compare" |
| Export | "Load a file to export" / "Turn on at least one effect to export" / "An export is already running" |
| Save as profile… | "Add an effect first" |
| + Add effect | "A chain can have up to 32 effects" |
| Rename / Delete (built-in) | "Built-in profiles can't be changed. Duplicate it to make your own copy." |

### 8.5 Notification system (toasts)

| Type | Icon | Auto-dismiss | Examples |
|---|---|---|---|
| Info | ℹ | 6 s | "Recent folders cleared" |
| Success | ✓ | 6 s | "Saved voice_effect.mp3 · Show in folder" |
| Warning | ⚠ | 10 s | "1 effect in this profile isn't available" |
| Error | ⊗ | **Does not auto-dismiss** | "Can't open D:\Locked…" |
| Any type with an action (Undo, Show in folder) | — | 10 s minimum | "Applied Cave · Undo" |

- Bottom right of the workspace, above the export bar; the newest is at the bottom; up to 3 are visible and older ones are dropped.
- **Timers pause while the pointer is over a toast or a toast has keyboard focus** (WCAG 2.2.1). Undo stays available through **Ctrl+Z** after the toast has gone (§6.9), so nothing depends on the timer.
- Every toast has a close ✕. **Ctrl+Shift+N** (or F6 cycling) moves focus to the newest toast so keyboard users can reach its action.
- Every toast is **announced** to screen readers (polite; errors assertive) and is also written to the status bar briefly.

---

## 9. Form validation

| Field | Rules | When validated | Error message |
|---|---|---|---|
| Profile name (D2, rename in D3, import clash) | Trimmed; 1–60 characters; no control characters; unique case-insensitively among user profiles **and** built-ins (BR-14, 06 §2.1) | **On submit first**, then live (on every keystroke, 150 ms debounce) once an error has been shown. Length counter "23 / 60" always visible. | Empty: "Enter a name for this profile." Too long: "Use 60 characters or fewer." Built-in clash: "'Cave' is a built-in profile. Choose another name." |
| Profile name, existing user profile | Same | Live, from the first keystroke (it's a warning, not an error) | Warning (not error): "You already have a profile called 'Podcast warm'. Saving will replace it." The button label changes to **Replace** (R2). |
| Description | ≤ 500 characters | Counter appears after 400 | "Use 500 characters or fewer." |
| Parameter number field | Numeric; clamped to min..max; rounded to the step | On commit (Enter, Tab, blur) | Not an error: the value is clamped with the hint "Max is 2000 ms" (3 s). Invalid text reverts silently. |
| Filter box | Any text | Live | — (no-match empty state) |

**Presentation rules:** an error shows a `status.danger` border, a ⚠ icon and the message **below** the field. The message is linked to the field as its accessible description. On a failed submit, focus moves to the first invalid field and the error is announced. The primary button **stays enabled** (a disabled Save gives no reason); pressing it re-validates. Validation never deletes what the user typed.

---

## 10. Accessibility

Target: **WCAG 2.2 level AA**, applied to a desktop app (as the brief §6 says, this is good practice rather than a legal requirement). Qt 6 exposes widgets through **UI Automation** on Windows, so Narrator and NVDA work when names, roles and values are set correctly.

### 10.1 Keyboard

- **Everything works without a mouse**: every action is reachable by Tab, arrows, a menu or a shortcut. Drag-and-drop (reorder, open folder) has keyboard equivalents (Alt+↑/↓, Open folder).
- The Tab order follows the visual order (§3.4). F6 cycles regions. Focus is never trapped except in modal dialogs, and it returns to the invoking control when a dialog closes.
- Focus is **always visible** (2 px ring, §7.5), and focused items are never hidden behind the sticky export bar or toasts: the scroll area scrolls the focused card fully into view (WCAG 2.4.11).
- **Single-key shortcuts** (Space, B, and T on a card header) work only when focus is not in a text field, number field, slider, combo box or button, and can be **turned off** in Settings (WCAG 2.1.4). Each also has a Ctrl-modified alternative.

### 10.2 Shortcut map

| Area | Action | Shortcut |
|---|---|---|
| Global | Open folder | Ctrl+O |
| | Focus filter | Ctrl+F |
| | Refresh file list | F5 |
| | Play / pause | Space*, Ctrl+Space, media Play/Pause key |
| | Stop | Ctrl+. (period), media Stop key |
| | A/B toggle | B*, Ctrl+B |
| | Profile menu | Ctrl+P |
| | Save as profile | Ctrl+Shift+S |
| | Add effect | Ctrl+Shift+A |
| | Export | Ctrl+E |
| | Undo apply profile / remove effect | Ctrl+Z |
| | Next / previous region | F6 / Shift+F6 |
| | Show / hide the file list (compact layout only) | Ctrl+L |
| | Focus newest notification | Ctrl+Shift+N |
| | Settings | Ctrl+, |
| | Keyboard shortcuts | F1 |
| | Quit | Ctrl+Q |
| Waveform (focused) | Seek ±5 s / ±1 s / ±30 s | ←/→, Shift+←/→, PageUp/PageDown |
| | Start / end | Home / End |
| Effect card header (focused) | Expand / collapse | Enter, Space, or → / ← |
| | Move up / down | Alt+↑ / Alt+↓ |
| | Turn on / off | T* on the focused header, or Tab to the switch and press Space |
| | Remove | Delete |
| | Overflow menu | Shift+F10 or the context-menu key |
| | Next / previous card | ↓ / ↑ |
| Slider (focused) | Step / 10 steps / min-max | ←→, PageUp/PageDown, Home/End |
| | Reset to default | Context menu (Shift+F10) → Reset |
| Dialogs | Confirm / cancel | Enter / Esc |
| Library | Load file | Enter (or select and pause 300 ms) |
| | Rename profile (D3) | F2 |

\* single-key; can be disabled in Settings.

### 10.3 Screen reader support

| Element | Role | Accessible name / value / description |
|---|---|---|
| File list | Table | Name: "Audio files in Podcast, 12 files". Row: "voice.mp3, 3 minutes 12 seconds, MP3, loaded" |
| Waveform | **Slider** | Name: "Playback position". Value: "42 seconds of 3 minutes 12". Description: "Original waveform with processed overlay." (The visual image isn't described further: the audio is the content.) |
| Play | Button (toggle) | "Play" / "Pause" (the name changes with the state) |
| A/B | Radio group | "Compare", options "Original", "Processed", with the checked state |
| Preview status | Status text | e.g. "Preview up to date". Changes are **announced** (polite) only when they settle (Up to date, Failed), not for every percent |
| Card | Group | "Reverb, effect 1 of 4, on". The header button has `aria-expanded`-equivalent state (expanded/collapsed) |
| Bypass switch | Checkbox | "Reverb enabled", checked |
| Parameter slider | Slider | "Room size", value "50 percent" (the value text includes the unit, not just the raw number) |
| Number field | Spin box | "Room size value", "50 %" |
| Reset button | Button | "Reset room size to 50 percent" |
| Remove | Button | "Remove Reverb" |
| Drag handle | Button | "Reorder Reverb. Use Alt+Up or Alt+Down." |
| Export button | Button | "Export as voice_effect.mp3" |
| Export progress | Progress bar | "Exporting voice_effect.mp3", value |
| Toasts | Alert / status | Announced with the message and action: "Applied Cave. Undo available, Control+Z" |

**Announcements** use `QAccessibleAnnouncementEvent` (Qt 6.8+) for: file loaded, render failed, export started/finished/failed, profile applied/saved/imported, effect added/removed/moved, undo performed. Messages are short and are not repeated if nothing changed.

### 10.4 Visual

- **Contrast:** all text ≥ 4.5 : 1, and essential non-text elements (control outlines, slider track, waveform, focus ring, icons) ≥ 3 : 1 in both themes (§7.1).
- **Not colour alone:** states are carried by icon + text (status chips, bypass, errors, selected A/B ✓, loaded file ▶).
- **Target size:** ≥ 24×24 logical px for every target (WCAG 2.5.8); 32×32 preferred.
- **Scaling:** usable at 100–200 % Windows scaling (brief: 125–150 % must be comfortable). Text in Qt follows the display scale; the separate Windows "Text size" setting is not applied automatically by Qt (§11.3).
- **Motion:** respects "Animation effects" off (§7.6).
- **Windows contrast themes:** system palette is used (§7.1).

### 10.5 WCAG 2.2 AA checklist (the criteria most relevant to this app)

| Criterion | How it is met |
|---|---|
| 1.1.1 Non-text content | Icon buttons have names; the waveform has a slider role and value |
| 1.3.1 Info and relationships | Labels are programmatically associated (`QLabel.setBuddy`); cards are groups; tables have headers |
| 1.4.1 Use of colour | §10.4 |
| 1.4.3 / 1.4.11 Contrast | §7.1 |
| 1.4.13 Content on hover or focus | Tooltips are dismissible (Esc), hoverable and persistent while hovered |
| 2.1.1 Keyboard / 2.1.2 No trap | §10.1 |
| 2.1.4 Character key shortcuts | They can be turned off (Settings) and are only active outside inputs |
| 2.2.1 Timing adjustable | Toast timers pause on hover/focus; Undo also available by Ctrl+Z; errors don't auto-dismiss |
| 2.4.3 Focus order / 2.4.7 Focus visible / 2.4.11 Focus not obscured | §3.4, §7.5, §10.1 |
| 2.5.7 Dragging movements | Reorder via Alt+↑/↓ and the menu; scrubbing via click or keys |
| 2.5.8 Target size (minimum) | §7.3 |
| 3.2.2 On input | Selecting a file loads it (expected and announced); no unexpected context changes otherwise |
| 3.3.1 / 3.3.3 Error identification and suggestion | §9 |
| 4.1.2 Name, role, value | §10.3 |
| 4.1.3 Status messages | Announcements (§10.3) |

### 10.6 Accessibility testing (for Handoff)

Use **Accessibility Insights for Windows** (FastPass) on each screen, the NVDA and Narrator smoke tests of the G2 task (§3.3) with the screen turned off, a keyboard-only run of all UCs, and a contrast check of both themes. Run pytest-qt checks that every `QAbstractButton` has a non-empty accessible name.

---

## 11. Responsive behaviour

Qt layouts are fluid; these breakpoints change the *arrangement*, based on the window's **logical** size.

### 11.1 Width breakpoints

| Name | Window width | Library | Card parameter layout | Export bar | Other |
|---|---|---|---|---|---|
| **Wide** | ≥ 1280 | Docked, 300 px (220–480) | **Two columns** per card | One row | Full path in toolbar |
| **Standard** | 1100–1279 | Docked, 260 px default | One column | One row | — |
| **Compact** | 960–1099 (minimum 960) | **Collapsed to a 40 px rail** with a *Files* toggle; it opens as an **overlay drawer** (320 px, scrim, Esc closes) or the user can **pin** it docked | One column | Folder path hidden ("Saves as voice_effect.mp3"; full path in the tooltip) | Toolbar path elided harder; transport position text shortens to "0:42" with the length in the tooltip; *Save as profile…* becomes an icon button (tooltip and accessible name kept); Ctrl+L toggles the drawer |

### 11.2 Height breakpoints

| Window height | Behaviour |
|---|---|
| ≥ 700 | Waveform 140 px, controls 32 px |
| 600–699 (minimum 600) | Waveform 96 px; **compact density** (controls 28 px, rows 24 px); new cards still open expanded, but the card stack scrolls |
| Always | The **transport, chain toolbar and export bar never scroll away**; only the card stack scrolls. The library list scrolls independently. |

```mermaid
flowchart LR
    W{"Window width"} -->|"≥ 1280"| A["Wide: docked library,<br/>2-column card params"]
    W -->|"1100–1279"| B["Standard: docked library,<br/>1-column params"]
    W -->|"960–1099"| C["Compact: library rail + drawer,<br/>1-column params, short labels"]
    H{"Window height"} -->|"≥ 700"| D["Waveform 140 px,<br/>normal density"]
    H -->|"600–699"| E["Waveform 96 px,<br/>compact density"]
```

### 11.3 Scaling, DPI and devices

| Situation | Behaviour |
|---|---|
| 1920×1080 at 150 % | 1280×720 logical → **Wide**. This is the reference design. |
| 1366×768 at 100 % | Wide (height 728 after the taskbar) |
| 1366×768 at 125 % | ≈ 1093×614 logical → **Compact**, height 600–699 |
| 1280×800 at 150 % | 853×533 → **below the minimum**. The window is resizable down to 960×600; it is then larger than the screen and scrolls. **Risk: some small 2-in-1s.** (Open question 3.) |
| Moving between monitors | Per-monitor DPI v2; the layout re-evaluates its breakpoints. |
| Windows "Make text bigger" | Not applied automatically by Qt 6. **Recommendation:** read the text scale factor at startup and apply it to the base font (cheap). Listed as an assumption for Handoff. |
| Touch | Works (Qt maps taps to clicks; 24–32 px targets), but there are no touch-specific gestures. |

---

## 12. Content and microcopy guidelines

- Plain, friendly English; sentence case for everything (buttons, titles, menu items).
- Buttons are verbs: *Export*, *Save*, *Apply*, *Choose another folder…* An ellipsis means "opens a dialog or picker".
- Always use the user's words: "file", "folder", "effect", "profile", "original", "processed". Avoid "render", "snapshot", "chain generation" and "bypass" in the UI. The switch reads **On/Off**, not "Bypass".
- Name the file in messages ("Saved voice_effect.mp3"). Reassure where it matters: "Your original file hasn't been changed."
- Numbers come with units and sensible precision: "350 ms", "1.2 kHz", "−6.0 dB", "50 %", "1.50×".

---

## 13. Traceability and coverage

| Use case | Screens / surfaces | FRs | Goals |
|---|---|---|---|
| UC-10 Launch | S1 (01, 02), launch toasts (07), D5 data folder | FR-13, FR-15 | G1, G7 |
| UC-01 Open folder | Toolbar, library (01, 02, 07), recent menu (03), drag-drop | FR-01, FR-16 | G2, G8 |
| UC-02 Load & preview | Library, waveform, transport, A/B, status chip (02, 07) | FR-02, FR-03, FR-16 | G2, G3, G8 |
| UC-03 Edit chain | Cards, M1, overflow menu (02, 03, 07, 11) | FR-04, FR-05, FR-06 | G2, G3 |
| UC-04 Export | Export bar, D1, toasts (04) | FR-07, FR-08, FR-16 | G2, G4, G5 |
| UC-05 Save profile | M2, D2 (03, 05) | FR-09 | G6 |
| UC-06 Apply profile | M2, quick-start chips, undo toast (01, 03, 07) | FR-10, FR-13, FR-06 | G2, G6 |
| UC-07 Manage profiles | D3, D4 (06) | FR-11 | — |
| UC-08 Import / export profile | M2, D3, toasts (03, 06, 07) | FR-12 | G6 |
| UC-09 View licences | D6 (09) | FR-14 | — |
| — (accessibility) | D7, D5 keyboard setting (08, 10) | — (provisional NFR) | brief §6 |

**Coverage check:** every use case and every provisional FR (FR-01 to FR-16) has at least one screen and wireframe. Every ST-1 state has a visible indicator (§6.2). Every exception path in UC-01 to UC-10 has a state in §8.3.

---

## Appendix A: Effect catalogue (v1)

**Conventions.** IDs are the public contract (06 §2.4). Percentages are **stored as 0–1** and displayed as 0–100 % (matching the 06 example profile, e.g. `"wet": 0.45`). Scale: `lin`, `log` (frequencies, times, rates) or `db`. **MVP** = the first usable release; **v1.0** = added before the 1.0 release. "Whole clip" effects skip Phase A (ADR 0005). Implementation per 02 §5.3.

The MVP set is the 02 OQ1 suggestion **plus Compressor and Telephone/Radio**, because the built-in "Radio voice" profile needs them (FR-13).

### A.1 Time-based

| ID | Name | Tag | Whole clip | Parameters: `name` (label, unit) min–max, **default**, step, scale |
|---|---|---|---|---|
| `delay` | Echo | MVP | No | `time_ms` (Time, ms) 1–2000, **350**, 1, log · `feedback` (Repeats, %) 0–0.95, **0.35**, 0.01, lin · `mix` (Mix, %) 0–1, **0.30**, 0.01, lin |
| `reverse_echo` | Reverse echo | MVP | **Yes** | `room_size` (Size, %) 0–1, **0.75** · `damping` (Darkness, %) 0–1, **0.5** · `mix` (Swell amount, %) 0–1, **0.6** · `time_ms` (Pre-swell length, ms) 50–2000, **400**, log |
| `reverb` | Reverb | MVP | No | `room_size` (Room size, %) 0–1, **0.5** · `damping` (Damping, %) 0–1, **0.5** · `wet` (Wet, %) 0–1, **0.33** · `dry` (Dry, %) 0–1, **0.7** · `width` (Width, %) 0–1, **1.0** |
| `chorus` | Chorus | v1.0 | No | `rate_hz` (Rate, Hz) 0.1–5, **1.0**, log · `depth` (Depth, %) 0–1, **0.25** · `delay_ms` (Delay, ms) 1–30, **7** · `feedback` (Feedback, %) 0–0.9, **0** · `mix` (Mix, %) 0–1, **0.5** |
| `flanger` | Flanger | v1.0 | No | `rate_hz` (Rate, Hz) 0.05–5, **0.3**, log · `depth` (Depth, %) 0–1, **0.7** · `delay_ms` (Delay, ms) 0.5–10, **2** · `feedback` (Feedback, %) −0.95–0.95, **0.5** · `mix` (Mix, %) 0–1, **0.5** |

### A.2 Modulation

| ID | Name | Tag | Whole clip | Parameters |
|---|---|---|---|---|
| `tremolo` | Tremolo | v1.0 | No | `rate_hz` (Rate, Hz) 0.5–20, **5**, log · `depth` (Depth, %) 0–1, **0.5** · `shape` (Shape) enum sine / triangle / square, **sine** |
| `phaser` | Phaser | v1.0 | No | `rate_hz` (Rate, Hz) 0.05–5, **0.5**, log · `depth` (Depth, %) 0–1, **0.5** · `centre_hz` (Centre, Hz) 200–5000, **1300**, log · `feedback` (Feedback, %) 0–0.9, **0.3** · `mix` (Mix, %) 0–1, **0.5** |
| `vibrato` | Vibrato | v1.0 | No | `rate_hz` (Rate, Hz) 0.5–14, **5**, log · `depth` (Depth, %) 0–1, **0.3** |

### A.3 Tone and filter

| ID | Name | Tag | Whole clip | Parameters |
|---|---|---|---|---|
| `lowpass` | Low-pass filter | MVP | No | `cutoff_hz` (Cut-off, Hz) 20–20000, **5000**, log |
| `highpass` | High-pass filter | MVP | No | `cutoff_hz` (Cut-off, Hz) 20–20000, **200**, log |
| `eq3` | 3-band EQ | MVP | No | `bass_db` (Bass, dB, shelf 120 Hz) −12–12, **0**, 0.5, db · `mid_db` (Mid, dB, peak 1 kHz) −12–12, **0** · `treble_db` (Treble, dB, shelf 6 kHz) −12–12, **0** |

### A.4 Dynamics and level

| ID | Name | Tag | Whole clip | Parameters |
|---|---|---|---|---|
| `gain` | Volume | MVP | No | `gain_db` (Gain, dB) −24–24, **0**, 0.5, db |
| `normalize` | Normalise | MVP | **Yes** | `target_db` (Peak level, dB) −12–0, **−1**, 0.5, db |
| `compressor` | Compressor | MVP | No | `threshold_db` (Threshold, dB) −60–0, **−18** · `ratio` (Ratio, :1) 1–20, **4**, 0.1, log · `attack_ms` (Attack, ms) 0.1–100, **5**, log · `release_ms` (Release, ms) 10–1000, **100**, log · `makeup_db` (Make-up, dB) 0–24, **0** |
| `fade` | Fade in/out | v1.0 | No (needs the clip length, known at load) | `fade_in_s` (Fade in, s) 0–10, **0.5**, 0.1 · `fade_out_s` (Fade out, s) 0–10, **1.0**, 0.1 · `curve` (Curve) enum linear / smooth, **smooth** |

### A.5 Character

| ID | Name | Tag | Whole clip | Parameters |
|---|---|---|---|---|
| `distortion` | Distortion | MVP | No | `drive_db` (Drive, dB) 0–50, **20**, 0.5 · `mix` (Mix, %) 0–1, **1.0** |
| `bitcrush` | Bit-crusher | v1.0 | No | `bit_depth` (Bits) int 2–16, **8**, 1 · `rate_hz` (Sample rate, Hz) 1000–44100, **11025**, log |
| `telephone` | Telephone / Radio | MVP | No | `style` (Style) enum telephone / AM radio, **telephone** · `low_cut_hz` (Low cut, Hz) 100–1000, **300**, log · `high_cut_hz` (High cut, Hz) 2000–8000, **3400**, log · `grit` (Grit, %) 0–1, **0.2** |

### A.6 Whole-clip and pitch

| ID | Name | Tag | Whole clip | Parameters |
|---|---|---|---|---|
| `reverse` | Reverse | MVP | **Yes** | none |
| `speed` | Speed | MVP | **Yes** | `factor` (Speed, ×) 0.5–2.0, **1.0**, 0.01, log. Help text: "Pitch changes with speed." |
| `pitch_shift` | Pitch shift | v1.0 (stretch) | No | `semitones` (Pitch, semitones) −12–12, **0**, 1, lin |

**Summary:** 22 effects, of which 13 are MVP (delay, reverse_echo, reverb, lowpass, highpass, eq3, gain, normalize, compressor, distortion, telephone, reverse, speed).

## Appendix B: Built-in profiles (seed values)

| Profile | Fixed UUID (Handoff) | Chain |
|---|---|---|
| **Cave** | — | `reverb` room 0.9, damping 0.6, wet 0.45, dry 0.6 → `delay` 180 ms, feedback 0.25, mix 0.2 (matches 06 §6) |
| **Radio voice** | — | `telephone` AM radio, 400 Hz, 3000 Hz, grit 0.3 → `compressor` −24 dB, 6:1, 5 ms, 120 ms, make-up 6 dB |
| **Ghostly whisper** | — | `reverse_echo` size 0.85, darkness 0.4, swell 0.7, 600 ms → `reverb` room 0.7, wet 0.35 → `highpass` 300 Hz |
| **Chipmunk** | — | `speed` 1.5× → `eq3` treble +2 dB |

*Chipmunk* is new (06 allowed "+ optional others"). It shows off a whole-clip effect and is fun for home users. Drop it if you prefer three.

---

## Assumptions

1. Wireframes are low-fidelity and greyscale. The colour tokens (§7.1) are a specification for implementation, not a visual design pass.
2. The chain is **not persisted between sessions** (06 has no field for it), so closing the app doesn't prompt about an unsaved chain (Open question 2).
3. Selecting a file in the list **loads it immediately** (single click), with a 300 ms delay for keyboard arrow navigation.
4. The export name isn't editable; only the format and, after a failure, the folder can change.
5. The folder chosen with *Choose another folder…* applies to one export only and is not remembered.
6. When the processed length differs from the original (Speed), A/B keeps the same **fraction** of the length. With Reverse, the same fraction means a different part of the content; this is accepted.
7. A/B resets to **Processed** when a new file is loaded.
8. Single-level undo exists only for *apply profile* and *remove effect* (§6.9), amending 03 assumption 6 and BR-13.
9. Toasts appear inside the window, not as Windows system notifications.
10. The app reads the Windows text-scale factor at start-up and applies it to the base font (§11.3).
11. Lucide icons (ISC) are bundled and listed in the third-party notices (§7.4).
12. The file list refreshes on F5 and when the window regains focus; there is no live file-system watcher in v1.
13. Unknown effect IDs are handled as 06 OQ1 recommends (kept, flagged, skipped, import with a warning), and the limiter stays a global setting (06 OQ3).
14. Effect parameter labels in Appendix A are the UI labels; the IDs and parameter names are the stored keys.

## Open questions

1. **Approve the amendments.** Please confirm that Handoff should record these changes to approved documents: BR-13 / UC-06 2a (immediate replace + Undo instead of a confirmation prompt), 03 assumption 6 (single-level undo for apply and remove), UC-04 step 2 (inline confirmation, R1) and UC-05 2a (inline replace warning, R2).
2. **Restore the last chain on start-up?** Today the chain is lost when the app closes. Restoring it would need a `session_chain` field in `settings.json` (a small data-model change). **Recommendation:** yes, in v1.0 rather than MVP; it makes "carry on where I left off" work.
3. **Small screens below the minimum.** Devices such as a 1280×800 tablet at 150 % have less than 960×600 logical px. Accept that the window scrolls there, or design an extra "narrow" layout (stacked library above the workspace)? **Recommendation:** accept for v1.
4. **Windows contrast themes.** Is it acceptable to fall back to the plain system palette in High Contrast mode (§7.1), with a little less polish? **Recommendation:** yes; it's the most reliable route in Qt.
5. **Effect catalogue review (Appendix A).** Please check the MVP/v1.0 split, the parameter labels and the defaults, especially *Reverse echo* (four parameters, whole clip) and the decision to put Compressor and Telephone into the MVP.
6. **Effect tails.** Echo and reverb tails can extend beyond the end of the source. Should the export keep the original length (tails cut off), or add up to a few seconds of tail? This affects the waveform's length and the export, so it needs a decision before Handoff. **Recommendation:** add the tail until it falls below −60 dB, capped at 10 s.
7. **Built-in profile "Chipmunk".** Keep it as a fourth built-in (Appendix B), or stay with the three named in the brief?
