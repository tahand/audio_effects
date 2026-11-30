# Audio Effects

Quickly apply standard effects to audio tracks, preview them, and export the result to a new file.
You can also save your own effect chains as profiles and apply them again later.

Audio Effects is a portable Windows 10/11 (x64) desktop app shipped as a single `.exe`. It opens
WAV, FLAC, OGG and MP3 files. It **never changes your original files**: every export is a new file
named `<name>_effect.<ext>` (or `_effect_1`, `_effect_2` and so on if that name is taken).

> **Status:** early development. There is no release to download yet.

## Privacy

- Audio Effects works **entirely offline**. It makes no network connections, has no update check
  and collects **no telemetry** of any kind.
- It writes only to its data folder (profiles, settings and logs) and to the export files you ask
  for. The data folder is `%APPDATA%\AudioEffects`, or a `data` folder next to the `.exe` in
  portable mode.
- Logs stay on your computer. File names are recorded only when you turn on detailed logging.
  If you report a bug, you choose what to share.
- **Portable mode caveat:** if you run the app from a USB stick, `settings.json` and the logs on
  the stick contain the paths of folders you opened. They are not encrypted.

## Windows SmartScreen warning

The `.exe` is not code-signed yet, so the first time you run it Windows may show
**"Windows protected your PC"**. To run it:

1. Click **More info**.
2. Check that the publisher is shown as *Unknown publisher* and the file name is
   `AudioEffects.exe`.
3. Click **Run anyway**.

Only download the app from this repository's GitHub Releases page. Each release lists SHA-256
checksums (`SHA256SUMS.txt`) and has a build provenance attestation, so you can check that the file
was built from this source code.

## Development

You need Windows 10/11 x64 and [uv](https://docs.astral.sh/uv/). From the repository root in
PowerShell:

```powershell
uv sync
uv run python -m audio_effects --data-dir .\devdata
```

See [CLAUDE.md](CLAUDE.md) for the full command list and conventions, and
[docs/design](docs/design/README.md) for the design, which is the source of truth.

## Licence

Audio Effects is free software, licensed under the
[GNU General Public License v3.0 or later](LICENSE). Third-party components and their licences are
listed in [THIRD_PARTY_NOTICES.txt](THIRD_PARTY_NOTICES.txt).
