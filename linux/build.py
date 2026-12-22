#!/usr/bin/env python3
"""Build a local Ubuntu 24.04 package from two checksum-pinned upstream releases."""

import argparse
import hashlib
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile
from zipfile import ZipFile

from patch_daban import patch_daban
from patch_dialogs import patch_dialogs

HERE = Path(__file__).resolve().parent
KAZE = "0.45.0"
VERSION = f"{KAZE}-5"
ELECTRON = "45.6.0"
KAZE_ZIP = f"Kaze-{KAZE}-mac.zip"
ELECTRON_ZIP = f"electron-v{ELECTRON}-linux-x64.zip"
SOURCES = {
    KAZE_ZIP: (
        f"https://github.com/jackwener/Kaze/releases/download/v{KAZE}/{KAZE_ZIP}",
        "8d013dfe37983746ba252bd82f2e02b87412525ae97ca0ec68bb5a41da81cac9",
    ),
    ELECTRON_ZIP: (
        f"https://github.com/electron/electron/releases/download/v{ELECTRON}/{ELECTRON_ZIP}",
        "eff2a0a09060c5ab97420a0bcc00d23c43e704553f13d5d4407a42ffad6ac772",
    ),
}
PACKAGE = f"kaze-linux_{VERSION}_amd64.deb"


def verify(path, expected):
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    if digest != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}: {digest}")


def get_source(folder, name):
    url, digest = SOURCES[name]
    path = folder / name
    if path.is_file():
        verify(path, digest)
    else:
        with tempfile.TemporaryDirectory(dir=folder) as temp:
            tmp = Path(temp) / name
            subprocess.run(["curl", "--proto", "=https", "-fLsS", "--retry", "3",
                            "--max-time", "600", "-o", str(tmp), url], check=True)
            verify(tmp, digest)
            tmp.replace(path)
    return path


def extract(archive, destination, prefix=""):
    with ZipFile(archive) as z:
        for entry in z.infolist():
            if entry.is_dir() or not entry.filename.startswith(prefix):
                continue
            name = entry.filename.removeprefix(prefix)
            if prefix and name != "app.asar" and not name.startswith("app.asar.unpacked/"):
                continue
            mode = entry.external_attr >> 16
            if Path(name).is_absolute() or ".." in Path(name).parts or stat.S_ISLNK(mode):
                raise ValueError(f"Unexpected archive path: {name}")
            target = destination / name
            target.parent.mkdir(parents=True, exist_ok=True)
            with z.open(entry) as source, target.open("xb") as output:
                shutil.copyfileobj(source, output)
            target.chmod(0o755 if mode & 0o111 else 0o644)


def stage(root, kaze, electron):
    app = root / "opt/kaze-linux"
    extract(electron, app)
    (app / "electron").rename(app / "kaze")
    resources = app / "resources"
    (resources / "default_app.asar").unlink()
    extract(kaze, resources, "Kaze.app/Contents/Resources/")
    if not (resources / "app.asar").is_file():
        raise ValueError("Kaze application archive missing")
    patch_dialogs(resources / "app.asar")
    patch_daban(resources / "app.asar")
    # node-gyp-build prefers build/Release over prebuilds. The former is Mach-O.
    tree = resources / "app.asar.unpacked/node_modules/tree-sitter-javascript"
    native = tree / "prebuilds/linux-x64/tree-sitter-javascript.node"
    if native.read_bytes()[:4] != b"\x7fELF":
        raise ValueError("Missing Linux tree-sitter binding")
    shutil.copyfile(native, tree / "build/Release/tree_sitter_javascript_binding.node")
    for source, target, mode in [
        ("kaze-linux", "usr/bin/kaze-linux", 0o755),
        ("kaze-linux.desktop", "usr/share/applications/kaze-linux.desktop", 0o644),
        ("assets/daban-icon-48.png", "usr/share/icons/hicolor/48x48/apps/kaze-linux.png", 0o644),
        ("assets/daban-icon-64.png", "usr/share/icons/hicolor/64x64/apps/kaze-linux.png", 0o644),
        ("assets/daban-icon-128.png", "usr/share/icons/hicolor/128x128/apps/kaze-linux.png", 0o644),
        ("assets/daban-icon-256.png", "usr/share/icons/hicolor/256x256/apps/kaze-linux.png", 0o644),
        ("assets/daban-icon-512.png", "usr/share/icons/hicolor/512x512/apps/kaze-linux.png", 0o644),
        ("assets/daban-icon-512.png", "opt/kaze-linux/resources/daban-icon-512.png", 0o644),
        ("assets/daban-desktop-wallpaper.png", "usr/share/backgrounds/intovibe/daban-desktop-wallpaper.png", 0o644),
        ("pin_dock.py", "opt/kaze-linux/pin-dock.py", 0o755),
        ("setup_desktop.py", "opt/kaze-linux/setup-desktop.py", 0o755),
        ("apparmor", "etc/apparmor.d/kaze-linux", 0o644),
        ("postinst", "DEBIAN/postinst", 0o755),
        ("prerm", "DEBIAN/prerm", 0o755),
    ]:
        dest = root / target
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(HERE / source, dest)
        dest.chmod(mode)
    (root / "DEBIAN/control").write_text(f"""Package: kaze-linux
Version: {VERSION}
Architecture: amd64
Section: web
Priority: optional
Maintainer: Kaze Linux contributors <noreply@users.noreply.github.com>
Depends: libasound2t64, libatk-bridge2.0-0t64, libatspi2.0-0t64, libc6, libcairo2, libcups2t64, libdbus-1-3, libdrm2, libgbm1, libgtk-3-0t64, libnotify4, libnss3, libsecret-1-0, libxss1, libxtst6, libxkbcommon0, libxrandr2, xdg-utils
Description: Experimental local Linux launcher for Kaze {KAZE}
 Uses the upstream Kaze application archive with Electron {ELECTRON}.
""")
    # Package directories must be traversable even with a private build umask.
    for path in [root, *root.rglob("*")]:
        if path.is_dir():
            path.chmod(0o755)
    (root / "DEBIAN/control").chmod(0o644)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path.home() / ".cache/kaze-linux")
    parser.add_argument("--output", type=Path, default=Path.cwd() / PACKAGE)
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    kaze = get_source(args.cache, KAZE_ZIP)
    electron = get_source(args.cache, ELECTRON_ZIP)
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp) / "package"
        stage(root, kaze, electron)
        # Root ownership in the deb without executing downloaded code as root.
        subprocess.run(["dpkg-deb", "--root-owner-group", "-Zxz", "-z2",
                        "--build", str(root), str(args.output.resolve())], check=True)


if __name__ == "__main__":
    main()
