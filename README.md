<div align="center">

<img src="Website/icon-512.png" width="96" height="96" alt="Daban Browser" />

# Daban Browser (`daban-browser`)

**Intovibe's human-in-the-loop cloud workstation browser, with an embedded BrowserMCP bridge for AI teammates.**

<a href="https://github.com/intovibe-ai/daban-browser"><img src="https://img.shields.io/badge/Repository-intovibe--ai%2Fdaban--browser-3D4A36?style=for-the-badge&logo=github&logoColor=white" alt="intovibe-ai/daban-browser" /></a>
<a href="linux/README.md#english"><img src="https://img.shields.io/badge/Ubuntu%2024.04-daban--browser%20.deb-C97B43?style=for-the-badge&logo=ubuntu&logoColor=white" alt="Ubuntu 24.04 package" /></a>
<a href="https://daban.work"><img src="https://img.shields.io/badge/Website-daban.work-2A2620?style=for-the-badge" alt="daban.work" /></a>

**English** · [简体中文](README.zh-CN.md)

</div>

<p align="center"><img src="assets/daban-browser.jpg" width="880" alt="Daban Browser running on an Intovibe cloud workstation desktop" /></p>

**Daban Browser** (`daban-browser`, 搭班浏览器) is the desktop browser built for Intovibe cloud workstations. Human teammates and AI employees (Codex, Claude Code, Kimi, Pi, Cursor, and custom MCP clients) share the same real, signed-in browser session: agents work in background tab groups, show every live action, pause for human approval before paying, sending, or deleting, and hand control back at any moment.

## Key Capabilities

| Capability | Details |
|---|---|
| **Shared Human + AI Tabs** | Agents open and group background tabs by task while leaving your active tabs untouched. Press `⌘.` / `Ctrl+.` at any time to take over a tab directly. |
| **Approval Before High-Risk Actions** | Payment, publishing, deletion, and code execution trigger an explicit confirmation card before anything happens. |
| **Embedded `daban-mcp` Server** | Exposes live signed-in tabs over MCP (`~/.config/daban-browser/bin/daban-mcp`) so workstation agents like Claude Code, Codex, Kimi, and Pi operate without losing login state. |
| **Intovibe Visual System** | Styled with the official Daban palette (`Paper #F2EAD5`, `Paper 2 #EAE0C6`, `Sage Ink #3D4A36`, `Amber #C97B43`, `Ink #2A2620`), official four-dot mark, and direct-to-browser startup (skips first-run onboarding). |
| **Cloud Workstation Desktop Integration** | Installing `daban-browser` on Ubuntu 24.04 + XFCE4 automatically pins the launcher to the bottom dock and applies the `#F2EAD5` Daban workstation wallpaper. |
| **Reusable Agent Skills** | Supports [Agent Skills](https://agentskills.io) in [`skills/`](skills) for repeatable web workflows (order/bill exports, content preflight checks, web-to-markdown). |

## Quick Start (Ubuntu 24.04 / Intovibe Cloud Workstation)

Build and install the `daban-browser` Debian package locally on Ubuntu 24.04 (`amd64`, X11/XFCE4):

```sh
python3 linux/build.py
apt-get -s install --no-install-recommends ./daban-browser_0.45.0-7_amd64.deb
sudo apt-get install --no-remove --no-install-recommends ./daban-browser_0.45.0-7_amd64.deb
```

Launch from the XFCE bottom dock (`Daban Browser` / `搭班浏览器`) or run:

```sh
daban-browser
```

- **Install directory:** `/opt/daban-browser` (`/usr/bin/daban-browser`)
- **Desktop entry:** `/usr/share/applications/daban-browser.desktop`
- **User profile:** `$XDG_CONFIG_HOME/daban-browser` (defaults to `~/.config/daban-browser`, overrideable via `DABAN_USER_DATA`)
- **MCP launcher:** `~/.config/daban-browser/bin/daban-mcp`

See [`linux/README.md`](linux/README.md#english) for offline archive caching, AppArmor sandboxing, and automated X11 + MCP dialog smoke tests.

## Connecting AI Agents

### 1. External MCP Clients (Codex / Claude Code / Kimi / Pi / Cursor)

Open **Settings › External agents** inside Daban Browser to connect detected local agents in one click, or copy the generated MCP configuration (`daban-mcp`) into your workstation daemon / MCP client config.

Once connected, any agent can inspect and act on your signed-in tabs:

```text
Read the open tabs in Daban Browser and summarize the pricing table into plan.md
```

### 2. Built-in Agent with Custom OpenAI-Compatible Endpoints

Daban Browser's built-in sidebar agent supports any OpenAI Chat Completions endpoint (`{base}/chat/completions` with streaming and tool calling):

1. Open **Settings › Agent › Add custom endpoint…**.
2. Set **Name** and **Base URL** (e.g., an Intovibe gateway or local `/v1` proxy).
3. Provide the **API key** (or leave empty for trusted local gateways) and select a tool-calling model.

## Repository Layout

| Path | Description |
|---|---|
| [`linux/`](linux) | Ubuntu 24.04 `.deb` builder (`build.py`), ASAR brand/dialog patchers (`patch_daban.py`, `patch_dialogs.py`), XFCE4 dock & wallpaper scripts, and X11 smoke tests |
| [`skills/`](skills) | Built-in Agent Skills market (`SKILL.md` packages built via `node scripts/skills-index.mjs`) |
| [`Website/`](Website) | Static product overview and skills index (`wrangler.jsonc`) |
| [`.github/workflows/linux.yml`](.github/workflows/linux.yml) | Ubuntu 24.04 package build, desktop entry check, and Xvfb/BrowserMCP dialog verification CI |

Daban Browser's MCP automation engine builds on [BrowserMCP](https://github.com/jackwener/BrowserMCP) (Apache-2.0).

## Feedback & Issues

Report issues or feature requests in [intovibe-ai/daban-browser/issues](https://github.com/intovibe-ai/daban-browser/issues) along with your `daban-browser` package version (`Daban › About Daban`).
