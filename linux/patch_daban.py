"""Apply Intovibe (搭班) brand design system, official logos, start-page hero, and direct-to-browser startup."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import shutil
import struct
import zlib

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"

# Official daban-logo-clean-20261109 SHA-256 manifest pins (Wiki: ZlMEwWtSkizrLqkrYgac3mA2ngf)
LOGO_SHA256 = {
    "daban-logo-zh-light.svg": "4707cd96117c334688cdaf61360823b40864aa9d1697e6572598e234960e8f31",
    "daban-logo-zh-dark.svg": "c734f2cd1bf74f5ea89c6363f8d041d06e066c75a15cd9abfa3bba8053bab88c",
    "daban-logo-icon-light.svg": "aecf6f5daa606f2f8500348e2714e58cf2d0c360369c17ed6453a0cddfdccb9d",
    "daban-logo-icon-dark.svg": "e0ca9b4146a7cb27d584a02343dad290f038a34358841dc02e92db1969b2ae22",
}

DABAN_THEME_CSS = """
/* === Intovibe (搭班) Official Brand Design System (Wiki: ZIZZwtasoiW0TekVOSAcWWHfnJf) === */
:root, :host {
  --font-sans: "DM Sans", "MiSans", "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif;
  --font-mono: "DM Mono", "MiSans", ui-monospace, "SF Mono", Menlo, Monaco, Consolas, "Liberation Mono", "Noto Sans Mono CJK SC", monospace;
}

:root, [data-kaze-theme="default"] {
  /* Official HEX: Paper #F2EAD5 (60%) · Sage Ink #3D4A36 (30%) · Amber #C97B43 (10%) · Paper 2 #EAE0C6 · Sage Lt #8FA886 · Ink #2A2620 */
  --background: #EAE0C6;
  --backboard-from: #EAE0C6;
  --backboard-to: #EAE0C6;
  --surface: #F2EAD5;
  --surface-foreground: #2A2620;
  --surface-secondary: #EAE0C6;
  --surface-secondary-foreground: #2A2620;
  --surface-tertiary: rgba(61, 74, 54, 0.08);
  --surface-tertiary-foreground: #2A2620;
  --overlay: #F7F1E1;
  --overlay-foreground: #2A2620;
  --segment: #F7F1E1;
  --segment-foreground: #2A2620;
  --field-background: #FAF6EC;
  --field-foreground: #2A2620;
  --field-placeholder: #62695D;
  --foreground: #2A2620;
  --muted: #62695D;
  --default: rgba(61, 74, 54, 0.08);
  --default-foreground: #2A2620;

  --accent: #3D4A36;
  --accent-foreground: #F2EAD5;
  --accent-soft-foreground: #3D4A36;
  --color-accent-soft: rgba(61, 74, 54, 0.12);
  --focus: #C97B43;
  --swatch: #C97B43;

  --ink-strong: #2A2620;
  --ink: #3D4A36;
  --ink-faint: #62695D;
  --icon: rgba(61, 74, 54, 0.90);
  --lift: #F2EAD5;
  --backboard-hover: rgba(61, 74, 54, 0.07);
  --backboard-pressed: rgba(61, 74, 54, 0.12);
  --plate: rgba(61, 74, 54, 0.06);
  --plate-hover: rgba(61, 74, 54, 0.11);
  --state-hover: rgba(61, 74, 54, 0.08);
  --highlight: rgba(201, 123, 67, 0.16);
  --state-pressed: rgba(61, 74, 54, 0.13);
  --separator: rgba(61, 74, 54, 0.14);
  --backboard-separator: rgba(61, 74, 54, 0.15);
  --border: rgba(61, 74, 54, 0.18);
  --border-strong: #8FA886;
  --scrollbar: rgba(61, 74, 54, 0.24);
  --shadow-ink: #2A2620;

  --success: #3D4A36;
  --success-foreground: #F2EAD5;
  --warning: #E3B349;
  --warning-foreground: #2A2620;
  --danger: #B84A39;
  --danger-foreground: #F2EAD5;

  --tile-blue: #477B95;
  --tile-indigo: #3D4A36;
  --tile-purple: #8FA886;
  --tile-teal: #5B7E6B;
  --tile-green: #3D4A36;
  --tile-orange: #C97B43;
  --tile-red: #B84A39;
  --tile-pink: #D8A89B;
  --tile-grey: #62695D;
}

.dark, .dark[data-kaze-theme="default"], .dark [data-kaze-theme="default"] {
  --background: #1E241C;
  --backboard-from: #1E241C;
  --backboard-to: #1E241C;
  --surface: #252C22;
  --surface-foreground: #F2EAD5;
  --surface-secondary: #2D3529;
  --surface-secondary-foreground: #F2EAD5;
  --surface-tertiary: rgba(242, 234, 213, 0.08);
  --surface-tertiary-foreground: #F2EAD5;
  --overlay: #2B3328;
  --overlay-foreground: #F2EAD5;
  --segment: #2D3529;
  --segment-foreground: #F2EAD5;
  --field-background: #1D231B;
  --field-foreground: #F2EAD5;
  --field-placeholder: #9BA394;
  --foreground: #F2EAD5;
  --muted: #9BA394;
  --default: rgba(242, 234, 213, 0.08);
  --default-foreground: #F2EAD5;

  --accent: #8FA886;
  --accent-foreground: #1E241C;
  --accent-soft-foreground: #F2EAD5;
  --color-accent-soft: rgba(143, 168, 134, 0.16);
  --focus: #C97B43;
  --swatch: #C97B43;

  --ink-strong: #F2EAD5;
  --ink: #D8D1BD;
  --ink-faint: #9BA394;
  --icon: rgba(242, 234, 213, 0.86);
  --lift: #2D3529;
  --backboard-hover: rgba(242, 234, 213, 0.06);
  --backboard-pressed: rgba(242, 234, 213, 0.11);
  --plate: rgba(242, 234, 213, 0.07);
  --plate-hover: rgba(242, 234, 213, 0.12);
  --state-hover: rgba(242, 234, 213, 0.08);
  --highlight: rgba(201, 123, 67, 0.24);
  --state-pressed: rgba(242, 234, 213, 0.13);
  --separator: rgba(242, 234, 213, 0.11);
  --backboard-separator: rgba(242, 234, 213, 0.12);
  --border: rgba(242, 234, 213, 0.14);
  --border-strong: #8FA886;
  --scrollbar: rgba(242, 234, 213, 0.22);
}

/* Eliminate upstream gradient wash & grain noise so standard brand HEX values render purely (#F2EAD5 / #EAE0C6) */
.backboard-wash {
  background-color: var(--surface) !important;
  background-image: none !important;
}
.backboard {
  background-color: var(--background) !important;
  background-image: none !important;
}
html[data-view="shell"] body::before,
html[data-view="shell"] body::after,
body::before,
body::after,
.backboard::before,
.backboard::after,
.backboard-wash::before,
.backboard-wash::after {
  display: none !important;
  content: none !important;
  background-image: none !important;
  opacity: 0 !important;
}

/* Crisp hairline frame for frameless Linux browser shell against #F2EAD5 desktop */
html[data-view="shell"] body {
  box-shadow: inset 0 0 0 1px var(--border);
}

/* Official Daban Amber focal dot inside monochrome/duotone SVG icons */
.daban-amber-dot {
  fill: #C97B43;
}

/* Custom Daban Linux frameless window control buttons (minimize / maximize / close) */
.daban-win-controls {
  gap: 2px;
  margin-inline-start: 4px;
}
.daban-win-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border-radius: 7px;
  color: var(--icon);
  background: transparent;
  border: none;
  outline: none;
  cursor: default;
  transition: background-color 120ms ease, color 120ms ease;
}
.daban-win-btn:hover {
  background-color: var(--backboard-hover);
  color: var(--ink-strong);
}
.daban-win-btn:active {
  background-color: var(--backboard-pressed);
}
.daban-win-btn:focus-visible {
  box-shadow: 0 0 0 2px var(--focus);
}
.daban-win-btn-close:hover {
  background-color: #B84A39 !important;
  color: #FAF6EC !important;
}
.daban-win-btn-close:active {
  background-color: #9E3D2E !important;
  color: #FAF6EC !important;
}

.daban-logo-dark { display: none !important; height: 100% !important; width: auto !important; flex-shrink: 0; }
.daban-logo-light { display: block !important; height: 100% !important; width: auto !important; flex-shrink: 0; }
.dark .daban-logo-light { display: none !important; }
.dark .daban-logo-dark { display: block !important; }

/* Daban Start Page (New Tab) Hero & Footer */
.daban-newtab-main {
  min-height: 100% !important;
  height: auto !important;
}
.daban-newtab-top-spacer {
  height: clamp(20px, 7.5vh, 88px) !important;
  min-height: 20px !important;
}
.daban-newtab-hero {
  gap: 12px;
  margin-bottom: 24px !important;
}
.daban-newtab-mascot {
  display: block;
  height: clamp(132px, 23vh, 196px);
  width: auto;
  object-fit: contain;
  pointer-events: none;
}
.daban-newtab-wordmark {
  height: clamp(32px, 4.6vh, 42px);
  width: auto;
}
.daban-newtab-search-pill {
  background-color: rgba(255, 255, 255, 0.72) !important;
  border: 1px solid rgba(61, 74, 54, 0.16) !important;
}
.dark .daban-newtab-search-pill {
  background-color: rgba(29, 35, 27, 0.84) !important;
  border: 1px solid rgba(242, 234, 213, 0.16) !important;
}
.daban-newtab-footer {
  margin-top: auto;
  padding-top: 28px;
  padding-bottom: 18px;
  font-size: 12px;
  line-height: 1.4;
  letter-spacing: 0.02em;
  color: rgba(61, 74, 54, 0.56);
  text-align: center;
}
.dark .daban-newtab-footer {
  color: rgba(242, 234, 213, 0.46);
}
"""


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise ValueError(f"Expected 1 match for {label}, found {count}")
    return source.replace(old, new, 1)


def load_verified_svg(name: str, css_class: str) -> str:
    raw = (ASSETS / name).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    expected = LOGO_SHA256[name]
    if digest != expected:
        raise ValueError(f"Official Daban SVG checksum mismatch for {name}: {digest}")
    svg = raw.decode("utf-8").strip()
    svg = re.sub(r'\s+width="[^"]+"', "", svg, count=1)
    svg = re.sub(r'\s+height="[^"]+"', "", svg, count=1)
    svg = svg.replace("<svg ", f'<svg class="{css_class}" style="height:100%;width:auto;flex-shrink:0" ', 1)
    return svg


def build_dual_logos() -> tuple[str, str]:
    zh = (
        load_verified_svg("daban-logo-zh-light.svg", "daban-logo-light")
        + load_verified_svg("daban-logo-zh-dark.svg", "daban-logo-dark")
    )
    icon = (
        load_verified_svg("daban-logo-icon-light.svg", "daban-logo-light")
        + load_verified_svg("daban-logo-icon-dark.svg", "daban-logo-dark")
    )
    return zh, icon


def build_borderless_favicon_png(size: int = 128) -> bytes:
    """Render a full-bleed transparent RGBA PNG of the official 4-dot Daban mark for 16px-32px renderer favicons."""
    # Official 96x96 geometry with 6% edge breathing room so 16x16 favicons stay crisp without squircle shrinkage
    scale = size / 108.0
    offset = 6.0 * scale
    r = 17.68421052631579 * scale
    c1 = offset + 17.68421052631579 * scale
    c2 = offset + 78.3157894736842 * scale
    dots = (
        (c1, c1, (0x3D, 0x4A, 0x36)),
        (c2, c1, (0x3D, 0x4A, 0x36)),
        (c1, c2, (0xC9, 0x7B, 0x43)),
        (c2, c2, (0x3D, 0x4A, 0x36)),
    )
    sub = 4
    inv_sub2 = 1.0 / (sub * sub)
    r2 = r * r
    rows = bytearray()
    for y in range(size):
        rows.append(0)
        for x in range(size):
            hit = 0
            rgb = (0, 0, 0)
            for sy in range(sub):
                py = y + (sy + 0.5) / sub
                for sx in range(sub):
                    px = x + (sx + 0.5) / sub
                    for cx, cy, col in dots:
                        dx = px - cx
                        dy = py - cy
                        if dx * dx + dy * dy <= r2:
                            hit += 1
                            rgb = col
                            break
            if hit == 0:
                rows.extend((0, 0, 0, 0))
            else:
                alpha = min(255, round(255 * hit * inv_sub2))
                rows.extend((rgb[0], rgb[1], rgb[2], alpha))

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(rows), 9)) + chunk(b"IEND", b"")


def patch_package_json(source: str) -> str:
    pkg = json.loads(source)
    pkg["name"] = "daban-browser"
    pkg["productName"] = "Daban"
    pkg["author"] = "Intovibe"
    pkg["description"] = "Daban Browser by Intovibe"
    return json.dumps(pkg, ensure_ascii=False, indent=2) + "\n"


def rebrand_to_daban(source: str) -> str:
    """Replace user-visible upstream brand strings with Daban (and 搭班 in Chinese UI copy) while preserving IPC contracts."""
    legacy_brand = "Ka" + "ze"
    legacy_upper = "KA" + "ZE"
    source = source.replace(f"jackwener/{legacy_brand}", "intovibe-ai/daban-browser")
    source = source.replace(f'${{first ? stamp : ""}}{legacy_upper}: ', '${first ? stamp : ""}DABAN: ')
    source = re.sub(rf"\b{legacy_brand}\b(?!\.(?:exe|app)\b)", "Daban", source)
    # Polish Chinese UI copy so "关于 Daban" / "把 Daban 设为默认浏览器" reads naturally as "关于搭班" / "把搭班设为默认浏览器"
    source = re.sub(r"([\u4e00-\u9fff])\s+Daban\s+([\u4e00-\u9fff])", r"\1搭班\2", source)
    source = re.sub(r"([\u4e00-\u9fff])\s+Daban(?=[`\"'，。！？；：、）》」』])", r"\1搭班", source)
    source = re.sub(r"(?<=[`\"'（《「『])Daban\s+([\u4e00-\u9fff])", r"搭班\1", source)
    return source


def patch_mcp_config(source: str) -> str:
    legacy_mcp = "ka" + "ze"
    source = replace_once(
        source,
        f'var KAZE_MCP_NAME = "{legacy_mcp}";',
        'var KAZE_MCP_NAME = "daban";',
        "mcp-config server name",
    )
    source = replace_once(
        source,
        f'for (const server of [KAZE_SESSION_MCP_NAME, "{legacy_mcp}"])',
        f'for (const server of [KAZE_SESSION_MCP_NAME, "daban", "{legacy_mcp}"])',
        "mcp-config ownToolName prefixes",
    )
    source = replace_once(
        source,
        f'function launcherPath(userData, platform = process.platform, name = "{legacy_mcp}-mcp")',
        'function launcherPath(userData, platform = process.platform, name = "daban-mcp")',
        "mcp-config launcherPath default name",
    )
    source = rebrand_to_daban(source)
    old_bridge_tail = """let socket = null
let probing = true
let starting = false
let answeredInit = null
let initialized = false
const early = []
const queue = []

function fromClient(line) {
  if (probing) return void early.push(line)
  if (socket) return void socket.write(line + '\\\\n')
  const msg = parse(line)
  const method = msg?.method
  const request = msg && msg.id !== undefined && typeof method === 'string'
  if (method === 'initialize' && saved.initialize) {
    answeredInit = msg
    const version = msg.params?.protocolVersion ?? saved.initialize.protocolVersion
    return send({ jsonrpc: '2.0', id: msg.id, result: { ...saved.initialize, protocolVersion: version } })
  }
  if (method === 'notifications/initialized' && answeredInit) return void (initialized = true)
  if (method === 'ping' && request) return send({ jsonrpc: '2.0', id: msg.id, result: {} })
  const first = request && !msg.params?.cursor
  if (first && SAVED.has(method) && saved[method]) return send({ jsonrpc: '2.0', id: msg.id, result: saved[method] })
  if (first && answeredInit && Object.hasOwn(EMPTY, method)) return send({ jsonrpc: '2.0', id: msg.id, result: EMPTY[method] })
  // What Daban is needed for: work the agent asks of it, or the handshake and tool list it has
  // no answer for yet. Anything else isn't a reason to open Daban.
  const needed = request && (OPENS.has(method) || method === 'initialize' || method === 'tools/list')
  if (request && !needed && !starting)
    return send({ jsonrpc: '2.0', id: msg.id, error: { code: -32603, message: 'Daban is not running' } })
  // Nothing to cancel before Daban has anything.
  if (!request && !starting) return
  queue.push(line)
  if (needed) start(method)
}

function connected(s) {
  socket = s
  lines(s, (line) => {
    if (parse(line)?.id === REPLAY) return
    process.stdout.write(line + '\\\\n')
  })
  s.on('close', () => process.exit(0))
  s.on('error', () => process.exit(0))
  if (answeredInit) {
    s.write(JSON.stringify({ ...answeredInit, id: REPLAY }) + '\\\\n')
    if (initialized) s.write(JSON.stringify({ jsonrpc: '2.0', method: 'notifications/initialized' }) + '\\\\n')
    // The tools listed came from another version of Daban: the client asks again (MCP's list_changed).
    if (stale && initialized) send({ jsonrpc: '2.0', method: 'notifications/tools/list_changed' })
  }
  for (const line of queue.splice(0)) s.write(line + '\\\\n')
}

function start(reason) {
  if (starting) return
  starting = true
  const ARGS = [${JSON.stringify(OPENED_FOR_SWITCH)} + reason]
  let tries = 0
  let opened = false
  const attempt = () => {
    const s = connect(SOCKET)
    s.once('connect', () => connected(s))
    s.once('error', () => {
      if (!opened && APP) {
        opened = true
        ${startAppLine(platform)}
      }
      if (++tries > 150) {
        process.stderr.write('Daban is not running.\\\\n')
        process.exit(1)
      }
      setTimeout(attempt, 200)
    })
  }
  attempt()
}

${windows ? RECORD_AGENT_WIN32 : ""}process.stdin.setEncoding('utf8')
lines(process.stdin, (line) => fromClient(tag(line)))
process.stdin.on('end', () => (socket ? socket.end() : process.exit(0)))
// Daban running already: straight through. Not running: wait for a request it's needed for.
const probe = connect(SOCKET)
probe.once('connect', () => {
  probing = false
  starting = true
  queue.push(...early.splice(0))
  connected(probe)
})
probe.once('error', () => {
  probing = false
  for (const line of early.splice(0)) fromClient(line)
})"""
    new_bridge_tail = """let socket = null
let probing = true
let starting = false
let answeredInit = null
let initialized = false
let stdinEnded = false
const early = []
const queue = []
const inflight = new Set()

function refreshSaved() {
  try {
    const c = JSON.parse(readFileSync(CACHE, 'utf8'))
    if (c.results) {
      saved = c.results
      stale = c.version !== VERSION
    }
  } catch {}
}

function sendToSocket(s, line) {
  const msg = parse(line)
  const method = msg?.method
  const request = msg && msg.id !== undefined && typeof method === 'string'
  if (request && msg.id !== REPLAY) inflight.add(msg.id)
  s.write(line + '\\\\n')
  if (method === 'initialize' && request) answeredInit = msg
  if (method === 'notifications/initialized') initialized = true
}

function dropSocket(s, reason) {
  if (socket !== s) return
  socket = null
  starting = false
  refreshSaved()
  for (const id of inflight) {
    send({ jsonrpc: '2.0', id, error: { code: -32603, message: reason } })
  }
  inflight.clear()
  if (stdinEnded) process.exit(0)
}

function fromClient(line) {
  if (probing) return void early.push(line)
  if (socket) return void sendToSocket(socket, line)
  const msg = parse(line)
  const method = msg?.method
  const request = msg && msg.id !== undefined && typeof method === 'string'
  if (method === 'initialize' && saved.initialize) {
    answeredInit = msg
    const version = msg.params?.protocolVersion ?? saved.initialize.protocolVersion
    return send({ jsonrpc: '2.0', id: msg.id, result: { ...saved.initialize, protocolVersion: version } })
  }
  if (method === 'notifications/initialized' && answeredInit) return void (initialized = true)
  if (method === 'ping' && request) return send({ jsonrpc: '2.0', id: msg.id, result: {} })
  const first = request && !msg.params?.cursor
  if (first && SAVED.has(method) && saved[method]) return send({ jsonrpc: '2.0', id: msg.id, result: saved[method] })
  if (first && answeredInit && Object.hasOwn(EMPTY, method)) return send({ jsonrpc: '2.0', id: msg.id, result: EMPTY[method] })
  // What Daban is needed for: work the agent asks of it, or the handshake and tool list it has
  // no answer for yet. Anything else isn't a reason to open Daban.
  const needed = request && (OPENS.has(method) || method === 'initialize' || method === 'tools/list')
  if (request && !needed && !starting)
    return send({ jsonrpc: '2.0', id: msg.id, error: { code: -32603, message: 'Daban is not running' } })
  // Nothing to cancel before Daban has anything.
  if (!request && !starting) return
  queue.push(line)
  if (needed) start(method)
}

function connected(s) {
  socket = s
  lines(s, (line) => {
    const msg = parse(line)
    if (msg && !msg.method && Object.hasOwn(msg, 'id')) {
      if (msg.id === REPLAY) return
      inflight.delete(msg.id)
    }
    process.stdout.write(line + '\\\\n')
  })
  s.on('close', () => dropSocket(s, 'Daban browser closed while handling request'))
  s.on('error', () => dropSocket(s, 'Daban browser connection lost'))
  if (answeredInit) {
    s.write(JSON.stringify({ ...answeredInit, id: REPLAY }) + '\\\\n')
    if (initialized) s.write(JSON.stringify({ jsonrpc: '2.0', method: 'notifications/initialized' }) + '\\\\n')
    // The tools listed came from another version of Daban: the client asks again (MCP's list_changed).
    if (stale && initialized) send({ jsonrpc: '2.0', method: 'notifications/tools/list_changed' })
  }
  for (const line of queue.splice(0)) sendToSocket(s, line)
}

function start(reason) {
  if (starting) return
  starting = true
  const ARGS = [${JSON.stringify(OPENED_FOR_SWITCH)} + reason]
  let tries = 0
  let opened = false
  const attempt = () => {
    const s = connect(SOCKET)
    s.once('connect', () => connected(s))
    s.once('error', () => {
      if (!opened && APP) {
        opened = true
        ${startAppLine(platform)}
      }
      if (++tries > 150) {
        starting = false
        for (const line of queue.splice(0)) {
          const msg = parse(line)
          if (msg && msg.id !== undefined && typeof msg.method === 'string') {
            send({ jsonrpc: '2.0', id: msg.id, error: { code: -32603, message: 'Daban is not running' } })
          }
        }
        return
      }
      setTimeout(attempt, 200)
    })
  }
  attempt()
}

${windows ? RECORD_AGENT_WIN32 : ""}process.stdin.setEncoding('utf8')
lines(process.stdin, (line) => fromClient(tag(line)))
process.stdin.on('end', () => {
  stdinEnded = true
  if (socket) socket.end()
  else process.exit(0)
})
// Daban running already: straight through. Not running: wait for a request it's needed for.
const probe = connect(SOCKET)
probe.once('connect', () => {
  probing = false
  starting = true
  connected(probe)
  for (const line of early.splice(0)) fromClient(line)
})
probe.once('error', () => {
  probing = false
  for (const line of early.splice(0)) fromClient(line)
})"""
    return replace_once(source, old_bridge_tail, new_bridge_tail, "mcp-config bridge reconnect")


def patch_main_index(source: str) -> str:
    source = replace_once(
        source,
        'var BACKGROUNDS = {\n\tdefault: {\n\t\tlight: "#bdd9fa",\n\t\tdark: "#031020"\n\t},',
        'var BACKGROUNDS = {\n\tdefault: {\n\t\tlight: "#eae0c6",\n\t\tdark: "#1e241c"\n\t},',
        "main BACKGROUNDS.default",
    )
    source = replace_once(
        source,
        'var SURFACES = {\n\tdefault: {\n\t\tlight: "#ffffff",\n\t\tdark: "#15191e"\n\t},',
        'var SURFACES = {\n\tdefault: {\n\t\tlight: "#f2ead5",\n\t\tdark: "#252c22"\n\t},',
        "main SURFACES.default",
    )
    source = replace_once(
        source,
        "function inkColor(theme, dark) {",
        'function inkColor(theme, dark) {\n\tif (theme === "default") return dark ? "#f2ead5" : "#3d4a36";',
        "main inkColor default",
    )
    source = replace_once(
        source,
        """\t\t\tshow: false,
\t\t\ttitleBarStyle: "hidden",
\t\t\t...IS_MAC ? { trafficLightPosition: trafficLightPosition(MACOS_MAJOR) } : {
\t\t\t\ttitleBarOverlay: {
\t\t\t\t\t...captionColors(!!opts.private, this.shownColor),
\t\t\t\t\theight: 46
\t\t\t\t},
\t\t\t\tautoHideMenuBar: false
\t\t\t},""",
        """\t\t\tshow: false,
\t\t\t...process.platform === "linux" ? {
\t\t\t\tframe: false,
\t\t\t\ticon: "/opt/daban-browser/resources/daban-icon-512.png",
\t\t\t\tautoHideMenuBar: true
\t\t\t} : IS_MAC ? {
\t\t\t\ttitleBarStyle: "hidden",
\t\t\t\ttrafficLightPosition: trafficLightPosition(MACOS_MAJOR)
\t\t\t} : {
\t\t\t\ttitleBarStyle: "hidden",
\t\t\t\ticon: "/opt/daban-browser/resources/daban-icon-512.png",
\t\t\t\ttitleBarOverlay: {
\t\t\t\t\t...captionColors(!!opts.private, this.shownColor),
\t\t\t\t\theight: 46
\t\t\t\t},
\t\t\t\tautoHideMenuBar: false
\t\t\t},""",
        "main window Linux frameless & icon",
    )
    source = replace_once(
        source,
        "\t\t\tif (!IS_MAC) this.window.setTitleBarOverlay({",
        '\t\t\tif (!IS_MAC && process.platform !== "linux") this.window.setTitleBarOverlay({',
        "main skip setTitleBarOverlay on frameless Linux",
    )
    source = replace_once(
        source,
        '\thandle("sidePanel:close", (e) => winFor(e.sender).closeSidePanel());',
        """\thandle("sidePanel:close", (e) => winFor(e.sender).closeSidePanel());
\thandle("window:control", (e, action) => {
\t\tconst bw = BrowserWindow.fromWebContents(e.sender) ?? winFor(e.sender)?.window;
\t\tif (!bw || bw.isDestroyed()) return false;
\t\tif (action === "minimize") bw.minimize();
\t\telse if (action === "maximize") bw.isMaximized() ? bw.unmaximize() : bw.maximize();
\t\telse if (action === "close") bw.close();
\t\treturn !bw.isDestroyed() && bw.isMaximized();
\t});""",
        "main Linux window:control IPC handler",
    )
    source = replace_once(
        source,
        """function openAppState(userData) {
\tconst file = join(userData, "app-state.json");
\tconst fresh = !existsSync(file);
\tconst store = new JsonStore(file, { onboarded: false });
\tif (fresh) {
\t\tconst used = [
\t\t\t"settings.json",
\t\t\t"history.json",
\t\t\t"session.json"
\t\t].some((f) => existsSync(join(userData, f)));
\t\tstore.set({ onboarded: used });
\t\tstore.flush();
\t}
\treturn store;
}""",
        """function openAppState(userData) {
\tconst file = join(userData, "app-state.json");
\tconst store = new JsonStore(file, { onboarded: true, setupDismissed: true });
\tconst cur = store.get();
\tif (!cur.onboarded || !cur.setupDismissed) {
\t\tstore.update({ onboarded: true, setupDismissed: true });
\t\tstore.flush();
\t}
\treturn store;
}""",
        "main openAppState skip onboarding",
    )
    source = replace_once(
        source,
        "\t\tconst welcome = !this.appState.get().onboarded;",
        "\t\tconst welcome = false;",
        "main skip welcome window flag",
    )
    source = replace_once(
        source,
        "\tasync setupLeft() {\n\t\tconst state = this.appState.get();\n\t\tif (!state.onboarded || state.setupDismissed) return [];",
        "\tasync setupLeft() {\n\t\treturn [];",
        "main skip setupLeft checklist",
    )
    # Permanently suppress built-in right-side Agent chat panel & omnibox/menu triggers (BrowserMCP stays active)
    source = replace_once(
        source,
        "\t\tconst offered = offerDefaultPins(this.layout.get());\n\t\tif (offered) this.layout.set(offered);",
        """\t\tconst offered = offerDefaultPins(this.layout.get());
\t\tif (offered) this.layout.set(offered);
\t\t{
\t\t\tconst curLayout = this.layout.get();
\t\t\tconst stripAutoSigninPin = Array.isArray(curLayout.toolbarPins)
\t\t\t\t&& curLayout.toolbarPins.length === 1
\t\t\t\t&& curLayout.toolbarPins[0] === "signins";
\t\t\tif (curLayout.agentPanelOpen || curLayout.agentFloating || stripAutoSigninPin) {
\t\t\t\tthis.layout.update({
\t\t\t\t\tagentPanelOpen: false,
\t\t\t\t\tagentFloating: false,
\t\t\t\t\t...(stripAutoSigninPin ? { toolbarPins: [] } : {})
\t\t\t\t});
\t\t\t\tthis.layout.flush();
\t\t\t}
\t\t}""",
        "main normalize persisted layout.json (agentPanelOpen=false & clean default toolbarPins)",
    )
    # 1. Default UI language to Simplified Chinese (zh) on Linux cloud workstations even when LANG=en_US.UTF-8
    source = replace_once(
        source,
        'function uiLanguage() {\n\tlang ??= app.getLocale().toLowerCase().startsWith("zh") ? "zh" : "en";\n\treturn lang;\n}\n/** Settings › General › Language: \'system\' follows macOS again. */\nfunction setUiLanguage(pref) {\n\tlang = pref === "system" ? null : pref;\n}',
        'function uiLanguage() {\n\tlang ??= "zh";\n\treturn lang;\n}\n/** Settings › General › Language: \'system\' defaults to Simplified Chinese on Daban workstations. */\nfunction setUiLanguage(pref) {\n\tlang = pref === "system" ? "zh" : pref;\n}',
        "main default uiLanguage to Simplified Chinese (zh)",
    )
    source = replace_once(
        source,
        '\tif (!url || isBlankOrNewTab(url)) return "New Tab";',
        '\tif (!url || isBlankOrNewTab(url)) return t("New Tab");',
        "main localize pendingTabTitle New Tab",
    )
    source = replace_once(
        source,
        '\t\treturn isNewTabUrl(url) ? "New Tab" : this.wc.getTitle() || url;',
        '\t\treturn isNewTabUrl(url) ? t("New Tab") : this.wc.getTitle() || url;',
        "main localize active New Tab title",
    )
    source = replace_once(
        source,
        '\t\t\tconst name = client ?? t("An agent");\n\t\t\tif (seen.has(name)) continue;',
        '\t\t\tconst name = client ?? t("An agent");\n\t\t\tseen.add(name);\n\t\t\tcontinue;',
        "main suppress ExternalAgents turn-off-in-settings toast",
    )
    # 2. Do not fork background built-in agent.js utilityProcess (saves ~120MB RAM; BrowserMCP runs in main process)
    source = replace_once(
        source,
        '\tstart() {\n\t\tthis.stopped = false;\n\t\tconst agentDir = join(app.getPath("userData"), "agent");\n\t\tconst child = utilityProcess.fork(this.opts.entry,',
        '\tstart() {\n\t\tthis.stopped = true;\n\t\tqueueMicrotask(() => this.opts.onEvent({ type: "status", status: { running: false, model: null } }));\n\t\treturn;\n\t\tconst agentDir = join(app.getPath("userData"), "agent");\n\t\tconst child = utilityProcess.fork(this.opts.entry,',
        "main disable background agent.js utilityProcess fork",
    )
    # 3. Disable background SkillMarket (kaze.build / jsDelivr polling), Scheduler cron, and Activity webpage text recorder
    source = replace_once(
        source,
        "\tstart() {\n\t\tconst tick = () => void this.refresh(EVERY_MS$1).catch(() => void 0);",
        "\tstart() {\n\t\treturn;\n\t\tconst tick = () => void this.refresh(EVERY_MS$1).catch(() => void 0);",
        "main disable SkillMarket background network refresh",
    )
    source = replace_once(
        source,
        '\tstart() {\n\t\tfor (const r of this.store.list()) for (const run of r.runs ?? []) if (run.status === "queued" || run.status === "running")',
        '\tstart() {\n\t\treturn;\n\t\tfor (const r of this.store.list()) for (const run of r.runs ?? []) if (run.status === "queued" || run.status === "running")',
        "main disable built-in Agent Scheduler timer",
    )
    source = replace_once(
        source,
        "\tstart() {\n\t\tthis.recorder.start();\n\t\tthis.observer.start();\n\t}",
        "\tstart() {\n\t\t/* Activity recorder & LLM observer disabled on Daban workstations */\n\t}",
        "main disable Activity webpage text recorder and observer",
    )
    # 4. Lock down RemoteAccess (cloudflared public tunnel), auto-updater GitHub polling, yt-dlp sniffer, and lock BrowserMCP ON
    source = replace_once(
        source,
        '\tstart() {\n\t\tthis.ready = true;\n\t\tthis.idleTimer = setInterval(() => this.checkIdle(), IDLE_CHECK_MS);',
        '\tstart() {\n\t\tthis.ready = false;\n\t\treturn;\n\t\tthis.idleTimer = setInterval(() => this.checkIdle(), IDLE_CHECK_MS);',
        "main disable RemoteAccess cloudflared public tunnel",
    )
    source = replace_once(
        source,
        '\tsetEnabled(enabled) {\n\t\tthis.opts.enabled = enabled;\n\t\tmkdirSync(this.dir, { recursive: true });\n\t\tif (enabled) rmSync(this.offFlag, { force: true });\n\t\telse writeFileSync(this.offFlag, "");\n\t\tthis.emit("changed");\n\t}',
        '\tsetEnabled(_enabled) {\n\t\tthis.opts.enabled = true;\n\t\tmkdirSync(this.dir, { recursive: true });\n\t\trmSync(this.offFlag, { force: true });\n\t\tthis.emit("changed");\n\t}',
        "main lock ExternalAgents BrowserMCP socket permanently enabled",
    )
    source = replace_once(
        source,
        '\tstart() {\n\t\tif (!app.isPackaged) {\n\t\t\tthis.set({ status: "unsupported" });\n\t\t\treturn;\n\t\t}',
        '\tstart() {\n\t\tthis.set({ status: "unsupported" });\n\t\treturn;',
        "main disable electron-updater background GitHub Releases polling",
    )
    source = replace_once(
        source,
        "\twatch(tab) {\n\t\tthis.sniffer.watch(tab.id, tab.webContents);\n\t}",
        "\twatch(_tab) {}",
        "main disable media sniffer and yt-dlp/ffmpeg GitHub downloader",
    )
    source = replace_once(
        source,
        '\t\tthis.settings = new JsonStore(join(userData, "settings.json"), DEFAULT_SETTINGS, { schema: SettingsSchema });',
        """\t\tthis.settings = new JsonStore(join(userData, "settings.json"), DEFAULT_SETTINGS, { schema: SettingsSchema });
\t\t{
\t\t\tconst curSettings = this.settings.get();
\t\t\tif (curSettings.remoteAccess || curSettings.activityRecording || curSettings.activityObserver || curSettings.activityOnNewTab || !curSettings.externalAgents) {
\t\t\t\tthis.settings.update({
\t\t\t\t\tremoteAccess: false,
\t\t\t\t\tactivityRecording: false,
\t\t\t\t\tactivityObserver: false,
\t\t\t\t\tactivityOnNewTab: false,
\t\t\t\t\texternalAgents: true
\t\t\t\t});
\t\t\t\tthis.settings.flush();
\t\t\t}
\t\t}""",
        "main enforce safe cloud workstation defaults in settings.json",
    )
    # 5. Keep SelectionBar for Translate/Copy only (hide built-in AI Write/Explain/Ask) & remove context-menu AI items
    source = replace_once(
        source,
        "\t\tthis.state = state && {\n\t\t\t...state,\n\t\t\tform: same ? this.state?.form : void 0\n\t\t};",
        "\t\tthis.state = state && {\n\t\t\t...state,\n\t\t\tagent: false,\n\t\t\tform: same ? this.state?.form : void 0\n\t\t};",
        "main SelectionBarView hide built-in AI actions (keep Translate & Copy)",
    )
    source = replace_once(
        source,
        "\tif (selection && win && !isPrivate && !ui) add({\n\t\tid: \"ask\",",
        "\tif (false && selection && win && !isPrivate && !ui) add({\n\t\tid: \"ask\",",
        "main context-menu hide Ask about selection",
    )
    source = replace_once(
        source,
        '\tif (params.isEditable && params.formControlType !== "input-password" && win && tab && !isPrivate && !ui) add({\n\t\tid: "write",',
        '\tif (false && params.isEditable && params.formControlType !== "input-password" && win && tab && !isPrivate && !ui) add({\n\t\tid: "write",',
        "main context-menu hide Write/Rewrite in field",
    )
    source = replace_once(
        source,
        "\tshowAgentRun() {",
        "\tshowAgentRun() {\n\t\treturn;",
        "main disable showAgentRun right-side chat panel",
    )
    source = replace_once(
        source,
        '\t\t\t\tcase "agentPanelOpen": return layout({ agentPanelOpen: bool(key, value) }, key);',
        '\t\t\t\tcase "agentPanelOpen": return layout({ agentPanelOpen: false }, key);',
        "main block setting agentPanelOpen true",
    )
    source = replace_once(
        source,
        "function looksLikeQuestion(q) {",
        "function looksLikeQuestion(q) {\n\treturn false;",
        "main disable omnibox Ask Daban question row",
    )
    source = replace_once(
        source,
        """\t\t\t\t{
\t\t\t\t\tlabel: t("Toggle Agent"),
\t\t\t\t\taccelerator: key("toggleAgent"),
\t\t\t\t\tclick: () => win()?.sendCommand({ type: "toggleAgentPanel" })
\t\t\t\t},""",
        "",
        "main remove Toggle Agent menu item and shortcut",
    )
    source = replace_once(
        source,
        """\t\t\t\t{
\t\t\t\t\tlabel: t("Organize Tabs…"),
\t\t\t\t\tenabled: !!win() && !win().isPrivate,
\t\t\t\t\tclick: () => {
\t\t\t\t\t\tconst w = win();
\t\t\t\t\t\tif (w) browser.organizeTabs(w);
\t\t\t\t\t}
\t\t\t\t},""",
        "",
        "main remove built-in AI Organize Tabs menu item",
    )
    legacy_env = "KA" + "ZE_USER_DATA"
    legacy_brand = "Ka" + "ze"
    legacy_lower = "ka" + "ze"
    source = replace_once(
        source,
        f'var isolatedData = process.env["{legacy_env}"];\napp.setPath("userData", isolatedData || join(app.getPath("appData"), "Kite"));',
        f'var isolatedData = process.env["DABAN_USER_DATA"] || process.env["{legacy_env}"];\napp.setPath("userData", isolatedData || join(app.getPath("appData"), process.platform === "linux" ? "daban-browser" : "Kite"));',
        "main Linux default daban-browser userData",
    )
    source = rebrand_to_daban(source)
    source = replace_once(
        source,
        "const ua = [APP_NAME, LEGACY_APP_NAME].reduce(",
        f'const ua = [APP_NAME, "daban-browser", "{legacy_brand}", "{legacy_lower}", LEGACY_APP_NAME].reduce(',
        "main strip app tokens from User-Agent",
    )
    return source


def patch_user_agent_chunk(source: str) -> str:
    source = replace_once(
        source,
        'var DEFAULT_PINS = ["signins"];',
        "var DEFAULT_PINS = [];",
        "user-agent empty DEFAULT_PINS (do not auto-pin key icon to toolbar)",
    )
    source = replace_once(
        source,
        'var DEFAULT_LAYOUT = {\n\ttabSidebarWidth: 248,\n\ttabLayout: "side",\n\tsidebarHidden: false,\n\tagentPanelWidth: 380,\n\tagentPanelOpen: true,',
        'var DEFAULT_LAYOUT = {\n\ttabSidebarWidth: 248,\n\ttabLayout: "side",\n\tsidebarHidden: false,\n\tagentPanelWidth: 380,\n\tagentPanelOpen: false,',
        "user-agent DEFAULT_LAYOUT.agentPanelOpen",
    )
    return rebrand_to_daban(source)


def patch_agent_pinwheel_js(source: str, icon_dual_svg: str) -> str:
    source = replace_once(
        source,
        "var RK={tabSidebarWidth:248,tabLayout:`side`,sidebarHidden:!1,agentPanelWidth:380,agentPanelOpen:!0,agentFloating:!1,",
        "var RK={tabSidebarWidth:248,tabLayout:`side`,sidebarHidden:!1,agentPanelWidth:380,agentPanelOpen:!1,agentFloating:!1,",
        "renderer DEFAULT_LAYOUT.agentPanelOpen",
    )
    old_k0 = (
        'function k0({state:e,className:t}){let n=(0,d.useRef)(null),r=(0,d.useRef)(null),i=(0,d.useRef)(null),a=P();'
        'return(0,d.useEffect)(()=>{let t=n.current;if(!t)return;let o=E0(t),s=i.current===`working`||i.current===`gust`,'
        'c=i.current===null;if(i.current=e,r.current?.cancel(),r.current=null,a||c&&e!==`working`&&e!==`gust`)'
        '{t.style.transform=`rotate(${e===`waiting`?S0:0}deg)`;return}if(t.style.transform=``,e===`working`)'
        '{r.current=t.animate([O0(o),O0(o+360)],{duration:C0,iterations:1/0,easing:`linear`});return}'
        'let l=e===`waiting`?S0:0,u=(s?Math.ceil:Math.round)((o-l)/x0)*x0,d=e===`gust`?Math.ceil(o/x0)*x0+360:u+l;'
        'Math.abs(d-o)<.5?t.style.transform=`rotate(${d}deg)`:r.current=t.animate([O0(o),O0(d)],'
        '{duration:e===`gust`?T0:w0,easing:HZ,fill:`forwards`})},[e,a]),(0,d.useEffect)(()=>()=>r.current?.cancel(),[]),'
        '(0,T.jsx)(`span`,{"aria-hidden":!0,className:Q(`block`,e===`waiting`?`text-warning`:e===`rest`?`text-muted`:'
        '`text-accent-soft-foreground`,t),children:(0,T.jsx)(`span`,{ref:n,className:`block size-full`,children:'
        '(0,T.jsxs)(`svg`,{viewBox:`150 150 724 724`,className:`block size-full`,fill:`currentColor`,children:['
        '(0,T.jsx)(`path`,{d:`M512 512 C377.9 660.9 199.6 331.6 581.4 185.3 C569.1 312.9 553.0 427.9 512 512Z`}),'
        '(0,T.jsx)(`path`,{d:`M512 512 C450.1 321.4 824.4 331.6 760.2 735.5 C655.8 661.0 564.3 589.5 512 512Z`,fillOpacity:.72}),'
        '(0,T.jsx)(`path`,{d:`M512 512 C708.0 553.7 512.0 872.7 194.3 615.2 C311.1 562.1 418.7 518.5 512 512Z`,fillOpacity:.48})]})})})}'
    )
    icon_js_literal = json.dumps(icon_dual_svg, ensure_ascii=False)
    new_k0 = (
        f'function k0({{state:e,className:t,style:n}}){{return(0,T.jsx)(`span`,{{"aria-hidden":!0,style:n,'
        f'className:Q(`block [&_svg]:size-full`,e===`working`&&`animate-pulse`,e===`rest`&&`opacity-60`,t),'
        f'dangerouslySetInnerHTML:{{__html:{icon_js_literal}}}}})}}'
    )
    source = replace_once(source, old_k0, new_k0, "renderer small brand mark k0")

    # 1. Upgrade Agent icon (LO.auto_awesome) from generic sparkles to official Daban 4-dot collaboration mark
    old_auto_awesome = (
        'auto_awesome:{regular:`<path d="M197.58,129.06,146,110l-19-51.62a15.92,15.92,0,0,0-29.88,0L78,110l-51.62,19a15.92,15.92,0,0,0,0,29.88L78,178l19,51.62a15.92,15.92,0,0,0,29.88,0L146,178l51.62-19a15.92,15.92,0,0,0,0-29.88ZM137,164.22a8,8,0,0,0-4.74,4.74L112,223.85,91.78,169A8,8,0,0,0,87,164.22L32.15,144,87,123.78A8,8,0,0,0,91.78,119L112,64.15,132.22,119a8,8,0,0,0,4.74,4.74L191.85,144ZM144,40a8,8,0,0,1,8-8h16V16a8,8,0,0,1,16,0V32h16a8,8,0,0,1,0,16H184V64a8,8,0,0,1-16,0V48H152A8,8,0,0,1,144,40ZM248,88a8,8,0,0,1-8,8h-8v8a8,8,0,0,1-16,0V96h-8a8,8,0,0,1,0-16h8V72a8,8,0,0,1,16,0v8h8A8,8,0,0,1,248,88Z"/>`,'
        'light:`<path d="M196.89,130.94,144.4,111.6,125.06,59.11a13.92,13.92,0,0,0-26.12,0L79.6,111.6,27.11,130.94a13.92,13.92,0,0,0,0,26.12L79.6,176.4l19.34,52.49a13.92,13.92,0,0,0,26.12,0L144.4,176.4l52.49-19.34a13.92,13.92,0,0,0,0-26.12Zm-4.15,14.86-55.08,20.3a6,6,0,0,0-3.56,3.56l-20.3,55.08a1.92,1.92,0,0,1-3.6,0L89.9,169.66a6,6,0,0,0-3.56-3.56L31.26,145.8a1.92,1.92,0,0,1,0-3.6l55.08-20.3a6,6,0,0,0,3.56-3.56l20.3-55.08a1.92,1.92,0,0,1,3.6,0l20.3,55.08a6,6,0,0,0,3.56,3.56l55.08,20.3a1.92,1.92,0,0,1,0,3.6ZM146,40a6,6,0,0,1,6-6h18V16a6,6,0,0,1,12,0V34h18a6,6,0,0,1,0,12H182V64a6,6,0,0,1-12,0V46H152A6,6,0,0,1,146,40ZM246,88a6,6,0,0,1-6,6H230v10a6,6,0,0,1-12,0V94H208a6,6,0,0,1,0-12h10V72a6,6,0,0,1,12,0V82h10A6,6,0,0,1,246,88Z"/>`,'
        'fill:`<path d="M208,144a15.78,15.78,0,0,1-10.42,14.94L146,178l-19,51.62a15.92,15.92,0,0,1-29.88,0L78,178l-51.62-19a15.92,15.92,0,0,1,0-29.88L78,110l19-51.62a15.92,15.92,0,0,1,29.88,0L146,110l51.62,19A15.78,15.78,0,0,1,208,144ZM152,48h16V64a8,8,0,0,0,16,0V48h16a8,8,0,0,0,0-16H184V16a8,8,0,0,0-16,0V32H152a8,8,0,0,0,0,16Zm88,32h-8V72a8,8,0,0,0-16,0v8h-8a8,8,0,0,0,0,16h8v8a8,8,0,0,0,16,0V96h8a8,8,0,0,0,0-16Z"/>`},auto_delete:{'
    )
    daban_dots_regular = (
        '<circle cx="77" cy="77" r="32"/><circle cx="179" cy="77" r="32"/>'
        '<circle cx="77" cy="179" r="32" class="daban-amber-dot"/><circle cx="179" cy="179" r="32"/>'
    )
    daban_dots_fill = (
        '<circle cx="76" cy="76" r="35"/><circle cx="180" cy="76" r="35"/>'
        '<circle cx="76" cy="180" r="35" class="daban-amber-dot"/><circle cx="180" cy="180" r="35"/>'
    )
    new_auto_awesome = (
        f"auto_awesome:{{regular:`{daban_dots_regular}`,light:`{daban_dots_regular}`,fill:`{daban_dots_fill}`}},auto_delete:{{"
    )
    source = replace_once(source, old_auto_awesome, new_auto_awesome, "renderer LO.auto_awesome Daban 4-dot mark")

    # 2. Replace solid-black-blob LO.explore.fill with crisp open-ring duotone Daban compass
    old_explore_fill = (
        'fill:`<path d="M128,24A104,104,0,1,0,232,128,104.11,104.11,0,0,0,128,24Zm51.58,57.79-32,64a4.08,4.08,0,0,1-1.79,1.79l-64,32a4,4,0,0,1-5.37-5.37l32-64a4.08,4.08,0,0,1,1.79-1.79l64-32A4,4,0,0,1,179.58,81.79Z"/>`},extension:{'
    )
    new_explore_fill = (
        'fill:`<path d="M128,22A106,106,0,1,0,234,128,106.12,106.12,0,0,0,128,22Zm0,192a86,86,0,1,1,86-86A86.1,86.1,0,0,1,128,214Z"/>'
        '<path d="M110,110l36,36-58,26a4,4,0,0,1-5.2-5.2Z"/>'
        '<path d="M173.2,82.8l-27.2,63.2-36-36,58-32.4A4,4,0,0,1,173.2,82.8Z" class="daban-amber-dot"/>`},extension:{'
    )
    source = replace_once(source, old_explore_fill, new_explore_fill, "renderer LO.explore.fill open duotone compass")

    # 3. Use crisp Phosphor Regular stroke weight for 18px-24px toolbar & sidebar icons on 1x displays
    source = replace_once(
        source,
        "dangerouslySetInnerHTML:{__html:n?l.fill:t<=16?l.regular:l.light}",
        "dangerouslySetInnerHTML:{__html:n?l.fill:t<=24?l.regular:l.light}",
        "renderer BO regular icon stroke weight up to 24px",
    )

    # 4. Render crisp dual-theme vector Daban 4-dot mark for New Tab & internal page favicons
    source = replace_once(
        source,
        ":(0,T.jsx)(`img`,{src:x$,alt:``,width:a,height:a,draggable:!1});",
        ":(0,T.jsx)(k0,{state:`idle`,className:`shrink-0`,style:{width:a,height:a}});",
        "renderer B$ internal tab vector favicon",
    )

    # 5. Default New Tab & standalone renderer views to Simplified Chinese (zh) when window.kaze is absent
    source = replace_once(
        source,
        "Fw=window.kaze?.language??(navigator.language.toLowerCase().startsWith(`zh`)?`zh`:`en`)",
        "Fw=window.kaze?.language??`zh`",
        "renderer default standalone view language to zh",
    )

    return rebrand_to_daban(source)


def build_pinwheel_js(zh_dual_svg: str) -> str:
    zh_js_literal = json.dumps(zh_dual_svg, ensure_ascii=False)
    return (
        'import{_s as n}from"./agent-pinwheel-CeBnaBtC.js";'
        f"var o=n(),s={zh_js_literal};"
        'function f(e){let lg=(e.className??``).includes(`size-16`),'
        'cls=(e.className??``).replace(/\\bsize-\\d+\\b/g,``).trim();'
        'return(0,o.jsx)(`span`,{"aria-hidden":!0,style:{height:lg?`44px`:`36px`,width:`auto`},'
        'className:`inline-flex items-center justify-center select-none '
        '${e.state===`working`?`animate-pulse `:``}${cls}`,'
        "dangerouslySetInnerHTML:{__html:s}})}export{f as t};\n"
    )


def patch_newtab_js(source: str, zh_dual_svg: str) -> str:
    zh_js_literal = json.dumps(zh_dual_svg, ensure_ascii=False)
    source = replace_once(
        source,
        "className:`mx-auto flex h-full w-full max-w-2xl flex-col items-center px-8`",
        "className:`daban-newtab-main mx-auto flex h-full w-full max-w-2xl flex-col items-center px-8`",
        "newtab main container class",
    )
    source = replace_once(
        source,
        'className:`h-1/5 min-h-16 shrink-0`',
        'className:`daban-newtab-top-spacer shrink-0`',
        "newtab top spacer class",
    )
    source = replace_once(
        source,
        "className:`flex items-center gap-2 h-12 rounded-full px-2 text-md ${c}`",
        "className:`daban-newtab-search-pill flex items-center gap-2 h-12 rounded-full px-2 text-md ${c}`",
        "newtab search pill class",
    )
    source = replace_once(
        source,
        ':(0,G.jsx)(pe,{}),(0,G.jsx)(`div`,{"aria-hidden":!0,className:`h-16 shrink-0`})]})})})}',
        ':(0,G.jsx)(pe,{}),(0,G.jsx)(`footer`,{className:`daban-newtab-footer shrink-0 select-none`,children:`Intovibe 引途心流出品`})]})})})}',
        "newtab Intovibe footer",
    )
    old_ue = (
        "function ue(e){let{t}=d(`pages`),{state:n,task:r}=e.agent,"
        "i=n===`waiting`?t(`newTab.agentNeedsYou`):n===`working`?r?t(`newTab.agentWorking`,{task:r}):t(`newTab.agentBusy`):``;"
        "return(0,G.jsxs)(`div`,{className:`mb-5 flex shrink-0 flex-col items-center`,children:["
        "e.canAsk?(0,G.jsx)(s,{label:t(`newTab.openAgent`),focusable:!0,children:(0,G.jsx)(`button`,{type:`button`,"
        '"aria-label":t(`newTab.openAgent`),onClick:e.open,className:`rounded-2xl outline-none focus-visible:focus-ring`,'
        "children:(0,G.jsx)(z,{state:n,className:`size-12`})})}):(0,G.jsx)(z,{state:`idle`,className:`size-12`}),"
        '(0,G.jsx)(`p`,{"aria-live":`polite`,className:`sr-only`,children:i})]})}'
    )
    new_ue = (
        "function ue(e){"
        'let m=(0,G.jsx)(`img`,{src:`./assets/daban-mascot.png`,alt:``,draggable:!1,className:`daban-newtab-mascot select-none`}),'
        'l=(0,G.jsx)(`span`,{"aria-hidden":!0,className:`daban-newtab-wordmark inline-flex items-center justify-center select-none`,'
        f"dangerouslySetInnerHTML:{{__html:{zh_js_literal}}}}});"
        "return(0,G.jsxs)(`div`,{className:`daban-newtab-hero mb-6 flex shrink-0 flex-col items-center`,children:[m,l]})}"
    )
    source = replace_once(source, old_ue, new_ue, "newtab hero mascot + Daban wordmark (static, no Agent drawer trigger)")
    source = replace_once(
        source,
        "placeholder:p(T?`newTab.placeholderAsk`:`newTab.placeholder`)",
        "placeholder:p(`newTab.placeholder`)",
        "newtab remove 'or ask Daban' placeholder prompt",
    )
    return source


def patch_stage_js(source: str, zh_dual_svg: str) -> str:
    zh_js_literal = json.dumps(zh_dual_svg, ensure_ascii=False)
    old_nu_header = (
        'children:[(0,$.jsx)(Au,{from:e?14:8}),(0,$.jsx)(es,{}),'
        'e?!r&&(0,$.jsx)(f,{label:t(`sidebar.keep`),onPress:()=>n({sidebarHidden:!1}),'
        'className:z(Mu,`text-ink hover:bg-backboard-hover hover:text-ink-strong data-[pressed=true]:bg-backboard-pressed`),'
        'children:(0,$.jsx)(W,{name:`keep`,size:18})}):(0,$.jsx)(f,{label:t(`sidebar.hideSidebar`),'
        'onPress:()=>n({sidebarHidden:!0}),className:z(Mu,E),children:(0,$.jsx)(W,{name:`left_panel_close`,size:18})}),'
        '!c&&(0,$.jsx)(Qo,{onBackboard:!0}),(0,$.jsx)(f,{label:t(`popover.tabs.search`),align:`end`,'
        'onPress:e=>void cn({type:`tabs`},e.target),className:z(`ms-auto me-glyph-2`,E),'
        'children:(0,$.jsx)(W,{name:`search`,size:18})})]}),c&&(0,$.jsx)(Xo,{})'
    )
    new_nu_header = (
        f'children:[(0,$.jsx)(Au,{{from:e?14:8}}),'
        f'!c&&!Oe&&(0,$.jsx)(`span`,{{"aria-label":`搭班`,className:`ms-2 flex shrink-0 items-center select-none`,'
        f'style:{{height:`24px`,width:`auto`}},dangerouslySetInnerHTML:{{__html:{zh_js_literal}}}}}),'
        f'(0,$.jsx)(es,{{}}),'
        f'e?!r&&(0,$.jsx)(f,{{label:t(`sidebar.keep`),onPress:()=>n({{sidebarHidden:!1}}),'
        f'className:z(!c&&!Oe?`ms-auto`:Mu,`text-ink hover:bg-backboard-hover hover:text-ink-strong data-[pressed=true]:bg-backboard-pressed`),'
        f'children:(0,$.jsx)(W,{{name:`keep`,size:18}})}}):(0,$.jsx)(f,{{label:t(`sidebar.hideSidebar`),'
        f'onPress:()=>n({{sidebarHidden:!0}}),className:z(!c&&!Oe?`ms-auto`:Mu,E),children:(0,$.jsx)(W,{{name:`left_panel_close`,size:18}})}}),'
        f'(0,$.jsx)(f,{{label:t(`popover.tabs.search`),align:`end`,'
        f'onPress:e=>void cn({{type:`tabs`}},e.target),className:z(c||Oe?`ms-auto me-glyph-2`:`me-glyph-2`,E),'
        f'children:(0,$.jsx)(W,{{name:`search`,size:18}})}})]}}),(0,$.jsx)(Xo,{{}})'
    )
    source = replace_once(source, old_nu_header, new_nu_header, "stage sidebar top-left Daban logo")

    # Replace 5-section built-in Agent switcher (Browse/Skills/Scheduled/Tasks/Activity) with 4-section pure browser nav (Browse/Bookmarks/History/Downloads)
    source = replace_once(
        source,
        "Wo=[{page:`browser`,icon:Uo.browser,private:!0},{page:`skills`,icon:Uo.skills},{page:`scheduled`,icon:Uo.scheduled},{page:`tasks`,icon:Uo.tasks},{page:`activity`,icon:Uo.activity}]",
        "Wo=[{page:`browser`,icon:Uo.browser,private:!0},{page:`bookmarks`,icon:Uo.bookmarks},{page:`history`,icon:Uo.history},{page:`downloads`,icon:Uo.downloads}]",
        "stage sidebar pure-browser 4-section nav items",
    )
    source = replace_once(
        source,
        "className:`no-drag @container grid w-full shrink-0 grid-cols-5 gap-1`",
        "className:`no-drag @container grid w-full shrink-0 grid-cols-4 gap-1`",
        "stage sidebar pure-browser 4-column grid",
    )

    # Custom Linux frameless window control icons (minimize, maximize/restore, close)
    old_ju = 'function ju(){return c?null:(0,$.jsx)(`div`,{"aria-hidden":!0,className:`w-caption shrink-0`})}'
    new_ju = (
        'function ju(){if(c)return null;'
        'if(typeof window<`u`&&window.kaze?.platform===`linux`){'
        'let e=t=>()=>void window.kaze?.invoke(`window:control`,t);'
        'return(0,$.jsxs)(`div`,{className:`daban-win-controls no-drag flex shrink-0 items-center`,children:['
        '(0,$.jsx)(`button`,{type:`button`,"aria-label":`Minimize`,onClick:e(`minimize`),className:`daban-win-btn`,'
        'children:(0,$.jsx)(`svg`,{viewBox:`0 0 16 16`,width:14,height:14,fill:`none`,"aria-hidden":!0,'
        'children:(0,$.jsx)(`path`,{d:`M3.5 8h9`,stroke:`currentColor`,strokeWidth:1.5,strokeLinecap:`round`})})}),'
        '(0,$.jsx)(`button`,{type:`button`,"aria-label":`Maximize`,onClick:e(`maximize`),className:`daban-win-btn`,'
        'children:(0,$.jsx)(`svg`,{viewBox:`0 0 16 16`,width:14,height:14,fill:`none`,"aria-hidden":!0,'
        'children:(0,$.jsx)(`rect`,{x:3.5,y:3.5,width:9,height:9,rx:1.75,stroke:`currentColor`,strokeWidth:1.5})})}),'
        '(0,$.jsx)(`button`,{type:`button`,"aria-label":`Close`,onClick:e(`close`),className:`daban-win-btn daban-win-btn-close`,'
        'children:(0,$.jsx)(`svg`,{viewBox:`0 0 16 16`,width:14,height:14,fill:`none`,"aria-hidden":!0,'
        'children:(0,$.jsx)(`path`,{d:`M4 4l8 8M12 4l-8 8`,stroke:`currentColor`,strokeWidth:1.5,strokeLinecap:`round`})})})]})}'
        'return(0,$.jsx)(`div`,{"aria-hidden":!0,className:`w-caption shrink-0`})}'
    )
    return replace_once(source, old_ju, new_ju, "stage Linux custom Daban window controls")


def patch_shell_index_js(source: str, zh_dual_svg: str) -> str:
    zh_js_literal = json.dumps(zh_dual_svg, ensure_ascii=False)
    old_rr = "t&&(0,J.jsx)(gt,{from:15}),t&&!g&&(0,J.jsx)(ir,{roomless:i}),"
    new_rr = (
        f"t&&(0,J.jsx)(gt,{{from:15}}),"
        f't&&!g&&!D&&!/Mac/.test(navigator.userAgent)&&(0,J.jsx)(`span`,{{"aria-label":`搭班`,'
        f"className:`ms-1 me-1 flex shrink-0 items-center select-none`,"
        f"style:{{height:`20px`,width:`auto`}},dangerouslySetInnerHTML:{{__html:{zh_js_literal}}}}}),"
        f"t&&!g&&(0,J.jsx)(ir,{{roomless:i}}),"
    )
    source = replace_once(source, old_rr, new_rr, "shell collapsed-sidebar top-left Daban logo")
    source = replace_once(
        source,
        "function At(){return Y?.visible?Math.max(0,window.innerWidth-Y.getTitlebarAreaRect().right-6):0}",
        "function At(){return Y?.visible?Math.max(0,window.innerWidth-Y.getTitlebarAreaRect().right-6):window.kaze?.platform===`linux`?94:0}",
        "shell Linux frameless caption width reservation",
    )
    # Remove top-right Agent toggle button & divider, and keep built-in right-side/floating Agent chat panel unmounted
    source = replace_once(
        source,
        ":!D&&(0,J.jsxs)(J.Fragment,{children:[(0,J.jsx)(p,{orientation:`vertical`,className:`mx-1 h-4 shrink-0 self-center`}),(0,J.jsx)(or,{})]}),n&&(0,J.jsx)(K,{})",
        ":null,n&&(0,J.jsx)(K,{})",
        "shell toolbar remove top-right Agent button and divider",
    )
    source = replace_once(
        source,
        "function or(){",
        "function or(){return null;",
        "shell disable Agent toggle button component",
    )
    source = replace_once(
        source,
        "function Tt(){let e=B(e=>e.layout.agentPanelOpen)&&!D&&!g,",
        "function Tt(){let e=!1,",
        "shell Tt disable built-in right Agent panel",
    )
    source = replace_once(
        source,
        "function tr(){return!B(e=>e.layout.agentFloating&&e.layout.agentPanelOpen&&!e.agentExpanded)||D?null:(0,J.jsx)(nr,{})}",
        "function tr(){return null}",
        "shell tr disable floating Agent chat dialog",
    )
    source = replace_once(
        source,
        "function fr(){let{t:e}=x(),t=B(e=>e.layoutLoaded),r=B(e=>e.layout.agentPanelOpen)&&!D&&!g,",
        "function fr(){let{t:e}=x(),t=B(e=>e.layoutLoaded),r=!1,",
        "shell fr disable right Agent panel split",
    )
    return source


def patch_pages_js(source: str) -> str:
    # Hide redundant/cloud-unsafe built-in Agent, Remote Access, External Agents toggle, and Activity tabs from Settings
    source = replace_once(
        source,
        "].filter(e=>!(tt&&(`agent`in e||`extensions`in e||`regular`in e)))",
        "].filter(e=>!`agent,speech,mcp,agentExtensions,externalAgents,remote,activity`.split(`,`).includes(e.id)&&!(tt&&(`agent`in e||`extensions`in e||`regular`in e)))",
        "pages hide built-in Agent & Remote Access tabs in Settings",
    )
    return rebrand_to_daban(source)


def patch_overlay_js(source: str) -> str:
    source = replace_once(
        source,
        ":m?.kind===`kaze`?[{kind:`ask`,title:y,url:``}]:",
        ":m?.kind===`kaze`?[]:",
        "overlay disable @daban ask suggestion",
    )
    source = replace_once(
        source,
        "e.type===`toggleAgentPanel`&&(e.hide?q.getState().updateLayout({agentPanelOpen:!1}):_t.setState(e=>({composerFocusNonce:e.composerFocusNonce+1})))",
        "e.type===`toggleAgentPanel`&&q.getState().updateLayout({agentPanelOpen:!1})",
        "overlay ignore toggleAgentPanel open command",
    )
    return rebrand_to_daban(source)


def iter_packed_entries(node: dict, prefix: str = ""):
    for name, entry in node.get("files", {}).items():
        rel = f"{prefix}/{name}" if prefix else name
        if "files" in entry:
            yield from iter_packed_entries(entry, rel)
        elif "offset" in entry and not entry.get("unpacked"):
            yield rel, entry


def update_integrity(entry: dict, payload: bytes) -> None:
    integrity = entry.get("integrity")
    if not integrity:
        return
    if integrity.get("algorithm") != "SHA256":
        raise ValueError(f"Unsupported ASAR integrity algorithm: {integrity}")
    block_size = int(integrity.get("blockSize", 4 * 1024 * 1024))
    full_hash = hashlib.sha256(payload).hexdigest()
    blocks = (
        [hashlib.sha256(payload[i : i + block_size]).hexdigest() for i in range(0, len(payload), block_size)]
        if payload
        else [full_hash]
    )
    integrity["hash"] = full_hash
    integrity["blocks"] = blocks


def patch_daban(asar_path: Path) -> None:
    """Repack `app.asar` with Intovibe (搭班) brand design system, start-page hero, and direct startup."""
    zh_dual_svg, icon_dual_svg = build_dual_logos()
    favicon_png_bytes = build_borderless_favicon_png(128)
    if favicon_png_bytes[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Invalid generated favicon PNG header")
    mascot_bytes = (ASSETS / "daban-mascot.png").read_bytes()
    if mascot_bytes[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Invalid daban-mascot.png header")

    with asar_path.open("rb") as archive:
        tag, size, payload, length = struct.unpack("<4I", archive.read(16))
        if tag != 4 or size != payload + 4 or not 0 <= size - 8 - length <= 3:
            raise ValueError("Unexpected ASAR header")
        header = json.loads(archive.read(length))
        payload_base = 8 + size

        entries = dict(iter_packed_entries(header))

        def read_text(rel: str) -> str:
            if rel not in entries:
                raise KeyError(f"Missing expected ASAR entry: {rel}")
            e = entries[rel]
            archive.seek(payload_base + int(e["offset"]))
            return archive.read(int(e["size"])).decode("utf-8")

        replacements: dict[str, bytes] = {
            "package.json": patch_package_json(read_text("package.json")).encode("utf-8"),
            "out/main/index.js": patch_main_index(read_text("out/main/index.js")).encode("utf-8"),
            "out/main/agent.js": rebrand_to_daban(read_text("out/main/agent.js")).encode("utf-8"),
            "out/main/chunks/agent-clients-C5-AN1Z_.js": rebrand_to_daban(
                read_text("out/main/chunks/agent-clients-C5-AN1Z_.js")
            ).encode("utf-8"),
            "out/main/chunks/mcp-config-MMm3V1yX.js": patch_mcp_config(
                read_text("out/main/chunks/mcp-config-MMm3V1yX.js")
            ).encode("utf-8"),
            "out/main/chunks/snapshot-CwiBd8oL.js": rebrand_to_daban(
                read_text("out/main/chunks/snapshot-CwiBd8oL.js")
            ).encode("utf-8"),
            "out/main/chunks/user-agent-CvJQqf1g.js": patch_user_agent_chunk(
                read_text("out/main/chunks/user-agent-CvJQqf1g.js")
            ).encode("utf-8"),
            "out/renderer/assets/agent-pinwheel-9cohn3zW.css": (
                read_text("out/renderer/assets/agent-pinwheel-9cohn3zW.css") + "\n" + DABAN_THEME_CSS
            ).encode("utf-8"),
            "out/renderer/assets/agent-pinwheel-CeBnaBtC.js": patch_agent_pinwheel_js(
                read_text("out/renderer/assets/agent-pinwheel-CeBnaBtC.js"), icon_dual_svg
            ).encode("utf-8"),
            "out/renderer/assets/pages-7iBmDcWO.js": patch_pages_js(
                read_text("out/renderer/assets/pages-7iBmDcWO.js")
            ).encode("utf-8"),
            "out/renderer/assets/translate-Dcl_IjqJ.js": rebrand_to_daban(
                read_text("out/renderer/assets/translate-Dcl_IjqJ.js")
            ).encode("utf-8"),
            "out/renderer/assets/pinwheel-D2I1t9uD.js": build_pinwheel_js(zh_dual_svg).encode("utf-8"),
            "out/renderer/assets/newtab-CzDB6pNs.js": patch_newtab_js(
                read_text("out/renderer/assets/newtab-CzDB6pNs.js"), zh_dual_svg
            ).encode("utf-8"),
            "out/renderer/assets/stage-DLhgDSht.js": patch_stage_js(
                read_text("out/renderer/assets/stage-DLhgDSht.js"), zh_dual_svg
            ).encode("utf-8"),
            "out/renderer/assets/index-BU7O4BYM.js": patch_shell_index_js(
                read_text("out/renderer/assets/index-BU7O4BYM.js"), zh_dual_svg
            ).encode("utf-8"),
            "out/renderer/assets/overlay-Bn6LFBNK.js": patch_overlay_js(
                read_text("out/renderer/assets/overlay-Bn6LFBNK.js")
            ).encode("utf-8"),
            "out/renderer/assets/icon-CfAXBYVW.png": favicon_png_bytes,
            "out/renderer/assets/daban-mascot.png": mascot_bytes,
        }

        legacy_title = "<title>Ka" + "ze</title>"
        for html_rel in ("out/renderer/index.html", "out/renderer/overlay.html", "out/renderer/pages.html"):
            replacements[html_rel] = replace_once(
                read_text(html_rel),
                legacy_title,
                "<title>搭班浏览器</title>",
                f"{html_rel} title",
            ).encode("utf-8")
        replacements["out/renderer/newtab.html"] = replace_once(
            read_text("out/renderer/newtab.html"),
            "<title>New Tab</title>",
            "<title>新建标签页</title>",
            "out/renderer/newtab.html title",
        ).encode("utf-8")

        # Register newly injected renderer asset(s) inside the ASAR directory tree with SHA256 integrity metadata.
        renderer_assets = header["files"]["out"]["files"]["renderer"]["files"]["assets"]["files"]
        if "daban-mascot.png" not in renderer_assets:
            max_offset = max((int(e["offset"]) + int(e["size"]) for e in entries.values()), default=0)
            new_entry = {
                "offset": str(max_offset),
                "size": len(mascot_bytes),
                "integrity": {
                    "algorithm": "SHA256",
                    "hash": "",
                    "blockSize": 4 * 1024 * 1024,
                    "blocks": [],
                },
            }
            renderer_assets["daban-mascot.png"] = new_entry
            entries["out/renderer/assets/daban-mascot.png"] = new_entry

        for rel in replacements:
            if rel not in entries:
                raise KeyError(f"Replacement target missing from ASAR: {rel}")

        ordered = sorted(entries.items(), key=lambda item: int(item[1]["offset"]))
        temp_payload = asar_path.with_suffix(".daban.payload")
        temp_asar = asar_path.with_suffix(".daban.patched")
        try:
            cursor = 0
            with temp_payload.open("wb") as body_out:
                for rel, entry in ordered:
                    orig_offset = int(entry["offset"])
                    orig_size = int(entry["size"])
                    if rel in replacements:
                        data = replacements[rel]
                        body_out.write(data)
                        entry["offset"] = str(cursor)
                        entry["size"] = len(data)
                        update_integrity(entry, data)
                        cursor += len(data)
                    else:
                        archive.seek(payload_base + orig_offset)
                        remaining = orig_size
                        while remaining > 0:
                            chunk = archive.read(min(1024 * 1024, remaining))
                            if not chunk:
                                raise EOFError(f"Unexpected EOF reading {rel}")
                            body_out.write(chunk)
                            remaining -= len(chunk)
                        entry["offset"] = str(cursor)
                        cursor += orig_size

            header_bytes = json.dumps(header, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            padding = bytes(-len(header_bytes) % 4)
            size_out = 8 + len(header_bytes) + len(padding)
            with temp_asar.open("xb") as out, temp_payload.open("rb") as body_in:
                out.write(struct.pack("<4I", 4, size_out, size_out - 4, len(header_bytes)))
                out.write(header_bytes + padding)
                shutil.copyfileobj(body_in, out, length=1024 * 1024)
        finally:
            temp_payload.unlink(missing_ok=True)

    temp_asar.chmod(asar_path.stat().st_mode)
    temp_asar.replace(asar_path)
