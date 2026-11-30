# 06: Data Model

Status: Approved 2026-11-30

| | |
|---|---|
| Project | **Audio Effects** (working title) |
| Document | 06: Data modelling |
| Date | 2026-11-30 |
| Inputs | [00-brief.md](00-brief.md), [02-architecture.md](02-architecture.md), [03-use-cases.md](03-use-cases.md), [05-process-models.md](05-process-models.md) (all approved), [ADR 0006](adr/0006-json-storage-hybrid-portable.md) |
| Depth | Light |

**Data store:** versioned UTF-8 JSON files in the data root (ADR 0006). There is no database. In this document, "table" means a JSON document or embedded object, "type" means the JSON type and the Python type it maps to, and "index" means an in-memory lookup built at load time.

**Gaps from the skipped stages:** Requirements was skipped, so the **effect catalogue (effect IDs, parameter names, ranges and defaults) is still undefined** (02 OQ1). This model fixes the *shape* of effect and parameter data. It does not fix the catalogue *contents*. The built-in profile seed data (§6) can only be finalised once the catalogue exists.

---

## 1. Entity relationship diagram

Persisted entities are **Profile**, **EffectInstance** (embedded in a profile) and **Settings**. **EffectType** and **ParameterSpec** are reference data compiled into the exe (`effects.registry`). They are never written to disk.

```mermaid
erDiagram
    PROFILE ||--|{ EFFECT_INSTANCE : "chain (ordered)"
    EFFECT_TYPE ||--o{ EFFECT_INSTANCE : "instantiated as"
    EFFECT_TYPE ||--|{ PARAMETER_SPEC : "declares"
    EFFECT_INSTANCE ||--o{ PARAM_VALUE : "params"
    PARAMETER_SPEC ||--o{ PARAM_VALUE : "constrains"
    SETTINGS ||--o{ RECENT_FOLDER : "recent_folders"

    PROFILE {
        string schema "const audio-effects/profile"
        int version
        uuid id PK
        string name UK "case-insensitive"
        string description
        string created_at
        string updated_at
        string app_version
    }
    EFFECT_INSTANCE {
        uuid profile_id FK "implicit: containing file"
        int position PK "array index, 0-based"
        string effect_id FK "registry allow-list"
        bool enabled
    }
    PARAM_VALUE {
        string name PK "object key"
        number value "or bool / string for enum"
    }
    EFFECT_TYPE {
        string id PK "e.g. reverb"
        string display_name
        string category
        bool whole_clip
    }
    PARAMETER_SPEC {
        string effect_id PK,FK
        string name PK
        string kind "float, int, bool, enum"
        string unit
        number min
        number max
        number default
        number step
        string scale "linear, log, db"
    }
    SETTINGS {
        string schema "const audio-effects/settings"
        int version
        string last_folder
        bool limiter_enabled
        string log_level
        string window_geometry
    }
    RECENT_FOLDER {
        int position PK
        string path
    }
```

**Cardinality notes**
- A profile has **one or more** effect instances (UC-05 needs at least one effect to save). The order is significant.
- An effect type can appear **any number of times** in one chain, for example two Delays.
- An instance holds **zero or more** parameter values. A missing value means "use the spec default", so a profile stays valid when a new parameter is added to an effect.

---

## 2. Entity and attribute definitions

### 2.1 Profile: `profiles\<file-stem>.aefx.json`

| Attribute | Type (JSON / Python) | Null | Default | Constraints | Description |
|---|---|---|---|---|---|
| `schema` | string / `str` | No | — | `= "audio-effects/profile"` | Identifies the file type. Anything else is rejected. |
| `version` | integer / `int` | No | current (1) | ≥ 1 | Schema version. It drives migration (§5) and read-only mode when newer (BR-16). |
| `id` | string (UUID v4) / `uuid.UUID` | No | generated | Unique within the data root | Stable identity. It does not change when the profile is renamed. |
| `name` | string / `str` | No | — | 1–60 chars, trimmed, no control chars; unique case-insensitively (`casefold`) across user **and** built-in profiles (BR-14) | Display name. |
| `description` | string / `str` | Yes | `null` | ≤ 500 chars | Optional note shown as a tooltip. |
| `created_at` | string (ISO 8601 UTC) / `datetime` | No | now | | Informational only. |
| `updated_at` | string (ISO 8601 UTC) / `datetime` | No | now | ≥ `created_at` | Set on save, overwrite and rename. |
| `app_version` | string (SemVer) / `str` | No | running version | | The app version that last wrote the file. Diagnostic only. |
| `chain` | array of EffectInstance / `list[EffectInstance]` | No | — | 1–32 items | The ordered effect chain. |

### 2.2 EffectInstance (embedded in `chain[]`)

| Attribute | Type (JSON / Python) | Null | Default | Constraints | Description |
|---|---|---|---|---|---|
| `effect` | string / `str` | No | — | Must match `^[a-z][a-z0-9_]{1,31}$`. Must be a registry ID to be rendered (see §3). | Effect type ID, e.g. `reverse_echo`. |
| `enabled` | boolean / `bool` | No | `true` | | Bypass flag. `false` means bypassed (FR-05). |
| `params` | object / `dict[str, float \| int \| bool \| str]` | No | `{}` | Keys are the spec's parameter names. Values are clamped to `min..max` or checked against the enum on load (BR-10, BR-15). | Parameter values. Missing keys take the spec default. |

The position in the array is the chain order. An `instance_id` (UUID) exists **only in memory**, for the UI to track cards during reordering. It is not persisted.

### 2.3 Settings: `settings.json`

| Attribute | Type (JSON / Python) | Null | Default | Constraints | Description |
|---|---|---|---|---|---|
| `schema` | string | No | — | `= "audio-effects/settings"` | File type. |
| `version` | integer | No | 1 | ≥ 1 | Schema version. |
| `last_folder` | string (absolute path) | Yes | `null` | | Reopened on launch if it still exists (UC-10 step 5). |
| `recent_folders` | array of string | No | `[]` | ≤ 10, most recent first, no case-insensitive duplicates | The recent folders list (UC-01). |
| `export_format_override` | string | Yes | `null` | `null`, `wav`, `flac` or `mp3` | The last choice, used to pre-select the option (FR-08). `null` means the same format as the source. |
| `limiter_enabled` | boolean | No | `true` | | The advanced setting for the −1 dBFS safety limiter (BR-07). |
| `log_level` | string | No | `INFO` | `INFO` or `DEBUG` | ADR 0010. |
| `window_geometry` | string (base64) | Yes | `null` | ≤ 4 KB | Qt `saveGeometry()`/`saveState()` blobs, including splitter sizes. |

Unknown keys are kept on rewrite, so that a newer app version's settings survive a downgrade.

### 2.4 Reference data (in code, not persisted)

| Entity | Key attributes | Notes |
|---|---|---|
| **EffectType** | `id` (PK, string), `display_name`, `category`, `whole_clip` (bool), `params: list[ParameterSpec]`, `factory` | The allow-list for `EffectInstance.effect`. The IDs are a **public contract**: once released, an ID is never reused for a different effect. A rename needs a profile migration. |
| **ParameterSpec** | (`effect_id`, `name`) PK; `kind`, `unit`, `min`, `max`, `default`, `step`, `scale`, `choices` (enum only) | The source of clamping and of the UI slider ranges. The values come from the effect catalogue (still open). |

### 2.5 Runtime-only model (no persistence)

These exist only in memory and are listed so that Handoff can build them: **Chain** (a list of instances, a `dirty` flag, and `source_profile_id` for the unsaved-edits prompt, BR-13); **ChainSnapshot** (an immutable copy plus a `generation`, BR-11); **Clip** (a float32 `(channels, frames)` array, `sample_rate`, `format`, `bitrate`); **LibraryEntry** (`path`, `name`, `ext`, `duration_s`, `sample_rate`, `channels`, `status` = ok/unreadable); **LoadedProfile** (Profile plus `origin` = builtin/user/read_only, and `unknown_effects` flags).

---

## 3. Keys, relationships and indexes

| Item | Decision |
|---|---|
| **Profile PK** | A **UUID v4** in `id`. The name cannot be the key because a rename would then change identity, and a shared file could clash on name but not on id. On **import**, a new UUID is generated if the id already exists in the data root. |
| **Filename** | The filename is derived from the name, not the key: `slugify(name)` (Windows-safe, ≤ 60 chars) + `.aefx.json`, with `-2`, `-3`… if taken. A rename rewrites the JSON and renames the file atomically. The loader trusts the JSON `name`, not the filename. |
| **EffectInstance key** | A composite of (profile, position). It is implicit in the array. |
| **EffectInstance → EffectType** | A soft foreign key to the registry. If the ID is unknown, the instance is **kept in the file**, flagged in the UI and **skipped when applied** (see Open question 1). There is no cascade, because reference data is never deleted at runtime. |
| **Param value → ParameterSpec** | A soft foreign key. Unknown parameter names are kept in the file and ignored when rendering. Out-of-range values are clamped when loaded into a chain. |
| **On delete** | Deleting a profile deletes its file, and the embedded chain goes with it (composition). Nothing references a profile from outside, so there is nothing to cascade. |
| **Unique constraints** | `Profile.id` is unique per data root. `casefold(Profile.name)` is unique across user and built-in profiles. `casefold(recent_folders[i])` is unique. |
| **Indexes (in memory, built at load)** | `profiles_by_id: dict[UUID, LoadedProfile]` for apply, rename and delete. `profiles_by_name: dict[casefold(name), id]` for the uniqueness check in UC-05/UC-08. `registry: dict[effect_id, EffectType]` for validation and render. `library_names: set[casefold(filename)]` for `next_export_name()` (BR-02/03). These are all O(1). The volumes are tiny: fewer than 1,000 profiles and fewer than 10,000 files per folder. |

---

## 4. Normalisation notes

- **Third normal form in effect:** parameter metadata (ranges, units, defaults, display names) lives **only** in the registry. Profiles store values only, so changing a slider range or a label never needs a data migration.
- **Deliberate denormalisation: the chain is embedded in the profile document.** It is not stored as separate instance files. This is because a profile must be a **single self-contained, shareable file** (FR-12) and must round-trip exactly (G6). The chain is a composition with no life outside its profile, so embedding it loses nothing.
- **Deliberate redundancy: the filename slug duplicates `name`.** It exists only to make files recognisable in Explorer. `name` in the JSON is authoritative.
- **Built-in profiles are not copied to disk.** This avoids two copies drifting apart. *Duplicate* creates a new user profile with a new id (ST-3).

---

## 5. Data classification, retention and privacy

| Data | Classification | Location | Retention and deletion | Protection |
|---|---|---|---|---|
| Source and exported audio | **Personal (user content)**, possibly sensitive (voice) | The user's folders | Owned by the user. The app never deletes or modifies it (BR-01). It only deletes its own `*.aefx-tmp` leftovers (05 assumption 1). | NTFS ACLs. Never leaves the machine. |
| Profiles (user) | **Internal**, becoming **public** when the user shares one | `profiles\` | Kept until the user deletes them (UC-07). `profiles.bak\` migration backups: keep the last 3. | They hold **no paths, usernames or machine data** (BR-15), so sharing one leaks nothing. |
| Built-in profiles, registry | **Public** | Inside the exe | Replaced with each release | — |
| `settings.json` (folder paths) | **Personal**: paths often contain the Windows user name and folder names | Data root | Until changed. *Clear recent folders* empties `recent_folders` and `last_folder`. | NTFS ACLs (per-user `%APPDATA%`). |
| Logs | **Personal** at DEBUG (file names), otherwise internal | `logs\` | Rotating, 1 MB × 3 (ADR 0010) | Local only. No telemetry. |

- **Encryption:** none at the application level. The data is low-sensitivity and local, it is already protected by the user's Windows account and BitLocker where enabled, and app-level encryption would break human-readable and shareable profiles. **Portable mode caveat:** on a USB stick, `settings.json` and the logs carry folder paths unprotected. This is documented in the README privacy note.
- **Full removal:** delete the data root (or the portable `data\` folder). The README states this. There is no uninstaller.
- **Audit history:** not required. There is one local user and no regulatory need. `updated_at` and the logs are enough.
- **GDPR:** the developer processes no personal data (nothing leaves the device), so the app needs no controller or processor arrangements.

---

## 6. Migration and seed data

**Migration tooling:** hand-written, dependency-free (consistent with ADR 0006's "no pydantic").
- `storage/migrations.py` holds an ordered registry `{1: v1_to_v2, 2: v2_to_v3, …}`. Each step is a pure `dict -> dict` function, and they run in sequence up to `CURRENT_VERSION`. Settings use a separate registry with the same pattern.
- On launch (SD-2), any older file is first copied to `profiles.bak\<timestamp>\`, then migrated and rewritten atomically (`*.tmp` + `os.replace`). Imports are migrated in memory before validation. A **newer** version is loaded read-only and never rewritten (BR-16).
- **Tests:** a fixture file for every historical version is checked into `tests/fixtures/profiles/vN/`. A test migrates each one to current and asserts an identical render with the golden-audio check (G6). Property-based tests (hypothesis) check that save → load is the identity.
- A version bump is required for any change to the **meaning** of stored data: a renamed effect ID, a renamed parameter, or a changed unit or scale. Adding an optional parameter with a default does **not** need a bump.

**Seed and reference data:**

| Data | Source | Notes |
|---|---|---|
| Effect registry (types and parameter specs) | Code (`effects/registry.py`) | Needs the effect catalogue (02 OQ1). |
| Built-in profiles: *Cave*, *Radio voice*, *Ghostly whisper* (+ optional others) | `audio_effects/builtin_profiles/*.aefx.json` as package data, using the same schema | Fixed, well-known UUIDs. Indicative chains: Cave = Reverb (large) → Delay; Radio voice = Telephone/Radio → Compressor; Ghostly whisper = Reverse echo → Reverb → High-pass. Final values come with the catalogue. Validated by a unit test at build time. |
| Default `settings.json` | Created on first launch from the defaults in §2.3 | No seed file is shipped. |

Example profile (v1):

```json
{
  "schema": "audio-effects/profile",
  "version": 1,
  "id": "3f1c2a7e-8d4b-4c1e-9a55-0b7e2d9c4f10",
  "name": "Cave",
  "description": "Big, dark space with a slap-back echo",
  "created_at": "2026-11-30T12:00:00Z",
  "updated_at": "2026-11-30T12:00:00Z",
  "app_version": "1.0.0",
  "chain": [
    { "effect": "reverb", "enabled": true, "params": { "room_size": 0.9, "damping": 0.6, "wet": 0.45 } },
    { "effect": "delay",  "enabled": true, "params": { "time_ms": 180, "feedback": 0.25, "mix": 0.2 } }
  ]
}
```

---

## Assumptions

1. Profiles start at schema `version: 1`, and settings at `version: 1`.
2. A profile's chain is capped at **32 effects**, names at **60 characters**, and recent folders at **10**. These are sanity limits and are cheap to change.
3. The safety limiter is **not** part of the profile. It is a global setting (`limiter_enabled`) and is on by default. For G6 ("identical render"), this means that a round-trip render is identical **given the same limiter setting**.
4. `export_format_override` remembers the user's last choice to pre-select it. It still defaults to "same as source" on a fresh install.
5. Parameter automation is not modelled. Values are static over the clip (02 OQ5).
6. The profile file extension is `.aefx.json` (03 UC-08), and the filename is derived from a slug of the name. The JSON `id` is the identity.

## Open questions

1. **Unknown effect IDs: an inconsistency in the approved documents.** ADR 0006 says unknown effects are "kept but flagged, not silently dropped". BR-13 says they are "skipped with a warning" on apply. BR-15 says imports "must use only allow-listed effect IDs", which reads as *reject*. **My recommendation** is to keep unknown entries in the file untouched as inert data (this protects profiles from a newer version), skip them when applying (BR-13), and **import with a warning rather than reject**. The allow-list still guarantees that nothing unknown is ever executed. Please confirm, and I will note the clarification of BR-15 for Handoff.
2. **Effect catalogue (02 OQ1, still open).** The registry contents and the built-in profile values depend on it. Should the catalogue (IDs, parameters, ranges, defaults) be added as an appendix to this document, or produced in the UI stage?
3. **Limiter in profiles.** Is a global limiter setting acceptable (Assumption 3), or should a profile be able to carry its own limiter on/off so that it renders identically on any machine?
