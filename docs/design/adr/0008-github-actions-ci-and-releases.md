# ADR 0008: GitHub Actions CI and tag-driven GitHub Releases

Status: Proposed (2026-11-30)

## Context
The project is a public GitHub repo with £0 budget and one developer. Releases must be reproducible, verifiable (checksums) and come with their source (GPL).

## Decision
- **Dependency management:** `uv` with a committed `uv.lock` (hash-pinned). Python 3.12 x64.
- **CI on every push or PR** (`windows-latest`): ruff lint and format check → pyright type check → import-linter (core must not import Qt) → pytest (core, plus pytest-qt with `QT_QPA_PLATFORM=offscreen`) → PyInstaller build → **exe smoke test** (`AudioEffects.exe --self-test`: loads a bundled WAV, renders every effect, writes to a temp dir, exits 0).
- **Release on tag `vX.Y.Z`:** the same pipeline, then a **draft** GitHub Release with `AudioEffects-X.Y.Z-win64.exe`, `SHA256SUMS.txt`, `THIRD_PARTY_NOTICES.txt` and release notes. Add **GitHub artifact attestation** (build provenance, free for public repos). The owner tests the draft manually on a clean VM or Windows Sandbox, then publishes it.
- Dependabot for `uv.lock` and GitHub Actions versions.

## Consequences
- + Free, repeatable builds, and no local build environment is needed to release.
- + Users can verify the checksum and provenance even though the exe is unsigned.
- − GitHub runners are not "clean" Windows machines, so the clean-VM check (G1) stays manual per release.
