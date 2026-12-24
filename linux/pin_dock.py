#!/usr/bin/env python3
"""Idempotently configure the XFCE4 bottom dock (panel-2) & top bar (panel-1) with Daban layout and branding."""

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
LEGACY_DESKTOP_ID = "kaze-linux.desktop"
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
    if filename != LEGACY_DESKTOP_ID:
        stale = launcher_dir / LEGACY_DESKTOP_ID
        if stale.is_file():
            stale.unlink(missing_ok=True)
    return dest


def desktop_file_is_daban(path: Path) -> bool:
    if path.name in (DESKTOP_ID, LEGACY_DESKTOP_ID):
        return True
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8", errors="replace")
    return any(tok in text for tok in ("daban-browser", "kaze-linux", "Daban Browser", "搭班浏览器"))


def classify_launcher_tier(items: list[str], launcher_dir: Path, pid: int, dpid: int) -> int:
    """Return Daban Dock priority tier: 0=搭班浏览器, 1=WebBrowser, 2=Files, 3=Terminal, 4=AppFinder, 5=Custom."""
    if pid == dpid:
        return 0
    blob = " ".join(items).lower()
    for it in items:
        p = launcher_dir / it
        if p.is_file():
            blob += " " + p.read_text(encoding="utf-8", errors="replace").lower()
    if any(k in blob for k in ("daban-browser", "kaze-linux", "搭班浏览器")):
        return 0
    if any(k in blob for k in ("webbrowser", "web-browser", "google-chrome", "chromium")):
        return 1
    if any(k in blob for k in ("filemanager", "file-manager", "thunar")):
        return 2
    if any(k in blob for k in ("terminalemulator", "terminal")):
        return 3
    if any(k in blob for k in ("appfinder", "app-finder")):
        return 4
    return 5


def arrange_dock_layout(
    dock_ids: list[int],
    dpid: int,
    extra_daban_pids: list[int],
    plugin_types: dict[int, str],
    plugin_items: dict[int, list[str]],
    panel_dir: Path,
) -> list[int]:
    """Place Daban Browser first among dock launchers and order core launchers cleanly without losing custom plugins."""
    cleaned = [pid for pid in dock_ids if pid not in extra_daban_pids]
    if dpid not in cleaned:
        first_launcher = next((i for i, pid in enumerate(cleaned) if plugin_types.get(pid) == "launcher"), len(cleaned))
        cleaned.insert(first_launcher, dpid)

    launcher_indices = [i for i, pid in enumerate(cleaned) if plugin_types.get(pid) == "launcher"]
    if len(launcher_indices) <= 1:
        return cleaned

    launcher_pids = [cleaned[i] for i in launcher_indices]
    ordered_launchers = sorted(
        enumerate(launcher_pids),
        key=lambda pair: (
            classify_launcher_tier(plugin_items.get(pair[1], []), panel_dir / f"launcher-{pair[1]}", pair[1], dpid),
            pair[0],
        ),
    )
    result = list(cleaned)
    for slot_idx, (_, lpid) in zip(launcher_indices, ordered_launchers):
        result[slot_idx] = lpid
    return result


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
        "LANG": "C.UTF-8",
        "LC_ALL": "C.UTF-8",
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


def xfconf_set_scalar(pw: pwd.struct_passwd, live_env: dict[str, str], prop: str, ptype: str, val: str) -> None:
    res = run_as_user(pw, ["xfconf-query", "-c", "xfce4-panel", "-p", prop, "-n", "-t", ptype, "-s", val], live_env)
    if res.returncode != 0 and ptype in ("uint", "int"):
        alt = "int" if ptype == "uint" else "uint"
        run_as_user(pw, ["xfconf-query", "-c", "xfce4-panel", "-p", prop, "-r"], live_env)
        run_as_user(pw, ["xfconf-query", "-c", "xfce4-panel", "-p", prop, "-n", "-t", alt, "-s", val], live_env)


def style_live_panels(
    pw: pwd.struct_passwd,
    live_env: dict[str, str],
    dock_ids: list[int],
    plugin_types: dict[int, str],
) -> None:
    xfconf_set_scalar(pw, live_env, "/panels/dark-mode", "bool", "false")
    xfconf_set_scalar(pw, live_env, "/panels/panel-1/size", "uint", "28")
    xfconf_set_scalar(pw, live_env, "/panels/panel-1/icon-size", "uint", "16")
    xfconf_set_scalar(pw, live_env, "/panels/panel-2/size", "uint", "54")
    xfconf_set_scalar(pw, live_env, "/panels/panel-2/icon-size", "uint", "38")

    # Brand top-left Applications Menu button with official Daban 4-dot mark & clean workspace pager pills
    for pid, ptype in plugin_types.items():
        if ptype == "applicationsmenu":
            xfconf_set_scalar(pw, live_env, f"/plugins/plugin-{pid}/button-icon", "string", "daban-panel-menu")
            xfconf_set_scalar(pw, live_env, f"/plugins/plugin-{pid}/button-title", "string", "应用")
            xfconf_set_scalar(pw, live_env, f"/plugins/plugin-{pid}/show-button-title", "bool", "true")
        elif ptype == "pager":
            xfconf_set_scalar(pw, live_env, f"/plugins/plugin-{pid}/miniature-view", "bool", "false")

    # Use clean transparent spacing for separators on the bottom dock
    for pid in dock_ids:
        if plugin_types.get(pid) == "separator":
            xfconf_set_scalar(pw, live_env, f"/plugins/plugin-{pid}/style", "uint", "0")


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
        if not any(pid in dock_ids for pid in daban_pids):
            return False
        dpid = daban_pids[0]
        launchers = [pid for pid in dock_ids if plugin_types.get(pid) == "launcher"]
        return bool(launchers) and launchers[0] == dpid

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
    extra_daban: list[int] = []
    if daban_pids:
        dpid = daban_pids[0]
        extra_daban = daban_pids[1:]
        write_launcher_desktop(panel_dir, dpid, DESKTOP_ID, pw.pw_uid, pw.pw_gid, home)
        run_as_user(
            pw,
            [
                "xfconf-query",
                "-c",
                "xfce4-panel",
                "-p",
                f"/plugins/plugin-{dpid}/items",
                "-n",
                "--force-array",
                "-t",
                "string",
                "-s",
                DESKTOP_ID,
            ],
            live_env,
        )
        plugin_items[dpid] = [DESKTOP_ID]
        for epid in extra_daban:
            run_as_user(pw, ["xfconf-query", "-c", "xfce4-panel", "-p", f"/plugins/plugin-{epid}", "-r", "-R"], live_env)
            shutil.rmtree(panel_dir / f"launcher-{epid}", ignore_errors=True)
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
                "--force-array",
                "-t",
                "string",
                "-s",
                DESKTOP_ID,
            ],
            live_env,
        )
        if r1.returncode != 0 or r2.returncode != 0:
            return None
        plugin_types[dpid] = "launcher"
        plugin_items[dpid] = [DESKTOP_ID]

    new_dock = arrange_dock_layout(dock_ids, dpid, extra_daban, plugin_types, plugin_items, panel_dir)
    if new_dock != dock_ids:
        cmd = ["xfconf-query", "-c", "xfce4-panel", "-p", "/panels/panel-2/plugin-ids", "--force-array"]
        for pid in new_dock:
            cmd.extend(["-t", "int", "-s", str(pid)])
        r3 = run_as_user(pw, cmd, live_env)
        if r3.returncode != 0:
            return None

    style_live_panels(pw, live_env, new_dock, plugin_types)
    run_as_user(pw, ["xfce4-panel", "-r"], live_env)
    log(f"configured Daban XFCE bottom dock layout (plugin-{dpid}, order={new_dock}) for {pw.pw_name}")
    return True


def ensure_xml_prop(parent: ET.Element, name: str, ptype: str, value: str | None = None) -> ET.Element:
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
        if not any(pid in dock_ids for pid in daban_pids):
            return False
        dpid = daban_pids[0]
        launchers = [pid for pid in dock_ids if plugin_types.get(pid) == "launcher"]
        return bool(launchers) and launchers[0] == dpid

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
    extra_daban: list[int] = []
    if daban_pids:
        dpid = daban_pids[0]
        extra_daban = daban_pids[1:]
        write_launcher_desktop(panel_dir, dpid, DESKTOP_ID, uid, gid, home)
        p_el = plugins_prop.find(f"./property[@name='plugin-{dpid}']")
        if p_el is not None:
            items_el = ensure_xml_prop(p_el, "items", "array")
            for v in list(items_el):
                items_el.remove(v)
            ET.SubElement(items_el, "value", {"type": "string", "value": DESKTOP_ID})
        plugin_items[dpid] = [DESKTOP_ID]
        for epid in extra_daban:
            ep_el = plugins_prop.find(f"./property[@name='plugin-{epid}']")
            if ep_el is not None:
                plugins_prop.remove(ep_el)
            shutil.rmtree(panel_dir / f"launcher-{epid}", ignore_errors=True)
    else:
        dpid = (max(all_plugin_ids) if all_plugin_ids else 22) + 1
        write_launcher_desktop(panel_dir, dpid, DESKTOP_ID, uid, gid, home)
        p_el = ET.SubElement(plugins_prop, "property", {"name": f"plugin-{dpid}", "type": "string", "value": "launcher"})
        items_el = ET.SubElement(p_el, "property", {"name": "items", "type": "array"})
        ET.SubElement(items_el, "value", {"type": "string", "value": DESKTOP_ID})
        plugin_types[dpid] = "launcher"
        plugin_items[dpid] = [DESKTOP_ID]

    new_dock = arrange_dock_layout(dock_ids, dpid, extra_daban, plugin_types, plugin_items, panel_dir)
    for v in list(plugin_ids_prop.findall("./value")):
        plugin_ids_prop.remove(v)
    for pid in new_dock:
        ET.SubElement(plugin_ids_prop, "value", {"type": "int", "value": str(pid)})

    # Panel proportions & Daban top-left Applications Menu mark
    ensure_xml_prop(panels_prop, "dark-mode", "bool", "false")
    panel1 = panels_prop.find("./property[@name='panel-1']")
    if panel1 is not None:
        ensure_xml_prop(panel1, "size", "uint", "28")
        ensure_xml_prop(panel1, "icon-size", "uint", "16")
    ensure_xml_prop(panel2, "size", "uint", "54")
    ensure_xml_prop(panel2, "icon-size", "uint", "38")

    for prop in plugins_prop.findall("./property"):
        pname = prop.attrib.get("name", "")
        ptype = prop.attrib.get("value", "")
        if ptype == "applicationsmenu":
            ensure_xml_prop(prop, "button-icon", "string", "daban-panel-menu")
            ensure_xml_prop(prop, "button-title", "string", "应用")
            ensure_xml_prop(prop, "show-button-title", "bool", "true")
        elif ptype == "pager":
            ensure_xml_prop(prop, "miniature-view", "bool", "false")
        elif ptype == "separator" and pname in {f"plugin-{pid}" for pid in new_dock}:
            ensure_xml_prop(prop, "style", "uint", "0")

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
