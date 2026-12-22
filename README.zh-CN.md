<div align="center">

<img src="Website/icon-512.png" width="96" height="96" alt="搭班浏览器 Daban Browser" />

# 搭班浏览器 (`daban-browser`)

**Intovibe 引途心流出品的人机协同云机浏览器，内置面向 AI 员工的 BrowserMCP 能力。**

<a href="https://github.com/intovibe-ai/daban-browser"><img src="https://img.shields.io/badge/%E4%BB%93%E5%BA%93-intovibe--ai%2Fdaban--browser-3D4A36?style=for-the-badge&logo=github&logoColor=white" alt="intovibe-ai/daban-browser" /></a>
<a href="linux/README.md"><img src="https://img.shields.io/badge/Ubuntu%2024.04-daban--browser%20.deb-C97B43?style=for-the-badge&logo=ubuntu&logoColor=white" alt="Ubuntu 24.04 安装包" /></a>
<a href="https://daban.work"><img src="https://img.shields.io/badge/%E5%AE%98%E7%BD%91-daban.work-2A2620?style=for-the-badge" alt="daban.work" /></a>

[English](README.md) · **简体中文**

</div>

<p align="center"><img src="assets/daban-browser.jpg" width="880" alt="运行在搭班云工作站桌面上的搭班浏览器" /></p>

**搭班浏览器**（`daban-browser` / **Daban Browser**）是为 Intovibe（搭班）云工作站打造的桌面浏览器。人类员工与 AI 员工（Codex、Claude Code、Kimi、Pi、Cursor 等）共享同一个已登录的真实浏览器环境：AI 在独立的任务标签组中并行工作、实时展示每一步操作，在付款、发布、删除等高风险动作前主动请求人工确认，人类随时可以一键接管。

## 核心特性

| 特性 | 说明 |
|---|---|
| **人机共享真实标签页** | AI 在以任务命名的后台标签组中执行网页操作，不打断你正在浏览的标签页；随时按 `⌘.` / `Ctrl+.` 即可亲手接管，完成后一键交还。 |
| **高风险操作前必先确认** | 涉及支付、发布、删除或执行敏感动作前，页面底部会弹出明确的操作确认卡片，未经允许绝不越权执行。 |
| **内置 `daban-mcp` 桥接服务** | 通过本地 MCP 启动器（`~/.config/daban-browser/bin/daban-mcp`）向 Claude Code、Codex、Kimi、Pi 等外部 Agent 开放已登录标签页与网页会话。 |
| **纯正搭班品牌视觉体系** | 全面适配搭班官方设计规范（`Paper #F2EAD5`、`Paper 2 #EAE0C6`、`Sage Ink #3D4A36`、`Amber #C97B43`、`Ink #2A2620`）与四圆点品牌标识，首次启动自动跳过初始化向导直达浏览器起始页。 |
| **云工作站桌面开箱即用** | 在 Ubuntu 24.04 + XFCE4 云机安装时，自动将「搭班浏览器」固定至底部 Dock，并同步应用 `#F2EAD5` 搭班主题云机桌面壁纸。 |
| **可复用的网页技能市场** | 支持 [Agent Skills](https://agentskills.io) 标准格式（见 [`skills/`](skills)），可将常用网页流程（账单/订单导出、发稿前限流自检、网页转 Markdown 等）沉淀为一句指令。 |

## 快速构建与安装（Ubuntu 24.04 云机）

在 Ubuntu 24.04（`amd64`，X11 / XFCE4 桌面）上构建并安装 `daban-browser`：

```sh
python3 linux/build.py
apt-get -s install --no-install-recommends ./daban-browser_0.45.0-7_amd64.deb
sudo apt-get install --no-remove --no-install-recommends ./daban-browser_0.45.0-7_amd64.deb
```

安装完成后可点击云机底部 Dock 的 **搭班浏览器** 图标启动，或在桌面终端执行：

```sh
daban-browser
```

- **程序安装目录**：`/opt/daban-browser`（命令行入口 `/usr/bin/daban-browser`）
- **桌面启动器**：`/usr/share/applications/daban-browser.desktop`
- **用户数据目录**：默认 `$XDG_CONFIG_HOME/daban-browser` 或 `~/.config/daban-browser`（可通过环境变量 `DABAN_USER_DATA` 指定）
- **MCP 桥接入口**：`~/.config/daban-browser/bin/daban-mcp`

离线缓存构建、AppArmor 沙箱配置与自动化 X11 / MCP 弹窗冒烟测试说明详见 [`linux/README.md`](linux/README.md)。

## 接入 AI 员工与模型网关

### 1. 接入外部 Agent（Codex / Claude Code / Kimi / Pi / Cursor）

打开浏览器 **设置 › 外部 Agent**，可对本机已识别的客户端一键连接，或复制生成的 `daban-mcp` MCP 配置接入云机 Daemon 与其他 MCP 客户端。连接后可直接让 AI 读取或操作当前已登录页面：

```text
读取我在搭班浏览器里打开的页面，把关键价格整理进 plan.md
```

### 2. 配置内置 Agent 的自定义 OpenAI 兼容端点

搭班浏览器侧边栏内置 Agent 支持接入任意兼容 OpenAI Chat Completions（含流式输出与 function calling）的模型网关：

1. 打开 **设置 › Agent › 添加自定义端点…**。
2. 填写网关**名称**与 **Base URL**（例如企业网关或本地 `http://127.0.0.1:3425/v1`）。
3. 填入 **API 密钥**（本地免鉴权网关可留空），选择支持工具调用的模型即可开始执行浏览器任务。

## 仓库目录结构

| 目录 / 文件 | 说明 |
|---|---|
| [`linux/`](linux) | Ubuntu 24.04 `.deb` 构建脚本（`build.py`）、ASAR 品牌定制与原生弹窗补丁（`patch_daban.py`、`patch_dialogs.py`）、XFCE4 Dock 固定与桌面壁纸脚本及冒烟测试 |
| [`skills/`](skills) | 浏览器技能市场源码（`SKILL.md` 格式，通过 `node scripts/skills-index.mjs` 生成索引） |
| [`Website/`](Website) | 产品展示静态站点与技能市场静态索引（`wrangler.jsonc`） |
| [`.github/workflows/linux.yml`](.github/workflows/linux.yml) | Ubuntu 24.04 自动构建、桌面入口校验与 Xvfb / BrowserMCP 原生对话框回归测试流水线 |

搭班浏览器的底层网页自动化协议基于开源项目 [BrowserMCP](https://github.com/jackwener/BrowserMCP)（Apache-2.0）。

## 反馈与问题排查

问题反馈与需求建议请提交至 [intovibe-ai/daban-browser/issues](https://github.com/intovibe-ai/daban-browser/issues)，并附上当前 `daban-browser` 版本号（`Daban › 关于 Daban`）。
