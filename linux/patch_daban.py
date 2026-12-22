"""Apply Intovibe (搭班) brand design system, official logos, start-page hero, and direct-to-browser startup."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import shutil
import struct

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
  --icon: rgba(61, 74, 54, 0.78);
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
  --icon: rgba(242, 234, 213, 0.68);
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
.backboard::before,
.backboard::after,
.backboard-wash::before,
.backboard-wash::after {
  display: none !important;
  content: none !important;
  background-image: none !important;
  opacity: 0 !important;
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


def patch_package_json(source: str) -> str:
    pkg = json.loads(source)
    pkg["name"] = "daban-browser"
    pkg["productName"] = "Daban"
    pkg["author"] = "Intovibe"
    pkg["description"] = "Daban Browser by Intovibe"
    return json.dumps(pkg, ensure_ascii=False, indent=2) + "\n"


def rebrand_to_daban(source: str) -> str:
    """Replace user-visible upstream brand strings with Daban while preserving internal IPC contracts."""
    legacy_brand = "Ka" + "ze"
    legacy_upper = "KA" + "ZE"
    source = source.replace(f"jackwener/{legacy_brand}", "intovibe-ai/daban-browser")
    source = source.replace(f'${{first ? stamp : ""}}{legacy_upper}: ', '${first ? stamp : ""}DABAN: ')
    source = re.sub(rf"\b{legacy_brand}\b(?!\.(?:exe|app)\b)", "Daban", source)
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
    return rebrand_to_daban(source)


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
        '\t\t\tshow: false,\n\t\t\ttitleBarStyle: "hidden",\n\t\t\t...IS_MAC ? { trafficLightPosition: trafficLightPosition(MACOS_MAJOR) } : {',
        '\t\t\tshow: false,\n\t\t\ttitleBarStyle: "hidden",\n\t\t\t...IS_MAC ? { trafficLightPosition: trafficLightPosition(MACOS_MAJOR) } : {\n\t\t\t\ticon: "/opt/daban-browser/resources/daban-icon-512.png",',
        "main window Linux icon",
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
        f'function k0({{state:e,className:t}}){{return(0,T.jsx)(`span`,{{"aria-hidden":!0,'
        f'className:Q(`block [&_svg]:size-full`,e===`working`&&`animate-pulse`,e===`rest`&&`opacity-60`,t),'
        f'dangerouslySetInnerHTML:{{__html:{icon_js_literal}}}}})}}'
    )
    source = replace_once(source, old_k0, new_k0, "renderer small brand mark k0")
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
        "function ue(e){let{t}=d(`pages`),{state:n,task:r}=e.agent,"
        "i=n===`waiting`?t(`newTab.agentNeedsYou`):n===`working`?r?t(`newTab.agentWorking`,{task:r}):t(`newTab.agentBusy`):``,"
        'm=(0,G.jsx)(`img`,{src:`./assets/daban-mascot.png`,alt:``,draggable:!1,className:`daban-newtab-mascot select-none`}),'
        'l=(0,G.jsx)(`span`,{"aria-hidden":!0,className:`daban-newtab-wordmark inline-flex items-center justify-center select-none'
        "${n===`working`?` animate-pulse`:``}`,"
        f"dangerouslySetInnerHTML:{{__html:{zh_js_literal}}}}});"
        "return(0,G.jsxs)(`div`,{className:`daban-newtab-hero mb-6 flex shrink-0 flex-col items-center`,children:["
        "m,"
        "e.canAsk?(0,G.jsx)(s,{label:t(`newTab.openAgent`),focusable:!0,children:(0,G.jsx)(`button`,{type:`button`,"
        '"aria-label":t(`newTab.openAgent`),onClick:e.open,className:`rounded-2xl outline-none focus-visible:focus-ring`,'
        "children:l})}):l,"
        '(0,G.jsx)(`p`,{"aria-live":`polite`,className:`sr-only`,children:i})]})}'
    )
    source = replace_once(source, old_ue, new_ue, "newtab hero mascot + Daban wordmark")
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
    return replace_once(source, old_nu_header, new_nu_header, "stage sidebar top-left Daban logo")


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
    return replace_once(source, old_rr, new_rr, "shell collapsed-sidebar top-left Daban logo")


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
    app_icon_bytes = (ASSETS / "daban-icon-512.png").read_bytes()
    if app_icon_bytes[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Invalid daban-icon-512.png header")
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
            "out/renderer/assets/pages-7iBmDcWO.js": rebrand_to_daban(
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
            "out/renderer/assets/icon-CfAXBYVW.png": app_icon_bytes,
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
