# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Project scaffold: `pyproject.toml` (hatchling, `src/` layout, Python 3.12), the package skeleton
  from the design, and a command-line entry point (`--data-dir`, `--self-test`, `--log-level`)
  that opens an empty main window (08 §8 T1).
- GPLv3 licence, third-party notices stub, README privacy and SmartScreen notes.
- Tooling: ruff, pyright (strict for the core packages), pytest markers and fixtures, coverage,
  and import-linter layer contracts, with one smoke test per test level (08 §8 T2).
- CI on `windows-latest` (lint, format, types, layers, tests), a stubbed tag-driven draft release
  workflow with checksums and build provenance, and Dependabot (08 §8 T3).
- One-file Windows exe build from `packaging/AudioEffects.spec` (no UPX, unused Qt removed,
  version info, icon, start-up splash), and a `--self-test` that checks NumPy, pedalboard,
  PortAudio and Qt. CI builds the exe, checks its size (≤ 120 MB) and self-tests it (spike S0,
  08 §8 T4).
