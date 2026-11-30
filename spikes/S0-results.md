# Spike S0: packaging results

Task: 08 §8 T4 · ADR 0007 · 02 §10 · Branch `spike/s0-packaging` · Date 2026-11-30

## Pass criteria (02 §10, ADR 0007)

| Criterion | Target | Result | Status |
|---|---|---|---|
| Exe size | ≤ 120 MB | **42.4 MB** (44,498,866 bytes), PyInstaller 6.22.3, Python 3.12.8, PySide6 6.12.0, pedalboard 0.9.26, NumPy 2.5.5 | ✅ Pass |
| `--self-test` (packaged) | Exit 0 | 4/4 checks pass (NumPy, pedalboard DSP, PortAudio, Qt with the `windows` platform plugin), exit 0, on the dev machine (Windows 11 26200). CI result: see the PR. | ✅ Pass (local) |
| Cold start on a clean VM | ≤ 5 s (G7) | *Owner to measure:* Windows 10 22H2 VM and Windows 11 / Windows Sandbox. Time from double-click until the window is usable, first launch after boot. | ⏳ Owner |
| VirusTotal | ≤ 2/70 detections | *Owner to check:* upload the CI artifact `AudioEffects.exe` and record the count and the engine names. | ⏳ Owner |
| SmartScreen flow | "More info → Run anyway" works | *Owner to check* on the clean VM | ⏳ Owner |

Nuitka fallback trigger (ADR 0007): cold start over 5 s, size over 120 MB, or repeated Defender detections. **Size is not a trigger.** The other two are pending.

## What the build does

- `packaging/AudioEffects.spec`: one file, windowed, **no UPX**, `asInvoker` (no admin), version resource (`version_info.txt`), icon and splash.
- It keeps only these Qt plugins: `platforms/qwindows`, `styles/qmodernwindowsstyle`, `imageformats/qico` and `qsvg`, and `iconengines/qsvgicon`. It drops the Qt translations, `opengl32sw.dll` (~20 MB), and the Quick, QML, PDF and Designer libraries. It excludes tkinter, SciPy, matplotlib, the test tools, and the Qt Network, QML, Quick, OpenGL, SQL, Test and DBus modules.
- `packaging/launcher.py` is the entry script. `make_assets.py` draws `app.ico` and `splash.png` with Qt in the 07 §7 accent colour. The spec regenerates them if they are missing.
- A local build (clean, no cache) takes about 4.4 minutes.

## Findings

1. **pedalboard's `Limiter` is not a transparent peak limiter (affects BR-07 and T10).** 08 §5 assumes `Limiter(threshold_db=-1)` gives a −1 dBFS ceiling. Measured with a 440 Hz stereo sine:

   | Input peak | `Limiter(-1)` output peak | `Limiter(-6)` output peak |
   |---|---|---|
   | 0.10 (−20 dBFS) | 0.173 (+4.8 dB) | 0.307 (+9.7 dB) |
   | 0.50 | 0.862 | 1.000 |
   | 0.90 | 1.000 | 1.000 |
   | 1.50 | 1.000 | 1.000 |

   The ceiling is always **0 dBFS**, and the limiter makes even quiet material louder (it appears to apply make-up gain from the JUCE limiter). Adding `Gain(threshold)` afterwards does cap peaks at the threshold, but the level still changes (0.5 → 0.77). As a "safety" stage on every preview and export, this would make everything louder and more compressed. **Open question for the owner, to settle before T10:** see the PR description for the options. The self-test therefore does not use the limiter.

2. **A windowed exe needs special handling in CI.** PowerShell neither waits for a GUI-subsystem exe nor sets `$LASTEXITCODE` for it. CI uses `Start-Process -Wait -PassThru` with redirected output and checks `ExitCode`. Git Bash does wait, so locally `./dist/AudioEffects.exe --self-test` prints the report and returns the exit code.

3. **Qt's offscreen platform has no system fonts.** `make_assets.py` loads `seguisb.ttf` directly. Without that, the splash text draws as empty boxes.

4. **import-linter `forbidden` contracts block indirect imports by default.** The sounddevice and pedalboard contracts now set `allow_indirect_imports = true`, because the rule is about *direct* imports: services may call `playback` and `engine`. The Qt contract still blocks indirect imports as well.

## Not covered by S0 (by design)

- Real decode, encode and playback: spike S1 (T5).
- Latency and memory: spike S2 (T6).
- The full self-test (every effect and built-in profile through the real export path) grows with T8 to T10.
