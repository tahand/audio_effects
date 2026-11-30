# ADR 0007: PyInstaller `--onefile --windowed` packaging, Nuitka as fallback

Status: Proposed (2026-11-30). The user confirmed this in the analysis Q&A.

## Context
The deliverable is one self-contained exe (G1) of **120 MB or less** that reaches a usable window in **5 s or less** (G7). Unsigned one-file Python builds are often flagged by antivirus (R1). A one-file build unpacks to `%TEMP%` on every launch (R2).

## Decision
- Build with **PyInstaller `--onefile --windowed`** from a checked-in `.spec` file, in CI only (ADR 0008).
- Exclude unused Qt modules and plugins, test files, Tk and SciPy. Keep only the `windows` and `styles` platform plugins and the image formats we use.
- Do **not** use UPX on Qt or pedalboard DLLs, because it raises AV flags and can break DLLs.
- Embed version info and an icon. Show a splash screen during unpacking (PyInstaller `Splash`) so the perceived start-up time stays within budget.
- **Packaging spike S0** (the first milestone) measures size, cold start on a clean Windows 10 22H2 and Windows 11 VM, and the VirusTotal detection count.
- **Fallback trigger:** if S0 shows a cold start over 5 s, a size over 120 MB, or repeated Defender detections, switch to **Nuitka `--onefile --standalone`**, which is built in CI with MSVC from the GitHub runner.

## Consequences
- + The most mature route, well documented for PySide6 and NumPy.
- − AV false positives remain likely while the exe is unsigned. Mitigations: release notes explain SmartScreen, submit false positives to Microsoft, and later apply to the **SignPath Foundation** free code-signing programme for OSS (open question).
- LGPL note: shipping the GPL source, the `.spec` file and the build instructions lets users rebuild with a modified Qt, which meets the LGPL relinking obligation for a one-file bundle.
