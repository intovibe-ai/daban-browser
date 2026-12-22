# Daban Browser Skills

Daban Browser's skills market. Each folder contains a `SKILL.md` in the
[Agent Skills](https://agentskills.io) format (a `name` and `description` in YAML frontmatter,
followed by step-by-step instructions). Daban Browser lists them in **Skills › Market**, where you
can add the ones you need; an added skill stays up to date until you edit it locally, and edited
skills are never overwritten.

| Skill | What it does |
|---|---|
| [`web-to-markdown`](web-to-markdown/SKILL.md) | Saves a web page as a clean Markdown file |
| [`xiaohongshu-limit-check`](xiaohongshu-limit-check/SKILL.md) | 小红书发笔记前的防限流自检 |
| [`export-jd-orders`](export-jd-orders/SKILL.md) | 导出京东全部历史订单为表格 |
| [`export-alipay-bills`](export-alipay-bills/SKILL.md) | 导出支付宝全部账单为表格 |
| [`export-taobao-orders`](export-taobao-orders/SKILL.md) | 导出淘宝/天猫全部历史订单为表格 |

Skills are written for Daban Browser's built-in agent and MCP workflow: they read pages through
[BrowserMCP](https://github.com/jackwener/BrowserMCP) (`tab.read()`) and save artifacts via
`save_file`. External agents connected through `daban-mcp` can also reuse these instructions with
their own file-writing tools.

Running `node scripts/skills-index.mjs` validates all skills in this folder and generates
`Website/skills/index.json` along with `Website/skills/<id>/SKILL.md`. To add or improve a skill,
open a pull request with its folder and run `node scripts/skills-index.mjs` to verify the schema.

A site-specific skill may include `icon.png` (or `.svg`, `.webp`; max 32 KB, 64×64 recommended)
next to `SKILL.md` so Daban Browser renders the icon on its skill card.
