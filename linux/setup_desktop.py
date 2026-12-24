#!/usr/bin/env python3
"""Idempotently configure the Intovibe Daban (搭班) XFCE4 wallpaper, icon theme, GTK3 stylesheet, and desktop grid layout."""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import shutil
import subprocess
import tempfile
import time
import xml.etree.ElementTree as ET

from daban_desktop_theme import DABAN_GTK3_CSS, GTK3_BEGIN_MARKER, GTK3_END_MARKER

DEFAULT_WALLPAPER = Path("/usr/share/backgrounds/intovibe/daban-desktop-wallpaper.png")
DABAN_ICON_THEME_NAME = "Daban"
DABAN_GTK_THEME_NAME = "Adwaita"
DABAN_UI_FONT_NAME = "Noto Sans CJK SC 10"
DABAN_MONO_FONT_NAME = "Noto Sans Mono CJK SC 10"
# Exact Intovibe Paper #F2EAD5 = RGB(242, 234, 213) normalized to [0.0, 1.0] for xfdesktop rgba1
PAPER_RGBA = ("0.949020", "0.917647", "0.835294", "1.000000")
IMAGE_STYLE_SCALED = 4
COLOR_STYLE_SOLID = 0
DEFAULT_MONITORS = ("monitorVNC-0", "monitor0")
DEFAULT_WORKSPACES = ("workspace0", "workspace1", "workspace2", "workspace3")

DABAN_DESKTOP_SHORTCUT = """[Desktop Entry]
Version=1.0
Type=Application
Name=搭班浏览器
Comment=使用搭班浏览器浏览网页与人机协作
Exec=/usr/bin/daban-browser %U
TryExec=/usr/bin/daban-browser
Icon=daban-browser
Categories=Network;WebBrowser;
Terminal=false
StartupNotify=true
StartupWMClass=daban-browser
"""


def log(msg: str) -> None:
    print(f"[daban-setup-desktop] {msg}", flush=True)


def discover_users(explicit_user: str | None) -> list[pwd.struct_passwd]:
    if explicit_user:
        return [pwd.getpwnam(explicit_user)]
    names: list[str] = []
    for candidate in ("intovibe", os.environ.get("SUDO_USER", "")):
        if candidate and candidate not in ("root", "agent", "intovibe-daemon") and candidate not in names:
            names.append(candidate)
    entries: list[pwd.struct_passwd] = []
    for name in names:
        try:
            pw = pwd.getpwnam(name)
        except KeyError:
            continue
        if Path(pw.pw_dir).is_dir():
            entries.append(pw)
    return entries


def chown_path(path: Path, uid: int, gid: int) -> None:
    if os.geteuid() == 0:
        os.chown(path, uid, gid, follow_symlinks=False)


def chown_tree(root: Path, uid: int, gid: int) -> None:
    if os.geteuid() != 0 or not root.exists():
        return
    os.chown(root, uid, gid, follow_symlinks=False)
    if root.is_dir() and not root.is_symlink():
        for p in root.rglob("*"):
            os.chown(p, uid, gid, follow_symlinks=False)


def ensure_dir(path: Path, mode: int, uid: int, gid: int, stop_at: Path) -> None:
    missing: list[Path] = []
    cur = path
    while cur != stop_at and not cur.exists():
        missing.append(cur)
        if cur.parent == cur:
            break
        cur = cur.parent
    for directory in reversed(missing):
        directory.mkdir(mode=mode, exist_ok=True)
        directory.chmod(mode)
        chown_path(directory, uid, gid)


def atomic_write_text(dest: Path, content: str, mode: int, uid: int, gid: int, home: Path) -> None:
    ensure_dir(dest.parent, 0o700, uid, gid, home)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=dest.parent, delete=False) as tf:
        tmp_path = Path(tf.name)
        tf.write(content)
    tmp_path.chmod(mode)
    chown_path(tmp_path, uid, gid)
    tmp_path.replace(dest)


def migrate_legacy_browser_profile(pw: pwd.struct_passwd) -> None:
    """Preserve cookies/logins & kaze-mcp launcher compatibility across kaze-linux / Kite -> daban-browser."""
    home = Path(pw.pw_dir)
    cfg = home / ".config"
    legacy_dir = cfg / "kaze-linux"
    kite_dir = cfg / "Kite"
    daban_dir = cfg / "daban-browser"

    if legacy_dir.exists() and not legacy_dir.is_symlink() and not daban_dir.exists():
        shutil.move(str(legacy_dir), str(daban_dir))
        os.symlink("daban-browser", legacy_dir)
        chown_path(legacy_dir, pw.pw_uid, pw.pw_gid)
        log(f"migrated browser profile {legacy_dir} -> {daban_dir} with compatibility symlink")
    elif daban_dir.is_dir() and not legacy_dir.exists() and not legacy_dir.is_symlink():
        os.symlink("daban-browser", legacy_dir)
        chown_path(legacy_dir, pw.pw_uid, pw.pw_gid)

    target_profile = daban_dir if daban_dir.is_dir() else (legacy_dir if legacy_dir.is_dir() else None)

    # Fold any split ~/.config/Kite profile created by older builds into daban-browser
    if kite_dir.is_dir() and not kite_dir.is_symlink() and target_profile is not None:
        p_sess = target_profile / "session.json"
        k_sess = kite_dir / "session.json"
        if p_sess.is_file() and k_sess.is_file():
            try:
                s1 = json.loads(p_sess.read_text(encoding="utf-8"))
                s2 = json.loads(k_sess.read_text(encoding="utf-8"))
                w1 = s1.setdefault("windows", [{"tabs": [], "activeIndex": 0}])[0]
                existing_urls = {t.get("url") for t in w1.get("tabs", [])}
                added = 0
                for w in s2.get("windows", []):
                    for t in w.get("tabs", []):
                        u = t.get("url")
                        if u and u not in existing_urls:
                            w1.setdefault("tabs", []).append(t)
                            existing_urls.add(u)
                            added += 1
                if added:
                    atomic_write_text(p_sess, json.dumps(s1, indent=2), 0o644, pw.pw_uid, pw.pw_gid, home)
            except Exception:
                pass
        bak = cfg / "Kite.bak-legacy"
        if not bak.exists():
            shutil.move(str(kite_dir), str(bak))
        else:
            shutil.rmtree(kite_dir, ignore_errors=True)
        os.symlink("daban-browser", kite_dir)
        chown_path(kite_dir, pw.pw_uid, pw.pw_gid)
    elif daban_dir.is_dir() and not kite_dir.exists() and not kite_dir.is_symlink():
        os.symlink("daban-browser", kite_dir)
        chown_path(kite_dir, pw.pw_uid, pw.pw_gid)

    if target_profile is None:
        return

    # In split-account workstations (intovibe-daemon in group intovibe), allow group traverse to stat bin/kaze-mcp
    try:
        pwd.getpwnam("intovibe-daemon")
        for d in (cfg, target_profile):
            if d.is_dir() and not d.is_symlink():
                d.chmod(d.stat().st_mode | 0o050)
    except KeyError:
        pass

    bin_dir = target_profile / "bin"
    if not bin_dir.is_dir():
        return

    for name in ("daban-mcp", "kaze-mcp"):
        lp = bin_dir / name
        if lp.is_file() and not lp.is_symlink():
            txt = lp.read_text(encoding="utf-8", errors="replace")
            updated = txt.replace("/opt/kaze-linux/kaze", "/opt/daban-browser/daban-browser")
            if updated != txt:
                atomic_write_text(lp, updated, 0o755, pw.pw_uid, pw.pw_gid, home)

    daban_mcp = bin_dir / "daban-mcp"
    kaze_mcp = bin_dir / "kaze-mcp"
    if daban_mcp.is_file() and not kaze_mcp.exists():
        shutil.copy2(daban_mcp, kaze_mcp)
        kaze_mcp.chmod(0o755)
        chown_path(kaze_mcp, pw.pw_uid, pw.pw_gid)
    elif kaze_mcp.is_file() and not daban_mcp.exists():
        shutil.copy2(kaze_mcp, daban_mcp)
        daban_mcp.chmod(0o755)
        chown_path(daban_mcp, pw.pw_uid, pw.pw_gid)
    chown_tree(bin_dir, pw.pw_uid, pw.pw_gid)


def sync_gtk3_css(pw: pwd.struct_passwd, action: str) -> bool:
    home = Path(pw.pw_dir)
    gtk_dir = home / ".config/gtk-3.0"
    css_path = gtk_dir / "gtk.css"

    if action == "check":
        if not css_path.is_file():
            return False
        text = css_path.read_text(encoding="utf-8", errors="replace")
        return GTK3_BEGIN_MARKER in text and GTK3_END_MARKER in text

    existing = css_path.read_text(encoding="utf-8", errors="replace") if css_path.is_file() else ""
    pattern = re.compile(
        re.escape(GTK3_BEGIN_MARKER) + r".*?" + re.escape(GTK3_END_MARKER) + r"\n?",
        flags=re.S,
    )
    block = DABAN_GTK3_CSS.strip() + "\n"
    if pattern.search(existing):
        new_css = pattern.sub(block, existing, count=1)
    else:
        sep = "\n\n" if existing.strip() else ""
        new_css = existing.rstrip() + sep + block if existing.strip() else block

    if new_css != existing or not css_path.is_file():
        atomic_write_text(css_path, new_css, 0o644, pw.pw_uid, pw.pw_gid, home)

    settings_ini = gtk_dir / "settings.ini"
    ini_text = (
        "[Settings]\n"
        f"gtk-theme-name={DABAN_GTK_THEME_NAME}\n"
        f"gtk-icon-theme-name={DABAN_ICON_THEME_NAME}\n"
        f"gtk-font-name={DABAN_UI_FONT_NAME}\n"
    )
    existing_ini = settings_ini.read_text(encoding="utf-8", errors="replace") if settings_ini.is_file() else ""
    if existing_ini != ini_text:
        atomic_write_text(settings_ini, ini_text, 0o644, pw.pw_uid, pw.pw_gid, home)
    return True


def find_live_xfce_env(uid: int) -> dict[str, str] | None:
    if not shutil.which("xfconf-query"):
        return None
    proc_root = Path("/proc")
    if not proc_root.is_dir():
        return None
    for target_comm in ("xfdesktop", "xfce4-panel", "xfconfd", "xfce4-session"):
        for entry in proc_root.iterdir():
            if not entry.name.isdigit():
                continue
            try:
                st = entry.stat()
                if st.st_uid != uid:
                    continue
                comm = (entry / "comm").read_text(encoding="utf-8", errors="ignore").strip()
                if comm != target_comm:
                    continue
                raw_env = (entry / "environ").read_bytes().split(b"\x00")
            except OSError:
                continue
            env_map: dict[str, str] = {}
            for pair in raw_env:
                if b"=" in pair:
                    k, v = pair.split(b"=", 1)
                    env_map[k.decode("utf-8", "ignore")] = v.decode("utf-8", "ignore")
            dbus_addr = env_map.get("DBUS_SESSION_BUS_ADDRESS", "")
            if dbus_addr:
                return {
                    "DBUS_SESSION_BUS_ADDRESS": dbus_addr,
                    "DISPLAY": env_map.get("DISPLAY", ":10"),
                    "XDG_CONFIG_HOME": env_map.get("XDG_CONFIG_HOME", ""),
                    "XDG_RUNTIME_DIR": env_map.get("XDG_RUNTIME_DIR", ""),
                }
    return None


def _user_env(pw: pwd.struct_passwd, extra_env: dict[str, str]) -> dict[str, str]:
    env = {
        "HOME": pw.pw_dir,
        "USER": pw.pw_name,
        "LOGNAME": pw.pw_name,
        "PATH": "/usr/local/bin:/usr/bin:/bin",
        "LANG": "C.UTF-8",
        "LC_ALL": "C.UTF-8",
        "XDG_CONFIG_HOME": extra_env.get("XDG_CONFIG_HOME") or str(Path(pw.pw_dir) / ".config"),
        "XDG_DATA_HOME": str(Path(pw.pw_dir) / ".local/share"),
    }
    for k in ("DBUS_SESSION_BUS_ADDRESS", "DISPLAY", "XDG_RUNTIME_DIR"):
        if extra_env.get(k):
            env[k] = extra_env[k]
    return env


def run_as_user(pw: pwd.struct_passwd, cmd: list[str], extra_env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    env = _user_env(pw, extra_env)
    if os.geteuid() == pw.pw_uid:
        return subprocess.run(cmd, env=env, text=True, capture_output=True, check=False)

    def demote() -> None:
        os.initgroups(pw.pw_name, pw.pw_gid)
        os.setgid(pw.pw_gid)
        os.setuid(pw.pw_uid)

    return subprocess.run(cmd, env=env, text=True, capture_output=True, check=False, preexec_fn=demote)


def spawn_detached_as_user(pw: pwd.struct_passwd, cmd: list[str], extra_env: dict[str, str]) -> None:
    env = _user_env(pw, extra_env)

    def demote() -> None:
        if os.geteuid() != pw.pw_uid:
            os.initgroups(pw.pw_name, pw.pw_gid)
            os.setgid(pw.pw_gid)
            os.setuid(pw.pw_uid)

    subprocess.Popen(
        cmd,
        env=env,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
        preexec_fn=demote,
    )


def xfconf_set(
    pw: pwd.struct_passwd, live_env: dict[str, str], channel: str, prop: str, ptype: str, val: str
) -> bool:
    res = run_as_user(pw, ["xfconf-query", "-c", channel, "-p", prop, "-n", "-t", ptype, "-s", val], live_env)
    if res.returncode != 0 and ptype in ("uint", "int"):
        alt = "int" if ptype == "uint" else "uint"
        run_as_user(pw, ["xfconf-query", "-c", channel, "-p", prop, "-r"], live_env)
        res = run_as_user(pw, ["xfconf-query", "-c", channel, "-p", prop, "-n", "-t", alt, "-s", val], live_env)
    return res.returncode == 0


def wrap_custom_png_in_squircle(png_path: Path, out_svg_path: Path, uid: int, gid: int, home: Path) -> bool:
    if not png_path.is_file():
        return False
    raw = png_path.read_bytes()
    if raw[:8] != b"\x89PNG\r\n\x1a\n":
        return False
    b64 = base64.b64encode(raw).decode("ascii")
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
        '  <defs><clipPath id="avatarClip"><circle cx="32" cy="32" r="18.5"/></clipPath></defs>\n'
        '  <rect x="5" y="6.5" width="54" height="54" rx="13" fill="#2A2620" fill-opacity="0.09"/>\n'
        '  <rect x="5" y="5" width="54" height="54" rx="13" fill="#FAF6EC"/>\n'
        '  <rect x="5.75" y="5.75" width="52.5" height="52.5" rx="12.25" fill="none" stroke="#3D4A36" stroke-opacity="0.20" stroke-width="1.5"/>\n'
        f'  <image href="data:image/png;base64,{b64}" x="13.5" y="13.5" width="37" height="37" preserveAspectRatio="xMidYMid slice" clip-path="url(#avatarClip)"/>\n'
        '  <circle cx="32" cy="32" r="18.5" fill="none" stroke="#3D4A36" stroke-opacity="0.14" stroke-width="1"/>\n'
        "</svg>\n"
    )
    atomic_write_text(out_svg_path, svg, 0o644, uid, gid, home)
    return True


def mark_desktop_trusted(pw: pwd.struct_passwd, desktop_file: Path, live_env: dict[str, str] | None) -> None:
    desktop_file.chmod(0o755)
    chown_path(desktop_file, pw.pw_uid, pw.pw_gid)
    if live_env is not None and shutil.which("gio"):
        digest = hashlib.sha256(desktop_file.read_bytes()).hexdigest()
        run_as_user(
            pw,
            ["gio", "set", "-t", "string", str(desktop_file), "metadata::xfce-exe-checksum", digest],
            live_env,
        )


def desktop_shortcut_priority(entry: Path) -> tuple[int, str]:
    name = entry.name.lower()
    if entry.suffix.lower() == ".desktop":
        if "daban-browser" in name:
            return (0, name)
        if "doubao" in name:
            return (1, name)
        if "phone" in name or "mesh" in name:
            return (2, name)
        if "tailscale" in name or "vpn" in name:
            return (3, name)
        return (4, name)
    if entry.is_dir():
        return (5, name)
    return (6, name)


def build_desktop_grid_rc(home: Path, desktop_dir: Path) -> str:
    """Arrange desktop icons in a clean top-to-bottom left-column grid (max 7 rows per column)."""
    visible_entries = [p for p in desktop_dir.iterdir() if not p.name.startswith(".")]
    ordered_entries = sorted(visible_entries, key=desktop_shortcut_priority)

    items: list[str] = [str(home)] + [str(p) for p in ordered_entries]
    max_rows = 7
    blocks = ["[xfdesktop-version-4.10.3+-rcfile_format]\n4.10.3+=true\n"]
    for idx, key in enumerate(items):
        col = idx // max_rows
        row = idx % max_rows
        blocks.append(f"[{key}]\nrow={row}\ncol={col}\n")
    return "\n".join(blocks)


def organize_desktop_shortcuts_and_grid(pw: pwd.struct_passwd, live_env: dict[str, str] | None) -> None:
    home = Path(pw.pw_dir)
    desktop_dir = home / "Desktop"
    if not desktop_dir.is_dir():
        return

    # 1. Ensure primary Daban Browser shortcut on Desktop & clean stale kaze-linux.desktop
    stale_kaze = desktop_dir / "kaze-linux.desktop"
    if stale_kaze.is_file():
        stale_kaze.unlink(missing_ok=True)
    daban_shortcut = desktop_dir / "daban-browser.desktop"
    atomic_write_text(daban_shortcut, DABAN_DESKTOP_SHORTCUT, 0o755, pw.pw_uid, pw.pw_gid, home)

    # 2. Wrap raw circular PNG icons (e.g. doubao-work-web) inside matching Daban squircle card
    for df in sorted(desktop_dir.glob("*.desktop")):
        text = df.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"^Icon=(/.+\.png)\s*$", text, flags=re.M)
        if m:
            raw_png = Path(m.group(1).strip())
            wrapped_svg = home / ".local/share/icons" / f"daban-{df.stem}.svg"
            if wrap_custom_png_in_squircle(raw_png, wrapped_svg, pw.pw_uid, pw.pw_gid, home):
                new_text = re.sub(r"^Icon=.*$", f"Icon={wrapped_svg}", text, count=1, flags=re.M)
                if new_text != text:
                    atomic_write_text(df, new_text, 0o755, pw.pw_uid, pw.pw_gid, home)
        mark_desktop_trusted(pw, df, live_env)

    # 3. Stop xfdesktop briefly if running so its shutdown flush does not clobber new grid rc, write rc, respawn
    was_running = False
    if live_env is not None and shutil.which("xfdesktop"):
        for entry in Path("/proc").iterdir():
            if entry.name.isdigit():
                try:
                    if entry.stat().st_uid == pw.pw_uid and (entry / "comm").read_text().strip() == "xfdesktop":
                        was_running = True
                        break
                except OSError:
                    continue
        if was_running:
            run_as_user(pw, ["xfdesktop", "--quit"], live_env)
            for _ in range(25):
                still = False
                for entry in Path("/proc").iterdir():
                    if entry.name.isdigit():
                        try:
                            if entry.stat().st_uid == pw.pw_uid and (entry / "comm").read_text().strip() == "xfdesktop":
                                still = True
                                break
                        except OSError:
                            continue
                if not still:
                    break
                time.sleep(0.08)

    xfce_desktop_cfg = home / ".config/xfce4/desktop"
    ensure_dir(xfce_desktop_cfg, 0o700, pw.pw_uid, pw.pw_gid, home)
    rc_content = build_desktop_grid_rc(home, desktop_dir)
    rc_files = [p for p in xfce_desktop_cfg.glob("icons.screen0*.rc") if not p.is_symlink()]
    if not rc_files:
        rc_files = [xfce_desktop_cfg / "icons.screen0-1904x1037.rc"]
    for rc_file in rc_files:
        atomic_write_text(rc_file, rc_content, 0o644, pw.pw_uid, pw.pw_gid, home)
    latest_link = xfce_desktop_cfg / "icons.screen.latest.rc"
    if not latest_link.exists() and rc_files:
        try:
            os.symlink(str(rc_files[0]), latest_link)
            chown_path(latest_link, pw.pw_uid, pw.pw_gid)
        except OSError:
            pass

    if was_running and live_env is not None:
        spawn_detached_as_user(pw, ["xfdesktop"], live_env)
        time.sleep(0.4)


def collect_workspace_prefixes(prop_lines: list[str]) -> list[str]:
    prefixes: set[str] = set()
    for raw in prop_lines:
        p = raw.strip()
        parts = [seg for seg in p.split("/") if seg]
        if len(parts) >= 5 and parts[0] == "backdrop" and parts[1].startswith("screen") and parts[3].startswith("workspace"):
            prefixes.add("/" + "/".join(parts[:4]))
    for mon in DEFAULT_MONITORS:
        for ws in DEFAULT_WORKSPACES:
            prefixes.add(f"/backdrop/screen0/{mon}/{ws}")
    return sorted(prefixes)


def operate_live_xfconf(
    pw: pwd.struct_passwd, live_env: dict[str, str], action: str, wallpaper: Path
) -> bool | None:
    list_res = run_as_user(pw, ["xfconf-query", "-c", "xfce4-desktop", "-l"], live_env)
    if list_res.returncode != 0 and action == "check":
        return False
    prop_lines = list_res.stdout.splitlines() if list_res.returncode == 0 else []
    prefixes = collect_workspace_prefixes(prop_lines)
    wp_str = str(wallpaper)

    if action == "check":
        checked = 0
        for pfx in prefixes:
            if not pfx.endswith("/workspace0"):
                continue
            r = run_as_user(pw, ["xfconf-query", "-c", "xfce4-desktop", "-p", f"{pfx}/last-image"], live_env)
            if r.returncode == 0:
                checked += 1
                if r.stdout.strip() != wp_str:
                    return False
        if checked == 0:
            return False
        ir = run_as_user(pw, ["xfconf-query", "-c", "xsettings", "-p", "/Net/IconThemeName"], live_env)
        if ir.returncode != 0 or ir.stdout.strip() != DABAN_ICON_THEME_NAME:
            return False
        return sync_gtk3_css(pw, "check")

    # 1. Apply Daban Icon Theme, GTK base theme & clean Noto Sans CJK SC UI font via live xsettings
    if not xfconf_set(pw, live_env, "xsettings", "/Net/IconThemeName", "string", DABAN_ICON_THEME_NAME):
        return None
    xfconf_set(pw, live_env, "xsettings", "/Net/ThemeName", "string", DABAN_GTK_THEME_NAME)
    xfconf_set(pw, live_env, "xsettings", "/Gtk/FontName", "string", DABAN_UI_FONT_NAME)
    xfconf_set(pw, live_env, "xsettings", "/Gtk/MonospaceFontName", "string", DABAN_MONO_FONT_NAME)

    # 2. Apply Wallpaper & Paper #F2EAD5 backdrop across all workspaces
    for pfx in prefixes:
        for cmd in (
            ["xfconf-query", "-c", "xfce4-desktop", "-p", f"{pfx}/last-image", "-n", "-t", "string", "-s", wp_str],
            ["xfconf-query", "-c", "xfce4-desktop", "-p", f"{pfx}/image-path", "-n", "-t", "string", "-s", wp_str],
            ["xfconf-query", "-c", "xfce4-desktop", "-p", f"{pfx}/image-show", "-n", "-t", "bool", "-s", "true"],
            [
                "xfconf-query",
                "-c",
                "xfce4-desktop",
                "-p",
                f"{pfx}/image-style",
                "-n",
                "-t",
                "int",
                "-s",
                str(IMAGE_STYLE_SCALED),
            ],
            [
                "xfconf-query",
                "-c",
                "xfce4-desktop",
                "-p",
                f"{pfx}/color-style",
                "-n",
                "-t",
                "int",
                "-s",
                str(COLOR_STYLE_SOLID),
            ],
            [
                "xfconf-query",
                "-c",
                "xfce4-desktop",
                "-p",
                f"{pfx}/rgba1",
                "-n",
                "--force-array",
                "-t",
                "double",
                "-s",
                PAPER_RGBA[0],
                "-t",
                "double",
                "-s",
                PAPER_RGBA[1],
                "-t",
                "double",
                "-s",
                PAPER_RGBA[2],
                "-t",
                "double",
                "-s",
                PAPER_RGBA[3],
            ],
        ):
            res = run_as_user(pw, cmd, live_env)
            if res.returncode != 0:
                return None

    # 3. Configure clean Desktop Icon View (hide raw / filesystem, trash & removable clutter; crisp 48px icons)
    xfconf_set(pw, live_env, "xfce4-desktop", "/desktop-icons/style", "int", "2")
    xfconf_set(pw, live_env, "xfce4-desktop", "/desktop-icons/icon-size", "uint", "48")
    xfconf_set(pw, live_env, "xfce4-desktop", "/desktop-icons/tooltip-size", "double", "64.0")
    xfconf_set(pw, live_env, "xfce4-desktop", "/desktop-icons/file-icons/show-home", "bool", "true")
    xfconf_set(pw, live_env, "xfce4-desktop", "/desktop-icons/file-icons/show-filesystem", "bool", "false")
    xfconf_set(pw, live_env, "xfce4-desktop", "/desktop-icons/file-icons/show-trash", "bool", "false")
    xfconf_set(pw, live_env, "xfce4-desktop", "/desktop-icons/file-icons/show-removable", "bool", "false")

    # 4. Write GTK3 CSS, organize desktop shortcuts & grid, and reload xfdesktop + xfce4-panel
    sync_gtk3_css(pw, "apply")
    organize_desktop_shortcuts_and_grid(pw, live_env)
    if shutil.which("xfce4-panel"):
        run_as_user(pw, ["xfce4-panel", "-r"], live_env)

    log(f"applied Daban desktop wallpaper, icon theme ({DABAN_ICON_THEME_NAME}), GTK3 theme, and grid layout for {pw.pw_name}")
    return True


def ensure_prop(parent: ET.Element, name: str, ptype: str = "empty", value: str | None = None) -> ET.Element:
    for child in parent.findall("./property"):
        if child.attrib.get("name") == name:
            child.attrib["type"] = ptype
            if value is None:
                child.attrib.pop("value", None)
            else:
                child.attrib["value"] = value
            return child
    attrs = {"name": name, "type": ptype}
    if value is not None:
        attrs["value"] = value
    return ET.SubElement(parent, "property", attrs)


def sync_xsettings_xml(xsettings_xml: Path, action: str, uid: int, gid: int, home: Path) -> bool:
    if not xsettings_xml.is_file():
        if action == "check":
            return False
        root = ET.Element("channel", {"name": "xsettings", "version": "1.0"})
        tree = ET.ElementTree(root)
    else:
        tree = ET.parse(xsettings_xml)
        root = tree.getroot()

    net_el = root.find("./property[@name='Net']")
    if action == "check":
        if net_el is None:
            return False
        icon_el = net_el.find("./property[@name='IconThemeName']")
        return icon_el is not None and icon_el.attrib.get("value") == DABAN_ICON_THEME_NAME

    net_el = ensure_prop(root, "Net", "empty")
    ensure_prop(net_el, "IconThemeName", "string", DABAN_ICON_THEME_NAME)
    ensure_prop(net_el, "ThemeName", "string", DABAN_GTK_THEME_NAME)
    gtk_el = ensure_prop(root, "Gtk", "empty")
    ensure_prop(gtk_el, "FontName", "string", DABAN_UI_FONT_NAME)
    ensure_prop(gtk_el, "MonospaceFontName", "string", DABAN_MONO_FONT_NAME)

    ET.indent(tree, space="  ")
    ensure_dir(xsettings_xml.parent, 0o700, uid, gid, home)
    with tempfile.NamedTemporaryFile("wb", dir=xsettings_xml.parent, delete=False) as tf:
        tmp_path = Path(tf.name)
        tf.write(b'<?xml version="1.0" encoding="UTF-8"?>\n\n')
        tree.write(tf, encoding="utf-8", xml_declaration=False)
        tf.write(b"\n")
    tmp_path.chmod(0o644)
    chown_path(tmp_path, uid, gid)
    tmp_path.replace(xsettings_xml)
    return True


def operate_xml_file(xml_path: Path, action: str, wallpaper: Path, uid: int, gid: int, home: Path) -> bool:
    wp_str = str(wallpaper)
    if not xml_path.is_file():
        if action == "check":
            return False
        root = ET.Element("channel", {"name": "xfce4-desktop", "version": "1.0"})
        tree = ET.ElementTree(root)
    else:
        tree = ET.parse(xml_path)
        root = tree.getroot()

    backdrop = root.find("./property[@name='backdrop']")
    if action == "check":
        if backdrop is None:
            return False
        screen0 = backdrop.find("./property[@name='screen0']")
        if screen0 is None:
            return False
        checked = 0
        for mon_el in screen0.findall("./property"):
            ws0 = mon_el.find("./property[@name='workspace0']")
            if ws0 is None:
                continue
            li = ws0.find("./property[@name='last-image']")
            if li is None or li.attrib.get("value") != wp_str:
                return False
            checked += 1
        return checked > 0

    backdrop = ensure_prop(root, "backdrop", "empty")
    screen0 = ensure_prop(backdrop, "screen0", "empty")

    monitors = {el.attrib.get("name", "") for el in screen0.findall("./property") if el.attrib.get("name", "").startswith("monitor")}
    monitors.update(DEFAULT_MONITORS)

    for mon in sorted(monitors):
        mon_el = ensure_prop(screen0, mon, "empty")
        workspaces = {
            el.attrib.get("name", "")
            for el in mon_el.findall("./property")
            if el.attrib.get("name", "").startswith("workspace")
        }
        workspaces.update(DEFAULT_WORKSPACES)
        for ws in sorted(workspaces):
            ws_el = ensure_prop(mon_el, ws, "empty")
            ensure_prop(ws_el, "last-image", "string", wp_str)
            ensure_prop(ws_el, "image-path", "string", wp_str)
            ensure_prop(ws_el, "image-show", "bool", "true")
            ensure_prop(ws_el, "image-style", "int", str(IMAGE_STYLE_SCALED))
            ensure_prop(ws_el, "color-style", "int", str(COLOR_STYLE_SOLID))
            rgba_el = ensure_prop(ws_el, "rgba1", "array")
            for v in list(rgba_el):
                rgba_el.remove(v)
            for comp in PAPER_RGBA:
                ET.SubElement(rgba_el, "value", {"type": "double", "value": comp})

    desktop_icons = ensure_prop(root, "desktop-icons", "empty")
    ensure_prop(desktop_icons, "style", "int", "2")
    ensure_prop(desktop_icons, "icon-size", "uint", "48")
    ensure_prop(desktop_icons, "tooltip-size", "double", "64.0")
    file_icons = ensure_prop(desktop_icons, "file-icons", "empty")
    ensure_prop(file_icons, "show-home", "bool", "true")
    ensure_prop(file_icons, "show-filesystem", "bool", "false")
    ensure_prop(file_icons, "show-trash", "bool", "false")
    ensure_prop(file_icons, "show-removable", "bool", "false")

    ET.indent(tree, space="  ")
    ensure_dir(xml_path.parent, 0o700, uid, gid, home)
    with tempfile.NamedTemporaryFile("wb", dir=xml_path.parent, delete=False) as tf:
        tmp_path = Path(tf.name)
        tf.write(b'<?xml version="1.0" encoding="UTF-8"?>\n\n')
        tree.write(tf, encoding="utf-8", xml_declaration=False)
        tf.write(b"\n")
    tmp_path.chmod(0o644)
    chown_path(tmp_path, uid, gid)
    tmp_path.replace(xml_path)
    log(f"applied Daban desktop configuration via XFCE XML ({xml_path})")
    return True


def process_user(pw: pwd.struct_passwd, action: str, wallpaper: Path) -> bool:
    if action != "check":
        migrate_legacy_browser_profile(pw)

    if not wallpaper.is_file():
        log(f"wallpaper file missing: {wallpaper}")
        return False
    home = Path(pw.pw_dir)
    if (
        not shutil.which("xfdesktop")
        and not (home / ".config/xfce4").is_dir()
        and not Path("/etc/xdg/xfce4").is_dir()
    ):
        log(f"no XFCE desktop environment detected for {pw.pw_name}; skipping")
        return action != "check"

    live_env = find_live_xfce_env(pw.pw_uid)
    if live_env is not None:
        live_res = operate_live_xfconf(pw, live_env, action, wallpaper)
        if live_res is not None:
            return live_res

    xml_dir = home / ".config/xfce4/xfconf/xfce-perchannel-xml"
    xml_path = xml_dir / "xfce4-desktop.xml"
    xsettings_path = xml_dir / "xsettings.xml"
    if action == "check":
        return (
            operate_xml_file(xml_path, "check", wallpaper, pw.pw_uid, pw.pw_gid, home)
            and sync_xsettings_xml(xsettings_path, "check", pw.pw_uid, pw.pw_gid, home)
            and sync_gtk3_css(pw, "check")
        )

    ok1 = operate_xml_file(xml_path, "apply", wallpaper, pw.pw_uid, pw.pw_gid, home)
    ok2 = sync_xsettings_xml(xsettings_path, "apply", pw.pw_uid, pw.pw_gid, home)
    ok3 = sync_gtk3_css(pw, "apply")
    organize_desktop_shortcuts_and_grid(pw, None)
    return ok1 and ok2 and ok3


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--action", choices=("apply", "check"), default="apply")
    parser.add_argument("--user", default=None, help="Target Linux desktop username")
    parser.add_argument("--wallpaper", type=Path, default=DEFAULT_WALLPAPER, help="Path to wallpaper PNG")
    parser.add_argument("--xml", type=Path, default=None, help="Explicit xfce4-desktop.xml path (for offline/testing)")
    args = parser.parse_args()

    if args.xml is not None:
        if args.action == "check" and not args.wallpaper.is_file():
            return 1
        ok = operate_xml_file(args.xml, args.action, args.wallpaper, os.geteuid(), os.getegid(), args.xml.parent)
        return 0 if ok else 1

    users = discover_users(args.user)
    if not users:
        return 0 if args.action != "check" else 1
    results = [process_user(pw, args.action, args.wallpaper) for pw in users]
    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
