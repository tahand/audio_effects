# ADR 0009: Non-destructive export with atomic "create if absent" naming

Status: Proposed (2026-11-30). The user confirmed the naming pattern in the analysis Q&A.

## Context
G4: the app must **never** overwrite or modify a source file or an existing file. The confirmed naming is `song.mp3` → `song_effect.mp3`, then `song_effect_1.mp3`, `song_effect_2.mp3`, and so on, in the source folder. The extension follows the source unless the user picks a WAV/FLAC/MP3 override. Checking "does it exist?" and then writing is a race (TOCTOU).

## Decision
- **Pure naming function** `next_export_name(stem, ext, existing_names) -> str` in `domain`, which is case-insensitive (Windows) and exhaustively unit-tested. Examples: `song_effect_3.mp3` exists but `_1` does not → choose `_1`, the lowest free slot. A source already named `song_effect.mp3` → `song_effect_effect.mp3`.
- **Safe write:**
  1. Encode to a temp file in the **same folder** (`.song_effect.<random>.part`).
  2. Commit with `os.rename(temp, target)`. On Windows this **fails if the target exists** (`FileExistsError`). On failure, compute the next name and retry, up to 1,000 attempts.
  3. Never use `os.replace` or `shutil.move` on this path.
  4. On any error, delete the temp file, and leave the source untouched.
- The source is opened read-only. The output path must resolve to the same directory as the source (path-traversal guard).
- If the folder is read-only, show a clear error and offer "Save to another folder…". The same rule still applies there: create only, never overwrite.

## Consequences
- + Overwriting is impossible by construction, even if another program creates the file concurrently.
- + The naming logic is pure and testable (G4 automated tests).
- − It leaves a `.part` file only if the process is killed mid-export. Clean up stale `.part` files with the app's own prefix on next launch, only in folders the app touched.
