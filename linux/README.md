# Kaze Linux 预览版

[English](#english)

适用于 Ubuntu 24.04 amd64 和 X11 桌面。上游公开仓库只包含网站、文档和技能。本目录提供独立的本地打包脚本，沿用 Kaze 0.45.0 的应用归档，使用官方 Electron 45.6.0 Linux x64 运行时。这个版本没有上游定制的 Electron 功能，无法保证所有浏览器、扩展和 Agent 功能一致。

## 构建和安装

在 Ubuntu 24.04 上以普通用户运行。需要 Python 3.11 或更新版本、curl 和 dpkg-deb。构建时会下载约 280 MiB，临时目录请预留至少 1 GiB。

```sh
python3 linux/build.py
apt-get -s install --no-install-recommends ./kaze-linux_0.45.0-6_amd64.deb
sudo apt-get install --no-remove --no-install-recommends ./kaze-linux_0.45.0-6_amd64.deb
```

先检查第二条命令输出的依赖变更。在已有桌面的机器上，若出现系统库升级或服务重启，先评估影响。从旧版升级时，直接执行 `sudo dpkg -i ./kaze-linux_0.45.0-6_amd64.deb` 即可原地替换；重新打开浏览器后将加载最新资源并沿用原来的配置目录。安装器不会重启桌面、导入 Chrome 配置或更改默认浏览器，但会在检测到 XFCE4 桌面时自动把 `Daban Browser` / `搭班浏览器` 固定到底部 Dock 并应用搭班 `#F2EAD5` 云机桌面壁纸。首次启动默认跳过初始化引导并直接进入搭班浏览器起始页。

从桌面应用菜单打开 Kaze，或在桌面终端中执行 `kaze-linux`。请使用普通用户。主程序安装在 `/opt/kaze-linux`，配置默认保存到 `$XDG_CONFIG_HOME/kaze-linux` 或 `~/.config/kaze-linux`。每个 Linux 账号有独立目录。多人共享同一个桌面账号时，请勿在其中使用个人登录态。

## 构建原理和限制

- 构建器按 SHA-256 校验下列两个原始压缩包。离线构建可先下载到同一目录，再执行 `python3 linux/build.py --cache /path/to/archives`。校验失败时先重新核实下载来源。
  - [Kaze-0.45.0-mac.zip](https://github.com/jackwener/Kaze/releases/tag/v0.45.0)
  - [electron-v45.6.0-linux-x64.zip](https://github.com/electron/electron/releases/tag/v45.6.0)
- `0.45.0-6` 将浏览器用户可见品牌标识（桌面入口、Dock 提示、起始页搜索框、菜单、设置、关于页与多语言词典）统一由 `Kaze` 清理替换为 `Daban` / `搭班浏览器`，同时保留底层 `~/.config/kaze-linux` 配置目录与 `kaze-mcp` 协议兼容。
- `0.45.0-5` 集成 Intovibe（搭班）品牌视觉与云机桌面自动化：`patch_daban.py` 校验官方 `daban-logo-clean-20261109` SVG 摘要并重打包 `app.asar`（应用 `#F2EAD5` Paper / `#EAE0C6` Paper 2 / `#3D4A36` Sage Ink / `#C97B43` Amber 纯正色号、3D 形象起始页与跳过初始化引导）；`pin_dock.py` 与 `setup_desktop.py` 在 XFCE4 环境下幂等固定底部 Dock 启动器并热更新搭班云机桌面壁纸。
- `0.45.0-2` 修复内置 BrowserMCP 回答网页确认框后 GTK 窗口残留的问题。`patch_dialogs.py` 校验并修改 `app.asar` 中的 Electron 驱动，更新该文件的完整性摘要。MCP 回答 `confirm` 或 `alert` 时，`native_dialogs.js` 等待当前页面的原生窗口关闭，再通过 CDP 把结果交给网页，避免连续弹窗重叠。此处依赖 [Electron 45.6.0 的内部事件](https://github.com/electron/electron/blob/v45.6.0/lib/browser/api/web-contents.ts#L371-L425)，升级运行时须复测。文件选择器、打印和权限提示不在此补丁范围内。
- 使用上游包内附带的 Linux x64 tree-sitter 原生绑定替换优先加载的 macOS 绑定。安装包还包含桌面入口、图标和一个限定在系统安装路径的 AppArmor 配置，以便 Chromium 在 Ubuntu 24.04 启用用户命名空间沙箱。
- 安装包没有自动更新。更新前须核对新的归档布局、运行时版本和校验值，并重新测试。上游对浏览器内核的定制、跨浏览器数据导入、密钥存储、外部 Agent 接入及真实模型调用都需要另行验证。请先用测试账号。仓库和 CI 均不分发生成的安装包。
- 卸载使用 `sudo apt-get purge kaze-linux`，用户配置和网页数据保留。

## 测试

在隔离桌面上安装 `xvfb xauth xdotool x11-utils dbus-x11`，然后运行以下命令。第一项用临时目录检查 X11 窗口、回环地址页面中的 JavaScript 和重启后的 localStorage。第二项通过内置 MCP 的 `pending.resolve` 和 `tab.dialog` 分别确认与取消，核对网页回执、待处理列表和真实的 X11 对话框。还会检查连续确认框、`alert` 和 Esc 取消。无需账号和 API 密钥。

```sh
dbus-run-session -- xvfb-run -a python3 linux/smoke.py
dbus-run-session -- xvfb-run -a python3 linux/dialog_smoke.py
```

## English

This community preview targets Ubuntu 24.04 amd64 with an X11 desktop. The public upstream repository contains the website, documentation and skills. The builder combines Kaze 0.45.0 with upstream Electron 45.6.0 for Linux and selects the bundled Linux x64 tree-sitter binding. Kaze's custom Electron features may differ.

Revision 6 replaces all user-facing `Kaze` branding across UI locales, menus, notifications, settings, desktop entries, and package metadata with `Daban` (`Daban Browser` / `搭班浏览器`) while preserving `~/.config/kaze-linux` user data and `kaze-mcp` bridge compatibility.

Revision 5 applies the Intovibe (Daban) brand design system (`#F2EAD5` Paper, `#EAE0C6` Paper 2, `#3D4A36` Sage Ink, `#C97B43` Amber), embeds checksum-verified official Daban SVGs and the start-page 3D hero (`patch_daban.py`), skips first-run onboarding to open directly into the browser, and idempotently configures the XFCE4 bottom dock launcher (`pin_dock.py`) and desktop wallpaper (`setup_desktop.py`) when XFCE4 is present.

Revision 2 patches the checksum-pinned BrowserMCP driver inside `app.asar` and updates its integrity metadata. When MCP answers a JavaScript confirm or alert, the driver uses Electron's private `-cancel-dialogs` event on that WebContents to close the native box. Recheck this hook when upgrading Electron. Quit Kaze before upgrading and reopen it with the existing profile.

Run the following from the repository root as a regular user with Python 3.11+, curl and dpkg-deb. Review the simulated dependency changes before installing.

```sh
python3 linux/build.py
apt-get -s install --no-install-recommends ./kaze-linux_0.45.0-6_amd64.deb
sudo apt-get install --no-remove --no-install-recommends ./kaze-linux_0.45.0-6_amd64.deb
kaze-linux
```

For an offline build, pass `--cache /path/to/archives` with both original zip files listed above. The builder checks both SHA-256 digests. The package installs a desktop entry and scopes its AppArmor user namespace permission to `/opt/kaze-linux/kaze` for Chromium sandboxing. Profiles default to `~/.config/kaze-linux` and respect `XDG_CONFIG_HOME`. Purging the package with `sudo apt-get purge kaze-linux` leaves the profile intact.

Updates require a manual rebuild. Use a test profile until you have verified key storage, imports, model access and extensions for your environment. CI checks local page persistence and MCP replies against visible X11 dialog windows, then removes the package without uploading binaries.
