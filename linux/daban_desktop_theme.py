#!/usr/bin/env python3
"""Generate the Intovibe Daban (搭班) XFCE4 vector icon theme and GTK3 desktop/panel stylesheet."""

from __future__ import annotations

from pathlib import Path

# Official Intovibe Daban Brand Palette (Wiki: ZIZZwtasoiW0TekVOSAcWWHfnJf)
PAPER = "#F2EAD5"       # 60% Primary background
PAPER_LIGHT = "#FAF6EC" # Elevated warm card surface
PAPER_2 = "#EAE0C6"     # Secondary partition / dock & bar surface
SAGE_INK = "#3D4A36"    # 30% Brand primary structure & typography
SAGE_DARK = "#2F3A29"   # Deep console surface
SAGE_LT = "#8FA886"     # Auxiliary secondary green
AMBER = "#C97B43"       # 10% Restrained key focal point
BUTTER = "#E3B349"      # Warm secondary status dot
INK = "#2A2620"         # High-contrast body & label ink


def _card_svg(fill: str, inner: str, border: str = SAGE_INK, border_opacity: float = 0.22) -> str:
    """Wrap 64x64 vector artwork in the unified Daban rounded squircle card."""
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
        '  <rect x="5" y="6.5" width="54" height="54" rx="13" fill="#2A2620" fill-opacity="0.09"/>\n'
        f'  <rect x="5" y="5" width="54" height="54" rx="13" fill="{fill}"/>\n'
        f'  <rect x="5.75" y="5.75" width="52.5" height="52.5" rx="12.25" fill="none" '
        f'stroke="{border}" stroke-opacity="{border_opacity}" stroke-width="1.5"/>\n'
        f"{inner}\n"
        "</svg>\n"
    )


def build_canonical_svgs() -> dict[str, str]:
    """Return canonical SVG sources keyed by logical icon id."""
    # Exact official 96x96 proportion (r=17.6842/96, dist=60.6316/96) scaled to 30px span inside 54px squircle
    daban_browser = _card_svg(
        PAPER_LIGHT,
        (
            f'  <circle cx="22.53" cy="22.53" r="5.53" fill="{SAGE_INK}"/>\n'
            f'  <circle cx="41.47" cy="22.53" r="5.53" fill="{SAGE_INK}"/>\n'
            f'  <circle cx="22.53" cy="41.47" r="5.53" fill="{AMBER}"/>\n'
            f'  <circle cx="41.47" cy="41.47" r="5.53" fill="{SAGE_INK}"/>'
        ),
        border_opacity=0.24,
    )

    web_browser = _card_svg(
        PAPER_LIGHT,
        (
            f'  <circle cx="32" cy="32" r="15.5" fill="{PAPER}" fill-opacity="0.65" stroke="{SAGE_INK}" stroke-width="2.2"/>\n'
            f'  <ellipse cx="32" cy="32" rx="7.2" ry="15.5" fill="none" stroke="{SAGE_LT}" stroke-width="1.8"/>\n'
            f'  <path d="M17.6 26.5 H46.4 M17.6 37.5 H46.4" stroke="{SAGE_LT}" stroke-width="1.7" stroke-linecap="round"/>\n'
            f'  <line x1="32" y1="16.5" x2="32" y2="47.5" stroke="{SAGE_INK}" stroke-opacity="0.55" stroke-width="1.6"/>\n'
            f'  <circle cx="42.5" cy="23.5" r="3.1" fill="{AMBER}" stroke="{PAPER_LIGHT}" stroke-width="1.3"/>'
        ),
    )

    file_manager = _card_svg(
        PAPER_LIGHT,
        (
            f'  <path d="M14.5 21.5 C14.5 19.3 16.3 17.5 18.5 17.5 H26.2 C27.5 17.5 28.6 18.1 29.4 19.1 L31.2 21.5 '
            f'H45.5 C47.7 21.5 49.5 23.3 49.5 25.5 V42.5 C49.5 44.7 47.7 46.5 45.5 46.5 H18.5 C16.3 46.5 14.5 44.7 14.5 42.5 Z" '
            f'fill="{SAGE_LT}"/>\n'
            f'  <rect x="18" y="22.5" width="28" height="14" rx="2.5" fill="{PAPER}" stroke="{SAGE_INK}" stroke-opacity="0.18" stroke-width="1"/>\n'
            f'  <rect x="14.5" y="26" width="35" height="20.5" rx="4.2" fill="{SAGE_INK}"/>\n'
            f'  <rect x="27.5" y="34.8" width="9" height="2.6" rx="1.3" fill="{AMBER}"/>'
        ),
    )

    user_home = _card_svg(
        PAPER_2,
        (
            f'  <path d="M14.5 21.5 C14.5 19.3 16.3 17.5 18.5 17.5 H26.2 C27.5 17.5 28.6 18.1 29.4 19.1 L31.2 21.5 '
            f'H45.5 C47.7 21.5 49.5 23.3 49.5 25.5 V42.5 C49.5 44.7 47.7 46.5 45.5 46.5 H18.5 C16.3 46.5 14.5 44.7 14.5 42.5 Z" '
            f'fill="{SAGE_LT}"/>\n'
            f'  <rect x="14.5" y="25" width="35" height="21.5" rx="4.2" fill="{SAGE_INK}"/>\n'
            f'  <path d="M25 35.5 L32 29.5 L39 35.5" fill="none" stroke="{PAPER}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>\n'
            f'  <path d="M27.5 34.8 V41.2 H36.5 V34.8" fill="none" stroke="{PAPER}" stroke-width="2.0" stroke-linecap="round" stroke-linejoin="round"/>\n'
            f'  <circle cx="32" cy="38.2" r="1.8" fill="{AMBER}"/>'
        ),
        border_opacity=0.24,
    )

    terminal = _card_svg(
        SAGE_DARK,
        (
            f'  <circle cx="15" cy="14.5" r="1.8" fill="{AMBER}"/>\n'
            f'  <circle cx="20.5" cy="14.5" r="1.8" fill="{BUTTER}" fill-opacity="0.85"/>\n'
            f'  <circle cx="26" cy="14.5" r="1.8" fill="{SAGE_LT}" fill-opacity="0.85"/>\n'
            f'  <line x1="11" y1="19.5" x2="53" y2="19.5" stroke="{SAGE_LT}" stroke-opacity="0.22" stroke-width="1.2"/>\n'
            f'  <path d="M18.5 27 L26.5 33 L18.5 39" fill="none" stroke="{AMBER}" stroke-width="3.0" stroke-linecap="round" stroke-linejoin="round"/>\n'
            f'  <rect x="30.5" y="37" width="11.5" height="2.8" rx="1.4" fill="{PAPER}"/>'
        ),
        border=SAGE_LT,
        border_opacity=0.36,
    )

    appfinder = _card_svg(
        PAPER_LIGHT,
        (
            f'  <circle cx="29.5" cy="29.5" r="11.2" fill="{SAGE_LT}" fill-opacity="0.18" stroke="{SAGE_INK}" stroke-width="2.6"/>\n'
            f'  <path d="M24.2 25.2 A6.8 6.8 0 0 1 33.2 23.4" fill="none" stroke="{SAGE_LT}" stroke-width="1.8" stroke-linecap="round"/>\n'
            f'  <line x1="37.8" y1="37.8" x2="46" y2="46" stroke="{AMBER}" stroke-width="3.8" stroke-linecap="round"/>'
        ),
    )

    show_desktop = _card_svg(
        PAPER_2,
        (
            f'  <rect x="14" y="16.5" width="36" height="31" rx="5" fill="{PAPER_LIGHT}" stroke="{SAGE_INK}" stroke-width="2.0"/>\n'
            f'  <path d="M15 21.5 H49" stroke="{SAGE_INK}" stroke-opacity="0.22" stroke-width="1.4"/>\n'
            f'  <circle cx="19" cy="26.5" r="2.0" fill="{AMBER}"/>\n'
            f'  <circle cx="19" cy="32.5" r="2.0" fill="{SAGE_LT}"/>\n'
            f'  <rect x="23" y="40.8" width="18" height="3.4" rx="1.7" fill="{SAGE_INK}"/>'
        ),
        border_opacity=0.24,
    )

    daban_phone = _card_svg(
        PAPER_LIGHT,
        (
            f'  <rect x="20.5" y="12.5" width="23" height="39" rx="4.8" fill="{SAGE_INK}"/>\n'
            f'  <rect x="23" y="17" width="18" height="29" rx="2.2" fill="{PAPER}"/>\n'
            f'  <rect x="29" y="14.3" width="6" height="1.3" rx="0.65" fill="{SAGE_LT}"/>\n'
            f'  <circle cx="29" cy="28.5" r="2.3" fill="{SAGE_INK}"/>\n'
            f'  <circle cx="35" cy="28.5" r="2.3" fill="{SAGE_INK}"/>\n'
            f'  <circle cx="29" cy="34.5" r="2.3" fill="{AMBER}"/>\n'
            f'  <circle cx="35" cy="34.5" r="2.3" fill="{SAGE_INK}"/>\n'
            f'  <rect x="28.5" y="48.2" width="7" height="1.5" rx="0.75" fill="{PAPER}" fill-opacity="0.75"/>'
        ),
    )

    # Tailscale / Mesh VPN: 3x3 Daban dot matrix on Sage Ink squircle
    vpn_dots = []
    active_paper = {(21, 21), (32, 21), (43, 21), (32, 32), (32, 43)}
    for gy in (21, 32, 43):
        for gx in (21, 32, 43):
            if (gx, gy) == (21, 43):
                vpn_dots.append(f'  <circle cx="{gx}" cy="{gy}" r="3.4" fill="{AMBER}"/>')
            elif (gx, gy) in active_paper:
                vpn_dots.append(f'  <circle cx="{gx}" cy="{gy}" r="3.4" fill="{PAPER}"/>')
            else:
                vpn_dots.append(f'  <circle cx="{gx}" cy="{gy}" r="3.0" fill="{SAGE_LT}" fill-opacity="0.38"/>')
    network_vpn = _card_svg(SAGE_INK, "\n".join(vpn_dots), border=SAGE_LT, border_opacity=0.36)

    text_generic = _card_svg(
        PAPER_LIGHT,
        (
            f'  <path d="M19 13.5 H38 L45 20.5 V47.5 C45 49.2 43.7 50.5 42 50.5 H19 C17.3 50.5 16 49.2 16 47.5 V16.5 '
            f'C16 14.8 17.3 13.5 19 13.5 Z" fill="{PAPER}" stroke="{SAGE_INK}" stroke-width="2.0" stroke-linejoin="round"/>\n'
            f'  <path d="M38 13.5 V20.5 H45" fill="{PAPER_2}" stroke="{SAGE_INK}" stroke-width="1.8" stroke-linejoin="round"/>\n'
            f'  <circle cx="22.5" cy="23.5" r="2.1" fill="{AMBER}"/>\n'
            f'  <line x1="27.5" y1="23.5" x2="35" y2="23.5" stroke="{SAGE_INK}" stroke-width="2.0" stroke-linecap="round"/>\n'
            f'  <line x1="21" y1="30.5" x2="40" y2="30.5" stroke="{SAGE_INK}" stroke-width="1.9" stroke-linecap="round"/>\n'
            f'  <line x1="21" y1="36.5" x2="39" y2="36.5" stroke="{SAGE_LT}" stroke-width="1.9" stroke-linecap="round"/>\n'
            f'  <line x1="21" y1="42.5" x2="33" y2="42.5" stroke="{SAGE_LT}" stroke-width="1.9" stroke-linecap="round"/>'
        ),
    )

    drive_harddisk = _card_svg(
        PAPER_2,
        (
            f'  <rect x="15" y="18" width="34" height="28" rx="5" fill="{PAPER_LIGHT}" stroke="{SAGE_INK}" stroke-width="2.1"/>\n'
            f'  <line x1="15" y1="36.5" x2="49" y2="36.5" stroke="{SAGE_INK}" stroke-width="1.8"/>\n'
            f'  <circle cx="21.5" cy="41.2" r="2.1" fill="{AMBER}"/>\n'
            f'  <circle cx="27.5" cy="41.2" r="2.1" fill="{SAGE_LT}"/>\n'
            f'  <rect x="37" y="40" width="7" height="2.4" rx="1.2" fill="{SAGE_INK}"/>'
        ),
    )

    user_trash = _card_svg(
        PAPER_LIGHT,
        (
            f'  <path d="M21 23 H43 L41 46.5 C40.8 48.2 39.4 49.5 37.7 49.5 H26.3 C24.6 49.5 23.2 48.2 23 46.5 Z" '
            f'fill="{PAPER_2}" stroke="{SAGE_INK}" stroke-width="2.0" stroke-linejoin="round"/>\n'
            f'  <path d="M18 20.5 H46" stroke="{SAGE_INK}" stroke-width="2.3" stroke-linecap="round"/>\n'
            f'  <path d="M27.5 20.5 V17.5 C27.5 16.4 28.4 15.5 29.5 15.5 H34.5 C35.6 15.5 36.5 16.4 36.5 17.5 V20.5" '
            f'fill="none" stroke="{SAGE_INK}" stroke-width="2.0"/>\n'
            f'  <line x1="28.5" y1="28.5" x2="29" y2="43" stroke="{SAGE_LT}" stroke-width="1.9" stroke-linecap="round"/>\n'
            f'  <line x1="35.5" y1="28.5" x2="35" y2="43" stroke="{SAGE_LT}" stroke-width="1.9" stroke-linecap="round"/>'
        ),
    )

    # Default X11 / GTK application fallback icon (e.g. custom tools without _NET_WM_ICON)
    app_default = _card_svg(
        PAPER_LIGHT,
        (
            f'  <rect x="14.5" y="16" width="35" height="32" rx="5" fill="{PAPER}" stroke="{SAGE_INK}" stroke-width="2.0"/>\n'
            f'  <path d="M15.5 23 H48.5" stroke="{SAGE_INK}" stroke-opacity="0.25" stroke-width="1.5"/>\n'
            f'  <circle cx="19.8" cy="19.6" r="1.6" fill="{AMBER}"/>\n'
            f'  <circle cx="24.5" cy="19.6" r="1.6" fill="{SAGE_LT}"/>\n'
            f'  <circle cx="29.2" cy="29.8" r="2.5" fill="{SAGE_INK}"/>\n'
            f'  <circle cx="34.8" cy="29.8" r="2.5" fill="{SAGE_INK}"/>\n'
            f'  <circle cx="29.2" cy="35.4" r="2.5" fill="{AMBER}"/>\n'
            f'  <circle cx="34.8" cy="35.4" r="2.5" fill="{SAGE_INK}"/>'
        ),
    )

    # Top-panel Applications button mark (borderless 4-dot official mark for crisp 16px-20px rendering)
    panel_menu = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">\n'
        f'  <circle cx="6.8" cy="6.8" r="3.6" fill="{SAGE_INK}"/>\n'
        f'  <circle cx="17.2" cy="6.8" r="3.6" fill="{SAGE_INK}"/>\n'
        f'  <circle cx="6.8" cy="17.2" r="3.6" fill="{AMBER}"/>\n'
        f'  <circle cx="17.2" cy="17.2" r="3.6" fill="{SAGE_INK}"/>\n'
        "</svg>\n"
    )

    return {
        "daban-browser": daban_browser,
        "web-browser": web_browser,
        "file-manager": file_manager,
        "user-home": user_home,
        "terminal": terminal,
        "appfinder": appfinder,
        "show-desktop": show_desktop,
        "daban-phone": daban_phone,
        "network-vpn": network_vpn,
        "text-generic": text_generic,
        "drive-harddisk": drive_harddisk,
        "user-trash": user_trash,
        "app-default": app_default,
        "daban-panel-menu": panel_menu,
    }


ICON_THEME_MAPPINGS: dict[str, tuple[str, ...]] = {
    "daban-browser": (
        "scalable/apps/daban-browser.svg",
        "scalable/apps/kaze-linux.svg",
    ),
    "web-browser": (
        "scalable/apps/org.xfce.webbrowser.svg",
        "scalable/apps/web-browser.svg",
        "scalable/apps/internet-web-browser.svg",
        "scalable/categories/applications-internet.svg",
    ),
    "file-manager": (
        "scalable/apps/org.xfce.filemanager.svg",
        "scalable/apps/system-file-manager.svg",
        "scalable/apps/Thunar.svg",
        "scalable/apps/org.xfce.thunar.svg",
    ),
    "user-home": (
        "scalable/places/user-home.svg",
        "scalable/places/folder-home.svg",
        "scalable/places/folder.svg",
        "scalable/places/inode-directory.svg",
        "scalable/apps/org.xfce.panel.directorymenu.svg",
    ),
    "terminal": (
        "scalable/apps/org.xfce.terminalemulator.svg",
        "scalable/apps/utilities-terminal.svg",
        "scalable/apps/xfce4-terminal.svg",
        "scalable/apps/terminal.svg",
    ),
    "appfinder": (
        "scalable/apps/org.xfce.appfinder.svg",
        "scalable/apps/xfce4-appfinder.svg",
        "scalable/actions/system-search.svg",
        "scalable/actions/edit-find.svg",
    ),
    "show-desktop": (
        "scalable/apps/org.xfce.panel.showdesktop.svg",
        "scalable/places/user-desktop.svg",
    ),
    "daban-phone": (
        "scalable/devices/phone.svg",
        "scalable/devices/smartphone.svg",
        "scalable/devices/multimedia-player.svg",
        "scalable/apps/phone.svg",
    ),
    "network-vpn": (
        "scalable/status/network-vpn.svg",
        "scalable/apps/network-vpn.svg",
        "scalable/places/network-workgroup.svg",
        "scalable/devices/network-wired.svg",
    ),
    "text-generic": (
        "scalable/mimetypes/text-x-generic.svg",
        "scalable/mimetypes/text-plain.svg",
        "scalable/mimetypes/application-x-zerosize.svg",
        "scalable/mimetypes/application-x-desktop.svg",
    ),
    "drive-harddisk": (
        "scalable/devices/drive-harddisk.svg",
        "scalable/devices/drive-removable-media.svg",
    ),
    "user-trash": (
        "scalable/places/user-trash.svg",
        "scalable/places/user-trash-full.svg",
    ),
    "app-default": (
        "scalable/apps/application-x-executable.svg",
        "scalable/apps/application-default-icon.svg",
    ),
    "daban-panel-menu": (
        "scalable/apps/daban-panel-menu.svg",
        "scalable/apps/org.xfce.panel.applicationsmenu.svg",
        "scalable/places/start-here.svg",
    ),
}

INDEX_THEME = """[Icon Theme]
Name=Daban
Comment=Intovibe Daban (搭班) Warm Paper & Sage Ink Icon Theme
Inherits=Humanity,Adwaita,hicolor
Directories=scalable/apps,scalable/places,scalable/devices,scalable/mimetypes,scalable/status,scalable/actions,scalable/categories

[scalable/apps]
Size=48
Type=Scalable
MinSize=16
MaxSize=512
Context=Applications

[scalable/places]
Size=48
Type=Scalable
MinSize=16
MaxSize=512
Context=Places

[scalable/devices]
Size=48
Type=Scalable
MinSize=16
MaxSize=512
Context=Devices

[scalable/mimetypes]
Size=48
Type=Scalable
MinSize=16
MaxSize=512
Context=MimeTypes

[scalable/status]
Size=48
Type=Scalable
MinSize=16
MaxSize=512
Context=Status

[scalable/actions]
Size=48
Type=Scalable
MinSize=16
MaxSize=512
Context=Actions

[scalable/categories]
Size=48
Type=Scalable
MinSize=16
MaxSize=512
Context=Categories
"""

GTK3_BEGIN_MARKER = "/* === BEGIN DABAN DESKTOP THEME === */"
GTK3_END_MARKER = "/* === END DABAN DESKTOP THEME === */"

DABAN_GTK3_CSS = f"""{GTK3_BEGIN_MARKER}
/* Intovibe Daban (搭班) Official XFCE4 Desktop & Dock Stylesheet
 * Palette: Paper #F2EAD5 (60%) · Paper 2 #EAE0C6 · Sage Ink #3D4A36 (30%) · Amber #C97B43 (10%) · Ink #2A2620
 */

/* 1. Desktop Icon View (xfdesktop 4.18) — crisp Noto Sans CJK SC Ink text on Paper #F2EAD5, zero muddy shadow */
XfdesktopIconView.view {{
  background-color: transparent;
  color: #2A2620;
  font-family: "Noto Sans CJK SC", "Inter", "DejaVu Sans", sans-serif;
  font-size: 9.5pt;
  border-radius: 10px;
  -XfdesktopIconView-label-alpha: 0;
  -XfdesktopIconView-selected-label-alpha: 245;
  -XfdesktopIconView-shadow-x-offset: 0;
  -XfdesktopIconView-shadow-y-offset: 0;
  -XfdesktopIconView-selected-shadow-x-offset: 0;
  -XfdesktopIconView-selected-shadow-y-offset: 0;
  -XfdesktopIconView-shadow-color: transparent;
  -XfdesktopIconView-selected-shadow-color: transparent;
  -XfdesktopIconView-cell-spacing: 6;
  -XfdesktopIconView-cell-padding: 7;
  -XfdesktopIconView-cell-text-width-proportion: 2.55;
}}

XfdesktopIconView.view .label,
XfdesktopIconView.view label {{
  color: #2A2620;
  font-family: "Noto Sans CJK SC", "Inter", "DejaVu Sans", sans-serif;
  text-shadow: none;
  font-weight: 500;
}}

XfdesktopIconView.view:active,
XfdesktopIconView.view:selected {{
  background-color: rgba(61, 74, 54, 0.14);
  color: #F2EAD5;
  text-shadow: none;
  border-radius: 10px;
}}

XfdesktopIconView.view .label:active,
XfdesktopIconView.view .label:selected,
XfdesktopIconView.view:active label,
XfdesktopIconView.view:selected label {{
  background-color: #3D4A36;
  color: #F2EAD5;
  text-shadow: none;
  border-radius: 6px;
}}

XfdesktopIconView .rubberband {{
  background-color: rgba(61, 74, 54, 0.10);
  border: 1px solid rgba(61, 74, 54, 0.42);
  border-radius: 6px;
}}

/* 2. XFCE4 Panels (Top Status Bar & Bottom Dock) */
.xfce4-panel.background,
.xfce4-panel {{
  background-color: rgba(234, 224, 198, 0.96);
  color: #2A2620;
  font-family: "Noto Sans CJK SC", "Inter", "DejaVu Sans", sans-serif;
  border-color: rgba(61, 74, 54, 0.18);
  font-weight: 500;
}}

#XfcePanelWindow.panel-2,
.xfce4-panel.panel-2 {{
  border-top-left-radius: 14px;
  border-top-right-radius: 14px;
  border: 1px solid rgba(61, 74, 54, 0.20);
  border-bottom-width: 0;
}}

.xfce4-panel button {{
  background-image: none;
  background-color: transparent;
  color: #2A2620;
  border: 1px solid transparent;
  border-radius: 8px;
  padding: 2px 6px;
  margin: 2px 2px;
  box-shadow: none;
  text-shadow: none;
}}

.xfce4-panel button:hover {{
  background-image: none;
  background-color: rgba(61, 74, 54, 0.09);
  border-color: rgba(61, 74, 54, 0.15);
  color: #2A2620;
}}

.xfce4-panel button:active,
.xfce4-panel button:checked {{
  background-image: none;
  background-color: #F2EAD5;
  border-color: rgba(61, 74, 54, 0.24);
  color: #2A2620;
  box-shadow: none;
}}

/* Top-left Daban Applications Menu button */
#applicationmenu-button {{
  color: #3D4A36;
  font-weight: 600;
  padding: 2px 10px;
  margin: 2px 4px;
  border-radius: 7px;
}}

#applicationmenu-button:hover,
#applicationmenu-button:checked {{
  background-color: #3D4A36;
  border-color: #3D4A36;
  color: #F2EAD5;
}}

/* Window Tasklist buttons in Top Bar */
.tasklist button {{
  background-color: rgba(242, 234, 213, 0.48);
  border: 1px solid rgba(61, 74, 54, 0.12);
  border-radius: 6px;
  padding: 1px 10px;
  margin: 2px 3px;
  color: #3D4A36;
}}

.tasklist button:hover {{
  background-color: rgba(242, 234, 213, 0.82);
  border-color: rgba(61, 74, 54, 0.20);
  color: #2A2620;
}}

.tasklist button:checked,
.tasklist button:active {{
  background-color: #F2EAD5;
  border-color: rgba(61, 74, 54, 0.28);
  color: #2A2620;
  font-weight: 600;
}}

/* Workspace Pager in Top Bar */
#xfce4-pager-plugin button {{
  min-width: 18px;
  padding: 1px 6px;
  margin: 3px 1px;
  border-radius: 5px;
  font-size: 8.5pt;
  color: #3D4A36;
  background-color: rgba(242, 234, 213, 0.45);
  border: 1px solid rgba(61, 74, 54, 0.12);
}}

#xfce4-pager-plugin button:checked,
#xfce4-pager-plugin button:active {{
  background-color: #3D4A36;
  border-color: #3D4A36;
  color: #F2EAD5;
  font-weight: 600;
}}

wnck-pager {{
  background-color: rgba(61, 74, 54, 0.08);
  color: #3D4A36;
  border-radius: 5px;
}}

wnck-pager:selected {{
  background-color: #3D4A36;
  color: #F2EAD5;
}}

wnck-pager:hover {{
  background-color: rgba(201, 123, 67, 0.28);
}}

/* Bottom Dock Launcher & Action pills */
.xfce4-panel .launcher button,
#showdesktop-button,
#directorymenu-button {{
  padding: 4px 5px;
  margin: 3px 3px;
  border-radius: 11px;
}}

.xfce4-panel .launcher button:hover,
#showdesktop-button:hover,
#directorymenu-button:hover {{
  background-color: rgba(242, 234, 213, 0.85);
  border-color: rgba(61, 74, 54, 0.20);
}}

.xfce4-panel .launcher button:active,
#showdesktop-button:active,
#showdesktop-button:checked,
#directorymenu-button:active {{
  background-color: rgba(201, 123, 67, 0.18);
  border-color: rgba(201, 123, 67, 0.38);
}}

/* Clock & System Status */
#clock-button {{
  color: #3D4A36;
  font-weight: 600;
  padding: 1px 8px;
}}

/* Panel popup menus & tooltips */
.xfce4-panel menu,
menu {{
  background-color: #FAF6EC;
  color: #2A2620;
  border: 1px solid rgba(61, 74, 54, 0.20);
  border-radius: 8px;
  padding: 4px;
}}

.xfce4-panel menuitem:hover,
menuitem:hover {{
  background-color: rgba(61, 74, 54, 0.10);
  color: #2A2620;
  border-radius: 5px;
}}

tooltip,
tooltip.background {{
  background-color: #3D4A36;
  color: #F2EAD5;
  border: 1px solid rgba(242, 234, 213, 0.18);
  border-radius: 7px;
}}

tooltip label {{
  color: #F2EAD5;
}}
{GTK3_END_MARKER}
"""


def stage_icon_theme(dest_theme_dir: Path) -> None:
    """Write the complete Daban freedesktop icon theme into `dest_theme_dir` (e.g. .../usr/share/icons/Daban)."""
    dest_theme_dir.mkdir(parents=True, exist_ok=True)
    index_file = dest_theme_dir / "index.theme"
    index_file.write_text(INDEX_THEME, encoding="utf-8")
    index_file.chmod(0o644)

    svgs = build_canonical_svgs()
    for key, rel_paths in ICON_THEME_MAPPINGS.items():
        svg_text = svgs[key]
        for rel in rel_paths:
            out = dest_theme_dir / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(svg_text, encoding="utf-8")
            out.chmod(0o644)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="Target Daban icon theme directory")
    args = parser.parse_args()
    stage_icon_theme(args.output)
