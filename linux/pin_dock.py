#!/usr/bin/env python3
"""Idempotently pin or unpin Daban Browser (搭班浏览器) on the XFCE4 bottom dock (panel-2)."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import pwd
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET

DESKTOP_ID = "daban-browser.desktop"
SYSTEM_DESKTOP = Path("/usr/share/applications") / DESKTOP_ID
DEFAULT_PANEL_XML = Path("/etc/xdg/xfce4/panel/default.xml")

FALLBACK_DESKTOP_CONTENT = """[Desktop Entry]
Version=1.0
Type=Application
Name=Daban Browser
Name[zh_CN]=搭班浏览器
Comment=Browse the web with Daban Browser
Comment[zh_CN]=使用搭班浏览器浏览网页与人机协作
Exec=/usr/bin/daban-browser %U
TryExec=/usr/bin/daban-browser
Icon=daban-browser
Categories=Network;WebBrowser;
Terminal=false
StartupNotify=true
StartupWMClass=daban-browser
"""


def log(msg: str) -> None:
    print(f"[daban-pin-dock] {msg}", flush=True)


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


def launcher_desktop_text(source_desktop: Path = SYSTEM_DESKTOP) -> str:
    base = source_desktop.read_text(encoding="utf-8") if source_desktop.is_file() else FALLBACK_DESKTOP_CONTENT
    lines = [ln for ln in base.splitlines() if not ln.startswith("X-XFCE-Source=")]
    lines.append(f"X-XFCE-Source=file://{source_desktop}")
    return "\n".join(lines).strip() + "\n"


def write_launcher_desktop(panel_dir: Path, plugin_id: int, filename: str, uid: int, gid: int, home_dir: Path) -> Path:
    launcher_dir = panel_dir / f"launcher-{plugin_id}"
    ensure_dir(launcher_dir, 0o700, uid, gid, home_dir)
    dest = launcher_dir / filename
    tmp = dest.with_suffix(".tmp")
    tmp.write_text(launcher_desktop_text(), encoding="utf-8")
    tmp.chmod(0o644)
    chown_path(tmp, uid, gid)
    tmp.replace(dest)
    return dest


def desktop_file_is_daban(path: Path) -> bool:
    if path.name == DESKTOP_ID:
        return True
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8", errors="replace")
    return "daban-browser" in text or "Daban Browser" in text or "搭班浏览器" in text


def desktop_file_is_browser(path: Path) -> bool:
    if "web-browser" in path.name or "chrome" in path.name or "chromium" in path.name:
        return True
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8", errors="replace")
    return "WebBrowser" in text or "web-browser" in text or "google-chrome" in text


def choose_insert_index(
    dock_ids: list[int],
    plugin_types: dict[int, str],
    plugin_items: dict[int, list[str]],
    panel_dir: Path,
) -> int:
    for idx, pid in enumerate(dock_ids):
        if plugin_types.get(pid) != "launcher":
            continue
        items = plugin_items.get(pid, [])
        for item in items:
            if desktop_file_is_browser(panel_dir / f"launcher-{pid}" / item):
                return idx + 1
    last_launcher_idx = -1
    for idx, pid in enumerate(dock_ids):
        if plugin_types.get(pid) == "launcher":
            last_launcher_idx = idx
    if last_launcher_idx >= 0:
        return last_launcher_idx + 1
    return len(dock_ids)


def find_live_xfce_env(uid: int) -> dict[str, str] | None:
    if not shutil.which("xfconf-query"):
        return None
    proc_root = Path("/proc")
    if not proc_root.is_dir():
        return None
    for target_comm in ("xfce4-panel", "xfconfd", "xfce4-session"):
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


def parse_xfconf_int_array(output: str) -> list[int]:
    values: list[int] = []
    for line in output.splitlines():
        s = line.strip()
        if s.isdigit():
            values.append(int(s))
    return values


def parse_xfconf_str_array(output: str) -> list[str]:
    values: list[str] = []
    for line in output.splitlines():
        s = line.strip()
        if not s or s.startswith("Value is an array"):
            continue
        values.append(s)
    return values


def operate_live_xfconf(pw: pwd.struct_passwd, live_env: dict[str, str], action: str) -> bool | None:
    """Return bool result on handled live session, or None to fall back to XML."""
    home = Path(pw.pw_dir)
    cfg_root = Path(live_env.get("XDG_CONFIG_HOME") or (home / ".config"))
    panel_dir = cfg_root / "xfce4/panel"

    res = run_as_user(pw, ["xfconf-query", "-c", "xfce4-panel", "-p", "/panels/panel-2/plugin-ids"], live_env)
    if res.returncode != 0:
        return None
    dock_ids = parse_xfconf_int_array(res.stdout)
    if not dock_ids:
        return None

    list_res = run_as_user(pw, ["xfconf-query", "-c", "xfce4-panel", "-l"], live_env)
    if list_res.returncode != 0:
        return None

    all_plugin_ids: set[int] = set(dock_ids)
    for prop in list_res.stdout.splitlines():
        parts = prop.strip().split("/")
        if len(parts) >= 3 and parts[1] == "plugins" and parts[2].startswith("plugin-"):
            suffix = parts[2].removeprefix("plugin-")
            if suffix.isdigit():
                all_plugin_ids.add(int(suffix))

    plugin_types: dict[int, str] = {}
    plugin_items: dict[int, list[str]] = {}
    daban_pids: list[int] = []

    for pid in sorted(all_plugin_ids):
        t_res = run_as_user(pw, ["xfconf-query", "-c", "xfce4-panel", "-p", f"/plugins/plugin-{pid}"], live_env)
        if t_res.returncode == 0:
            ptype = t_res.stdout.strip()
            plugin_types[pid] = ptype
            if ptype == "launcher":
                i_res = run_as_user(
                    pw, ["xfconf-query", "-c", "xfce4-panel", "-p", f"/plugins/plugin-{pid}/items"], live_env
                )
                items = parse_xfconf_str_array(i_res.stdout) if i_res.returncode == 0 else []
                plugin_items[pid] = items
                if any(desktop_file_is_daban(panel_dir / f"launcher-{pid}" / it) for it in items):
                    daban_pids.append(pid)

    if action == "check":
        return any(pid in dock_ids for pid in daban_pids)

    if action == "unpin":
        if not daban_pids:
            return True
        new_dock = [pid for pid in dock_ids if pid not in daban_pids]
        if new_dock != dock_ids and new_dock:
            cmd = ["xfconf-query", "-c", "xfce4-panel", "-p", "/panels/panel-2/plugin-ids", "--force-array"]
            for pid in new_dock:
                cmd.extend(["-t", "int", "-s", str(pid)])
            run_as_user(pw, cmd, live_env)
        for pid in daban_pids:
            run_as_user(pw, ["xfconf-query", "-c", "xfce4-panel", "-p", f"/plugins/plugin-{pid}", "-r", "-R"], live_env)
            shutil.rmtree(panel_dir / f"launcher-{pid}", ignore_errors=True)
        run_as_user(pw, ["xfce4-panel", "-r"], live_env)
        log(f"unpinned Daban Browser from live XFCE dock for {pw.pw_name}")
        return True

    # action == "pin"
    if daban_pids:
        dpid = daban_pids[0]
        item_name = (plugin_items.get(dpid) or [DESKTOP_ID])[0]
        prev_text = ""
        existing_file = panel_dir / f"launcher-{dpid}" / item_name
        if existing_file.is_file():
            prev_text = existing_file.read_text(encoding="utf-8", errors="replace")
        dest = write_launcher_desktop(panel_dir, dpid, item_name, pw.pw_uid, pw.pw_gid, home)
        if dpid in dock_ids:
            if dest.read_text(encoding="utf-8", errors="replace") != prev_text:
                run_as_user(pw, ["xfce4-panel", "-r"], live_env)
            log(f"Daban Browser already pinned on live XFCE dock (plugin-{dpid}) for {pw.pw_name}")
            return True
        idx = choose_insert_index(dock_ids, plugin_types, plugin_items, panel_dir)
        new_dock = [*dock_ids[:idx], dpid, *dock_ids[idx:]]
    else:
        dpid = (max(all_plugin_ids) if all_plugin_ids else 22) + 1
        write_launcher_desktop(panel_dir, dpid, DESKTOP_ID, pw.pw_uid, pw.pw_gid, home)
        r1 = run_as_user(
            pw,
            ["xfconf-query", "-c", "xfce4-panel", "-p", f"/plugins/plugin-{dpid}", "-n", "-t", "string", "-s", "launcher"],
            live_env,
        )
        r2 = run_as_user(
            pw,
            [
                "xfconf-query",
                "-c",
                "xfce4-panel",
                "-p",
                f"/plugins/plugin-{dpid}/items",
                "-n",
                "-a",
                "-t",
                "string",
                "-s",
                DESKTOP_ID,
            ],
            live_env,
        )
        if r1.returncode != 0 or r2.returncode != 0:
            return None
        idx = choose_insert_index(dock_ids, plugin_types, plugin_items, panel_dir)
        new_dock = [*dock_ids[:idx], dpid, *dock_ids[idx:]]

    cmd = ["xfconf-query", "-c", "xfce4-panel", "-p", "/panels/panel-2/plugin-ids", "--force-array"]
    for pid in new_dock:
        cmd.extend(["-t", "int", "-s", str(pid)])
    r3 = run_as_user(pw, cmd, live_env)
    if r3.returncode != 0:
        return None
    run_as_user(pw, ["xfce4-panel", "-r"], live_env)
    log(f"pinned Daban Browser to live XFCE bottom dock (plugin-{dpid}) for {pw.pw_name}")
    return True


def operate_xml_file(
    xml_path: Path,
    panel_dir: Path,
    action: str,
    uid: int,
    gid: int,
    home: Path,
    default_xml: Path = DEFAULT_PANEL_XML,
) -> bool:
    if not xml_path.is_file():
        if action in ("check", "unpin"):
            return action == "unpin"
        if not default_xml.is_file():
            log(f"no XFCE panel XML found at {xml_path} or {default_xml}; skipping")
            return True
        ensure_dir(xml_path.parent, 0o700, uid, gid, home)
        shutil.copyfile(default_xml, xml_path)
        xml_path.chmod(0o644)
        chown_path(xml_path, uid, gid)

    tree = ET.parse(xml_path)
    root = tree.getroot()

    panels_prop = root.find("./property[@name='panels']")
    plugins_prop = root.find("./property[@name='plugins']")
    if panels_prop is None or plugins_prop is None:
        return action != "check"

    panel2 = panels_prop.find("./property[@name='panel-2']")
    if panel2 is None:
        return action != "check"
    plugin_ids_prop = panel2.find("./property[@name='plugin-ids']")
    if plugin_ids_prop is None:
        return action != "check"

    dock_ids = [int(v.attrib["value"]) for v in plugin_ids_prop.findall("./value") if v.attrib.get("value", "").isdigit()]

    all_plugin_ids: set[int] = set(dock_ids)
    plugin_types: dict[int, str] = {}
    plugin_items: dict[int, list[str]] = {}
    daban_pids: list[int] = []

    for prop in plugins_prop.findall("./property"):
        pname = prop.attrib.get("name", "")
        if not pname.startswith("plugin-"):
            continue
        suffix = pname.removeprefix("plugin-")
        if not suffix.isdigit():
            continue
        pid = int(suffix)
        all_plugin_ids.add(pid)
        ptype = prop.attrib.get("value", "")
        plugin_types[pid] = ptype
        if ptype == "launcher":
            items_prop = prop.find("./property[@name='items']")
            items = [v.attrib.get("value", "") for v in (items_prop.findall("./value") if items_prop is not None else [])]
            items = [it for it in items if it]
            plugin_items[pid] = items
            if any(desktop_file_is_daban(panel_dir / f"launcher-{pid}" / it) for it in items):
                daban_pids.append(pid)

    if action == "check":
        return any(pid in dock_ids for pid in daban_pids)

    def save_xml() -> None:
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

    if action == "unpin":
        if not daban_pids:
            return True
        for v in list(plugin_ids_prop.findall("./value")):
            if v.attrib.get("value", "").isdigit() and int(v.attrib["value"]) in daban_pids:
                plugin_ids_prop.remove(v)
        for prop in list(plugins_prop.findall("./property")):
            pname = prop.attrib.get("name", "")
            if pname in {f"plugin-{pid}" for pid in daban_pids}:
                plugins_prop.remove(prop)
        for pid in daban_pids:
            shutil.rmtree(panel_dir / f"launcher-{pid}", ignore_errors=True)
        save_xml()
        return True

    # action == "pin"
    if daban_pids:
        dpid = daban_pids[0]
        item_name = (plugin_items.get(dpid) or [DESKTOP_ID])[0]
        write_launcher_desktop(panel_dir, dpid, item_name, uid, gid, home)
        if dpid in dock_ids:
            return True
        idx = choose_insert_index(dock_ids, plugin_types, plugin_items, panel_dir)
        new_dock = [*dock_ids[:idx], dpid, *dock_ids[idx:]]
    else:
        dpid = (max(all_plugin_ids) if all_plugin_ids else 22) + 1
        write_launcher_desktop(panel_dir, dpid, DESKTOP_ID, uid, gid, home)
        p_el = ET.SubElement(plugins_prop, "property", {"name": f"plugin-{dpid}", "type": "string", "value": "launcher"})
        items_el = ET.SubElement(p_el, "property", {"name": "items", "type": "array"})
        ET.SubElement(items_el, "value", {"type": "string", "value": DESKTOP_ID})
        idx = choose_insert_index(dock_ids, plugin_types, plugin_items, panel_dir)
        new_dock = [*dock_ids[:idx], dpid, *dock_ids[idx:]]

    for v in list(plugin_ids_prop.findall("./value")):
        plugin_ids_prop.remove(v)
    for pid in new_dock:
        ET.SubElement(plugin_ids_prop, "value", {"type": "int", "value": str(pid)})
    save_xml()
    return True


def process_user(pw: pwd.struct_passwd, action: str) -> bool:
    live_env = find_live_xfce_env(pw.pw_uid)
    if live_env is not None:
        live_res = operate_live_xfconf(pw, live_env, action)
        if live_res is not None:
            return live_res
    home = Path(pw.pw_dir)
    xml_path = home / ".config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml"
    panel_dir = home / ".config/xfce4/panel"
    ok = operate_xml_file(xml_path, panel_dir, action, pw.pw_uid, pw.pw_gid, home)
    if action != "check" and ok:
        log(f"{action} completed via XFCE panel XML for {pw.pw_name}")
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--action", choices=("pin", "unpin", "check"), default="pin")
    parser.add_argument("--user", default=None, help="Target Linux desktop username")
    parser.add_argument("--xml", type=Path, default=None, help="Explicit xfce4-panel.xml path (for offline/testing)")
    parser.add_argument("--panel-dir", type=Path, default=None, help="Explicit xfce4/panel dir (for offline/testing)")
    args = parser.parse_args()

    if args.xml is not None:
        panel_dir = args.panel_dir or (args.xml.parents[2] / "panel")
        ok = operate_xml_file(args.xml, panel_dir, args.action, os.geteuid(), os.getegid(), args.xml.parents[3])
        return 0 if ok else 1

    users = discover_users(args.user)
    if not users:
        return 0 if args.action != "check" else 1
    results = [process_user(pw, args.action) for pw in users]
    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
