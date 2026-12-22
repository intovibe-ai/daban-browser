#!/usr/bin/env python3
"""Idempotently configure the Intovibe (搭班) XFCE4 desktop wallpaper & Paper (#F2EAD5) backdrop."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import pwd
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET

DEFAULT_WALLPAPER = Path("/usr/share/backgrounds/intovibe/daban-desktop-wallpaper.png")
# Exact Intovibe Paper #F2EAD5 = RGB(242, 234, 213) normalized to [0.0, 1.0] for xfdesktop rgba1
PAPER_RGBA = ("0.949020", "0.917647", "0.835294", "1.000000")
# XFCE xfdesktop image-style: 4 = Scaled (preserves 16:9 aspect ratio without cropping; margins blend into #F2EAD5)
IMAGE_STYLE_SCALED = 4
COLOR_STYLE_SOLID = 0
DEFAULT_MONITORS = ("monitorVNC-0", "monitor0")
DEFAULT_WORKSPACES = ("workspace0", "workspace1", "workspace2", "workspace3")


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
        os.chown(path, uid, gid)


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


def run_as_user(pw: pwd.struct_passwd, cmd: list[str], extra_env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    env = {
        "HOME": pw.pw_dir,
        "USER": pw.pw_name,
        "LOGNAME": pw.pw_name,
        "PATH": "/usr/local/bin:/usr/bin:/bin",
        "XDG_CONFIG_HOME": extra_env.get("XDG_CONFIG_HOME") or str(Path(pw.pw_dir) / ".config"),
    }
    for k in ("DBUS_SESSION_BUS_ADDRESS", "DISPLAY", "XDG_RUNTIME_DIR"):
        if extra_env.get(k):
            env[k] = extra_env[k]

    if os.geteuid() == pw.pw_uid:
        return subprocess.run(cmd, env=env, text=True, capture_output=True, check=False)

    def demote() -> None:
        os.initgroups(pw.pw_name, pw.pw_gid)
        os.setgid(pw.pw_gid)
        os.setuid(pw.pw_uid)

    return subprocess.run(cmd, env=env, text=True, capture_output=True, check=False, preexec_fn=demote)


def collect_workspace_prefixes(prop_lines: list[str]) -> list[str]:
    prefixes: set[str] = set()
    for raw in prop_lines:
        p = raw.strip()
        parts = [seg for seg in p.split("/") if seg]
        # Match /backdrop/screen0/<monitor>/<workspace>/<leaf>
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
        return checked > 0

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

    if shutil.which("xfdesktop"):
        run_as_user(pw, ["xfdesktop", "--reload"], live_env)
    log(f"applied Daban desktop wallpaper ({wp_str}) to live XFCE session for {pw.pw_name}")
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
    log(f"applied Daban desktop wallpaper ({wp_str}) via XFCE desktop XML ({xml_path})")
    return True


def process_user(pw: pwd.struct_passwd, action: str, wallpaper: Path) -> bool:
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
    xml_path = home / ".config/xfce4/xfconf/xfce-perchannel-xml/xfce4-desktop.xml"
    return operate_xml_file(xml_path, action, wallpaper, pw.pw_uid, pw.pw_gid, home)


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
