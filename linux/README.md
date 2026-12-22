# `daban-browser` Linux 构建与安装指南

[English](#english)

适用于 Ubuntu 24.04 `amd64`（X11 / XFCE4 桌面）。本目录提供搭班浏览器（`daban-browser`）的独立 Debian 打包脚本，基于 SHA-256 固定的 0.45.0 应用归档与官方 Electron 45.6.0 Linux x64 运行时重打包，并注入 Intovibe（搭班）品牌视觉、跳过首次引导配置、BrowserMCP 原生弹窗同步补丁以及云机桌面自动化脚本。

## 构建和安装

在 Ubuntu 24.04 上以普通用户运行。需要 Python 3.11 或更新版本、`curl` 和 `dpkg-deb`。首次构建会下载约 280 MiB 归档，临时目录请预留至少 1 GiB。

```sh
python3 linux/build.py
apt-get -s install --no-install-recommends ./daban-browser_0.45.0-7_amd64.deb
sudo apt-get install --no-remove --no-install-recommends ./daban-browser_0.45.0-7_amd64.deb
```

先检查第二条命令输出的依赖变更。从旧版 `daban-browser` 升级时，直接执行 `sudo dpkg -i ./daban-browser_0.45.0-7_amd64.deb` 即可原地替换；重新打开浏览器后将加载最新资源并沿用已有配置目录。安装器不会重启桌面、自动导入 Chrome 配置或篡改默认浏览器，但会在检测到 XFCE4 桌面时幂等地将 `Daban Browser` / `搭班浏览器` 固定到底部 Dock，并应用搭班 `#F2EAD5` 云机桌面壁纸。首次启动默认跳过初始化引导并直达搭班浏览器起始页。

从桌面应用菜单或底部 Dock 打开 **搭班浏览器**，或在桌面终端中执行 `daban-browser`（请使用普通桌面用户）。

- 主程序目录：`/opt/daban-browser`（可执行文件 `/opt/daban-browser/daban-browser`，入口脚本 `/usr/bin/daban-browser`）
- 用户配置目录：默认 `$XDG_CONFIG_HOME/daban-browser` 或 `~/.config/daban-browser`（可通过环境变量 `DABAN_USER_DATA` 覆盖）
- 内置 MCP 启动器：`~/.config/daban-browser/bin/daban-mcp`

每个 Linux 账号拥有独立配置目录；多人共享同一桌面账号时，请勿在其中保留个人敏感登录态。

## 构建原理与版本演进

- 构建器按 SHA-256 严格校验 `linux/build.py` 中固定的两个原始归档（0.45.0 基础应用包与 [electron-v45.6.0-linux-x64.zip](https://github.com/electron/electron/releases/tag/v45.6.0)）。离线构建可先将归档放入同一缓存目录，再执行 `python3 linux/build.py --cache /path/to/archives`。
- `0.45.0-7` 将软件包名、安装路径、命令行入口、桌面文件、AppArmor 配置、默认用户数据目录与内置 MCP 名称统一重命名为 `daban-browser` / `daban-mcp`。
- `0.45.0-6` 将浏览器内全部用户可见文案（桌面入口、Dock 提示、起始页搜索框、菜单、设置、关于页及多语言词典）统一替换为 `Daban` / `搭班浏览器`。
- `0.45.0-5` 集成 Intovibe（搭班）品牌视觉与云机桌面自动化：`patch_daban.py` 校验官方四圆点与文字 Logo SVG 摘要并重打包 `app.asar`（应用 `#F2EAD5` Paper、`#EAE0C6` Paper 2、`#3D4A36` Sage Ink、`#C97B43` Amber 纯正色号、3D 形象起始页与跳过初始化引导）；`pin_dock.py` 与 `setup_desktop.py` 在 XFCE4 环境下自动固定底部 Dock 启动器并热更新云机壁纸。
- `0.45.0-2` 修复内置 BrowserMCP 回答网页确认框后 GTK 窗口残留的问题：`patch_dialogs.py` 校验并修改 `app.asar` 中的 Electron 驱动并重算完整性摘要；MCP 回答 `confirm` 或 `alert` 时，`native_dialogs.js` 先等待当前页面的原生窗口关闭，再通过 CDP 把结果返回网页，避免连续弹窗重叠（依赖 [Electron 45.6.0 内部事件](https://github.com/electron/electron/blob/v45.6.0/lib/browser/api/web-contents.ts#L371-L425)，升级运行时须复测）。
- 使用归档内置的 Linux x64 `tree-sitter` 原生绑定替换 macOS 绑定，并随包安装限定在 `/opt/daban-browser/daban-browser` 的 AppArmor 配置，以在 Ubuntu 24.04 启用 Chromium 用户命名空间沙箱。
- 卸载可执行 `sudo apt-get purge daban-browser`，用户配置和网页数据默认保留。

## 自动化冒烟测试

在隔离测试环境中安装 `xvfb xauth xdotool x11-utils dbus-x11` 后运行以下命令。第一项使用临时配置目录验证 X11 窗口启动、本地回环页面 JavaScript 执行与重启后 `localStorage` 持久化；第二项通过内置 MCP（`daban-mcp`）的 `pending.resolve` 与 `tab.dialog` 校验连续确认框、`alert` 及 `Esc` 取消的真实 X11 弹窗行为（无需外部账号和 API 密钥）：

```sh
dbus-run-session -- xvfb-run -a python3 linux/smoke.py
dbus-run-session -- xvfb-run -a python3 linux/dialog_smoke.py
```

## English

This builder packages **Daban Browser** (`daban-browser`) for Ubuntu 24.04 `amd64` on X11 / XFCE4 desktops. It combines the SHA-256-pinned 0.45.0 application archive with upstream Electron 45.6.0 for Linux x64, selects the bundled Linux x64 `tree-sitter` native binding, and applies Intovibe's visual design system and BrowserMCP patches.

- **Revision 7 (`0.45.0-7`)**: Renames the Debian package, binary, wrapper, `.desktop` launcher, AppArmor profile, default user data directory (`~/.config/daban-browser`), and MCP launcher (`~/.config/daban-browser/bin/daban-mcp`) to `daban-browser`.
- **Revision 6 (`0.45.0-6`)**: Standardizes all user-visible UI locales, menus, notifications, settings, and about dialogs on `Daban` (`Daban Browser` / `搭班浏览器`).
- **Revision 5 (`0.45.0-5`)**: Applies the Intovibe brand palette (`#F2EAD5` Paper, `#EAE0C6` Paper 2, `#3D4A36` Sage Ink, `#C97B43` Amber), embeds checksum-verified Daban vector logos and the start-page 3D mascot (`patch_daban.py`), skips first-run onboarding, and idempotently configures the XFCE4 bottom dock (`pin_dock.py`) and desktop wallpaper (`setup_desktop.py`).
- **Revision 2 (`0.45.0-2`)**: Patches the checksum-pinned BrowserMCP driver inside `app.asar` (`patch_dialogs.py`) so Electron's native GTK dialog closes cleanly when MCP resolves JavaScript `confirm` or `alert` prompts.

Build and install from the repository root as a regular user with Python 3.11+, `curl`, and `dpkg-deb`:

```sh
python3 linux/build.py
apt-get -s install --no-install-recommends ./daban-browser_0.45.0-7_amd64.deb
sudo apt-get install --no-remove --no-install-recommends ./daban-browser_0.45.0-7_amd64.deb
daban-browser
```

For offline builds, pass `--cache /path/to/archives` containing both SHA-256-verified source zip archives referenced in `linux/build.py`. AppArmor user-namespace sandboxing is scoped to `/opt/daban-browser/daban-browser`. Profiles default to `~/.config/daban-browser` (respecting `XDG_CONFIG_HOME` and `DABAN_USER_DATA`). Purging with `sudo apt-get purge daban-browser` leaves user profiles intact.
