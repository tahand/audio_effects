# PyInstaller spec for AudioEffects.exe (ADR 0007).
# One file, windowed, no UPX, unused Qt removed, version info, icon and splash screen.
# Build from the repo root: uv run pyinstaller packaging\AudioEffects.spec --noconfirm --clean
# ruff: noqa
from pathlib import Path, PurePath

from PyInstaller.utils.hooks import collect_submodules

PACKAGING = Path(SPECPATH)
ROOT = PACKAGING.parent

# The icon and splash are generated from code (make_assets.py); rebuild them if missing.
if not (PACKAGING / "app.ico").exists() or not (PACKAGING / "splash.png").exists():
    import runpy

    if runpy.run_path(str(PACKAGING / "make_assets.py"))["main"]() != 0:
        raise SystemExit("make_assets.py failed to write app.ico or splash.png")

# Qt plugins we actually use. Everything else under PySide6/plugins is dropped.
KEEP_QT_PLUGINS = {
    "platforms/qwindows.dll",  # the Windows platform integration
    "styles/qmodernwindowsstyle.dll",  # native style plugin (we use Fusion, but Qt probes this)
    "imageformats/qico.dll",  # window icon
    "imageformats/qsvg.dll",  # Lucide SVG icons
    "iconengines/qsvgicon.dll",  # SVG icons in QIcon
}

# Qt libraries that Widgets never needs. opengl32sw.dll alone is ~20 MB.
DROP_QT_LIBRARY_PREFIXES = (
    "opengl32sw",
    "Qt6Quick",
    "Qt6Qml",
    "Qt6Pdf",
    "Qt6Designer",
    "Qt6LabsStyleKit",
    "Qt6VirtualKeyboard",
    "Qt6ShaderTools",
)

EXCLUDES = [
    "tkinter",  # the splash screen uses Tcl/Tk directly from the bootloader, not tkinter
    "scipy",
    "matplotlib",
    "IPython",
    "pytest",
    "hypothesis",
    "PySide6.QtNetwork",
    "PySide6.QtQml",
    "PySide6.QtQuick",
    "PySide6.QtOpenGL",
    "PySide6.QtSql",
    "PySide6.QtTest",
    "PySide6.QtDBus",
]


def _keep(dest: str) -> bool:
    parts = PurePath(dest).parts
    if not parts or parts[0] != "PySide6":
        return True
    rel = "/".join(parts[1:])
    if rel.startswith("plugins/"):
        return rel.removeprefix("plugins/") in KEEP_QT_PLUGINS
    if rel.startswith("translations/"):
        return False  # the UI is English only (07)
    if len(parts) == 2 and parts[1].startswith(DROP_QT_LIBRARY_PREFIXES):
        return False
    return True


a = Analysis(
    [str(PACKAGING / "launcher.py")],
    pathex=[str(ROOT / "src")],
    binaries=[],
    datas=[],
    hiddenimports=collect_submodules("pedalboard"),
    hookspath=[],
    runtime_hooks=[],
    excludes=EXCLUDES,
    noarchive=False,
    optimize=0,
)
a.binaries = [entry for entry in a.binaries if _keep(entry[0])]
a.datas = [entry for entry in a.datas if _keep(entry[0])]

pyz = PYZ(a.pure)

splash = Splash(
    str(PACKAGING / "splash.png"),
    binaries=a.binaries,
    datas=a.datas,
    text_pos=None,
    always_on_top=False,
)

exe = EXE(
    pyz,
    a.scripts,
    splash,
    splash.binaries,
    a.binaries,
    a.datas,
    [],
    name="AudioEffects",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,  # UPX raises AV flags and can break Qt and pedalboard DLLs (ADR 0007)
    runtime_tmpdir=None,
    console=False,  # --windowed
    disable_windowed_traceback=False,
    uac_admin=False,  # asInvoker manifest: no admin rights (02 §7)
    icon=str(PACKAGING / "app.ico"),
    version=str(PACKAGING / "version_info.txt"),
)
