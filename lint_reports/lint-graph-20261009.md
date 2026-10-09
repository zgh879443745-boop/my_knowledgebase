# 图谱健康检查报告

- 检查时间：2026-10-09
- 扫描范围：personal/notes/（含子目录）+ personal/mocs/ + concepts/ + personal/ideas/ + personal/drafts/
- 触发时机：抖音「Ai」收藏夹第一条内容合入（流程A）完成后自动执行

## 🕳️ 幽灵节点（wikilink 指向不存在的页面）

| 目标 | 被引用次数 | 引用笔记 |
|------|-----------|---------|
| `MCP` | 1 | 抖音-帮你操作windows的开源项目-企鹅加德 |

- **阈值判定**：`MCP` 仅被 **1 篇**笔记引用（< 3），按规则 **不创建** `concepts/MCP.md`，仅记录。
- **其余 wikilink 全部可解析**：`Agent`、`Computer Use`、`EgoLight`、`MOC-Agent`、`抖音-让Codex干活飞起-小韦用AI` 均指向已存在页面。

## 🏝️ 孤立笔记（无任何入链）

- **本次无新增孤立笔记**：新笔记已被 `personal/mocs/MOC-Agent.md` 收录（入链 1）。
- 存量例外：`personal/notes/douyin-ai-favorites.md` —— Ai 收藏夹链接清单辅助文件，非知识笔记，不计入孤立笔记（与 2026-10-08 报告口径一致）。

## 🔧 处理建议

- `MCP` 保持记录；当引用它的笔记累积到 **≥3 篇** 时，自动创建 `concepts/MCP.md`（一句话定义 + 关联笔记列表 + `#概念` 标签）。
- 若后续再出现「Windows 桌面自动化 / Computer Use」主题笔记（当前 1 篇），达 ≥2 篇且现有 MOC 均不覆盖时，可新建 `personal/mocs/MOC-桌面自动化.md` 并回链该主题下全部笔记。

## ✅ 本次结论

| 项目 | 结果 |
|------|------|
| 幽灵节点 | 1 个（`MCP`，未达阈值，仅记录） |
| 新增孤立笔记 | 0 篇 |
| 新建概念页 | 0 个 |
| MOC 更新 | `MOC-Agent` 已追加新笔记入口 |

## 🔎 补充：笔记项目名在线查证（同日）

- 笔记 `抖音-帮你操作windows的开源项目-企鹅加德.md` 原「项目名待确认」已解决：项目为 **CursorTouch/Windows-MCP**（外部来源，非 wikilink）。
- 该笔记新增外部链接（GitHub / PyPI / ecosyste.ms 快照），不产生新的幽灵节点；`[[MCP]]` 仍为唯一未解析 wikilink，引用数仍为 1，未达 ≥3 阈值。
- 本地 wikilink 解析状态不变：`Agent`、`Computer Use`、`EgoLight`、`MOC-Agent`、`抖音-让Codex干活飞起-小韦用AI` 全部可解析。
