# AGENTS.md — 知识库入口指南

> **任何接入此知识库的 AI Agent 必须在处理用户请求前首先阅读本文档。**
> 本文档由系统自动加载，是 Agent 的"入职第一页"。

---

## 🚨 第一步：阅读规则（强制）

本文件同目录下还有以下规则文件，处理任何请求前按顺序阅读：

| 顺序 | 文件 | 用途 |
|------|------|------|
| 1 | `SCHEMA.md` | 目录结构、文件命名、双库映射规则、抖音路由规则 |
| 2 | `WORKFLOW.md` | 抖音 SOP、AI热点 SOP、异常处理流程 |

所有文件路径均为 `D:\my_knowledgebase\` 下的相对路径。

---

## ⚡ 请求类型 → 处理流程 速查

| 用户请求 | 处理流程 |
|---------|---------|
| 发送抖音链接 + "合入知识库" | → [流程A：抖音视频处理](#流程a抖音视频处理) |
| "获取抖音 Ai 收藏夹第一个视频" / "第 N 条" | → [流程A](#流程a抖音视频处理) 的 **A0**：先跑 `next.cmd` 取实时链接 |
| "帮我把这段文字记到知识库" | → [流程B：快速笔记](#流程b快速笔记) |
| "采集AI热点" / "更新热点" | → [流程C：AI热点采集](#流程cai热点采集) |

---

## 流程A：抖音视频处理

### A0. 收藏夹取链接（用户说「获取抖音 Ai 收藏夹第一个视频」/「第 N 条」时）

**一条命令**：实时拉取「Ai」收藏夹 → 实时顺序 → 自动跳过已入库 → 输出第一条未入库视频。

```powershell
D:\my_knowledgebase\tools\get-ai-video-link\next.cmd
```

- 脚本自带环境预置：`TEMP/TMP=<repo>\.tmp`、`DOUYIN_PROFILE_DIR=<repo>\.tmp\douyin-profile`；**不要**新建 profile / 重新扫码。
- 读输出末行 `__NEXT__ {...}`：`index / aweme_id / title / author / url`。
- **禁止**把 `personal/notes/douyin-ai-favorites-links.json` 的 `index:1` 当"实时第一条"（那是历史缓存，非实时）。
- 实时第 1 条已入库时，脚本会自动继续找第一条未入库的；返回 `no_unprocessed` 就如实告知用户。
- 取不到（未登录 / API 非 0）→ 中断并报告原因，**禁止**用缓存链接降级 → 不进入 A3。

### A1. 路由判断（先于一切）

收到抖音链接后，先判断目标库：

| 用户表述 | 目标库 | 写入路径 |
|---------|--------|---------|
| "上传到 **AI热点**" / "合入 **ai-hotspots**" | `ai-hotspots/` | `ai-hotspots/hotspots/` |
| **未指定** / "合入**个人**知识库" — 内容含 Codex 关键词（不区分大小写，含 Codex/CODEX/Codex CLI/Codex教程 等变体） | `personal/` | `personal/notes/codex_notes/`（自动创建） |
| **未指定** / "合入**个人**知识库" — 内容含 Obsidian 关键词（不区分大小写） | `personal/` | `personal/notes/obsidian/`（自动创建） |
| **未指定** / "合入**个人**知识库" — 内容不含上述任一关键词 | `personal/` | `personal/notes/`（有子文件夹要求则创建） |

### A2. 环境检查

```powershell
py -3.10 --version
ffmpeg -version
```

### A3. 执行提取

```powershell
py -3.10 D:\my_knowledgebase\tools\douyin-to-obsidian\douyin_to_obsidian.py --link "链接" --target personal  # 或 --target aihot
```

### A4. 错字修正 → 用户确认

1. 加载 `tools/douyin-to-obsidian/text_corrections.json`
2. 应用修正规则 + 人工修正（**保留英文原名，不翻译**）
3. 展示修正后内容给用户，等待确认

### A5. 写入笔记（按模板）

确认后，按 [📝 笔记模板](#笔记模板) 格式写入：

- **文件命名**：`抖音-{全标题}-{作者}.md`
- **存放路径**：按 A1 路由规则决定。根据内容关键词自动分流至对应子目录（`codex_notes/`、`obsidian/` 或默认 `notes/`）
- **冲突检测**：同名文件存在时提示用户，确认后覆盖

### A6. 更新索引

- 更新 `index.md` 对应库的表格行
- 追加 `log.md` 操作记录

### ⚠️ Skill 无法运行时

**不得跳过步骤创建空壳笔记**。必须报告缺失依赖，或让用户提供文本。

### ⛔ 链接/内容获取失败硬规则

使用 `get-douyin-videolink` 获取收藏夹视频时，**禁止使用项目缓存文件、历史链接或缓存清单中的链接作为降级路径**。如果无法从用户当前抖音账号中获取用户要求的视频链接或内容，必须立即中断流程，明确告知用户失败原因；不得继续调用 `douyin-to-obsidian`，不得创建、覆盖或补写任何笔记。

---

## 流程B：快速笔记

用户说"帮我把这段文字记到知识库"时：

### B1. 主题关键词自动分类

写入前先扫描内容，按以下优先级匹配主题关键词（不区分大小写），自动选择存储子目录：

| 关键词（子串匹配，不区分大小写） | 存储路径 |
|-------------------------------|---------|
| `codex`、`CODEX`、`Codex CLI`、`Codex教程` 等含 Codex 的变体 | `personal/notes/codex_notes/` |
| `obsidian`、`Obsidian`、`OBSIDIAN` 等含 Obsidian 的变体 | `personal/notes/obsidian/` |
| 无匹配 | `personal/notes/`（默认） |

### B2. 内容处理

1. **理解内容**：分析用户提供的文字，提取标题、标签、核心观点
2. **缺失字段询问**：标题不明、标签缺失时先问用户
3. **格式**：`{简短标题}.md`，非抖音内容不加"抖音-"前缀
4. **内容结构**：遵循 [📝 笔记模板](#笔记模板)，跳过"原始转录"段落

---

## 流程C：AI热点采集

执行 `D:\my_knowledgebase\ai-hotspots\fetch_aihot.py`，更新 `index.md` 热点段落。

---

## 📝 笔记模板

所有笔记必须包含以下结构（按需调整段落）：

```markdown
---
title: {标题}
tags: [主题词1, 主题词2, 主题词3]
source: {来源链接}
date: {内容日期}
author: {作者}
related: [[关联笔记标题1]], [[关联笔记标题2]]
---

# {标题}

## 视频摘要

{一段话概括全篇，150字以内}

## 核心观点

### 观点一：{小标题}

{展开说明}
> 关键概念使用 [[wikilink]] 关联其他笔记

### 观点二：{小标题}

{展开说明}

## 笔记

- {关键要点1}
- {关键要点2}

## 标签

#标签1 #标签2

## 原始转录（Whisper，已修正）

{完整转录文本，仅抖音视频有此段落}

## 备注

- 来源链接：{url}
- 采集时间：{YYYY-MM-DD}
```

> 非视频内容（快速笔记）省略"原始转录"段落，其余结构保持一致。

### ⚠️ 关联要求（必修）

| 要求 | 说明 |
|------|------|
| **标签不可通用** | 禁止仅用 `[抖音, 视频笔记, 2026]` 等无区分度的标签。必须包含具体主题词（如 `Codex, Agent, Skills管理`） |
| **related 必填** | 至少填写 1-2 条关联笔记的 `[[标题]]`，无关联可填 `[[MOC-{主题}]]` |
| **正文含双链** | 核心概念首次出现时使用 `[[wikilink]]`（如 `[[Agent]]`、`[[Codex]]`） |
| **关联 MOC** | 笔记创建后，确认对应 `personal/mocs/` 下 MOC 页面已包含本条笔记的入口（触发规则见下方 [MOC 创建规则](#-moc-创建规则)） |

---


### 🗂️ MOC 创建规则

| 场景 | 操作 |
|------|------|
| 新笔记主题命中已有 MOC（Agent / Codex / 浏览器自动化 / AI学习路径 等） | 直接追加到对应 MOC |
| 新笔记主题**不命中**任何现有 MOC | 先存入对应子目录，暂不建 MOC |
| 同一新主题**累积 ≥2 篇**笔记，且所有现有 MOC 均无法覆盖 | **自动创建**新 MOC（存至 `personal/mocs/MOC-{主题}.md`），回链该主题下所有相关笔记 |

> 新 MOC 创建后，同步：1) 更新 `index.md` 🗺️ 主题索引（MOC）段落；2) 将该主题关键词加入下方 🏷️ 主题关键词自动分类总表。

---
### 🧩 概念页自动生成规则

| 条件 | 操作 |
|------|------|
| 某 [[wikilink]] 被 **≥3 篇不同笔记**引用，且 concepts/ 下无对应页面 | **自动创建** concepts/{概念名}.md |
| 概念页内容 | 一句话定义 + 关联笔记列表（[[笔记标题]]）+ #概念 标签 |
| 概念页与笔记同主题 | 概念页可与主题关键词分流目录并存，不冲突 |

### 🩺 图谱健康检查规则

| 检查项 | 判定标准 |
|--------|---------|
| **幽灵节点** | wikilink 指向的页面不存在（concepts/、personal/ 下均无对应文件） |
| **孤立笔记** | 笔记无任何入链（无其他笔记引用它） |

- **触发时机**：每次新内容合入（流程A/流程B）完成后执行一次；或用户手动要求。
- **输出**：将问题清单追加写入 lint_reports/lint-graph-YYYYMMDD.md。
- **处理**：幽灵节点 → 若达到 ≥3 篇引用阈值则创建概念页，否则仅记录不处理；孤立笔记 → 提示用户是否需要补链或归档。

### 📋 log.md 记录粒度

| 事件类型 | 是否记录 |
|---------|---------|
| 笔记/热点入库 | ✅ 记录 |
| MOC 创建 | ✅ 记录（含 MOC-{主题}.md 路径） |
| 概念页生成 | ✅ 记录（含概念名） |
| 图谱健康检查 | ✅ 记录（含发现问题数） |
| 关键词分类总表更新 | ✅ 记录 |

---

## 📂 文件夹创建规则

| 知识库 | 规则 |
|--------|------|
| `personal/` | 用户主动要求创建子文件夹分类时 **允许**；`codex_notes/` 和 `obsidian/` 在匹配到对应关键词时 **自动创建**，无需用户确认；否则默认 `personal/notes/` |
| `ai-hotspots/` | ❌ **绝对禁止** 新建一级文件夹，目录结构固定 |

---

## 📁 路径速查

| 用途 | 绝对路径 |
|------|---------|
| 知识库根目录 | `D:\my_knowledgebase` |
| 个人笔记 | `D:\my_knowledgebase\personal\notes\` |
| Codex 相关笔记 | `D:\my_knowledgebase\personal\notes\codex_notes\` |
| Obsidian 相关笔记 | `D:\my_knowledgebase\personal\notes\obsidian\` |
| MOC 主题索引 | `D:\my_knowledgebase\personal\mocs\` |
| AI 热点 | `D:\my_knowledgebase\ai-hotspots\hotspots\` |
| 抖音 Skill | `D:\my_knowledgebase\tools\douyin-to-obsidian\` |
| 错字修正 | `D:\my_knowledgebase\tools\douyin-to-obsidian\text_corrections.json` |

---

## ⛔ 禁止操作

- ❌ 抖音内容在用户未指定时写入 `ai-hotspots/`
- ❌ AI 资讯写入 `personal/`
- ❌ 跳过 `douyin-to-obsidian` Skill 手工创建抖音笔记
- ❌ 未经用户确认覆盖已有文件
- ❌ 跳过 `index.md` 和 `log.md` 更新
- ❌ 创建无摘要/无观点的空壳笔记
- ❌ 未经用户明确要求，在 `personal/` 下自创文件夹（`codex_notes/` 和 `obsidian/` 例外，匹配对应关键词时自动创建）
- ❌ 在 `ai-hotspots/` 下新建一级文件夹
- ❌ 翻译英文插件/产品名称（保留原名）

---

## 🏷️ 主题关键词自动分类总表

> 以下关键词匹配规则适用于 **流程A（抖音）** 和 **流程B（快速笔记）**，统一管理内容自动分流。

| 主题 | 匹配关键词（子串，不区分大小写） | 存储子目录 |
|------|-------------------------------|-----------|
| Codex | `codex`、`CODEX`、`Codex CLI`、`Codex教程` 等 | `personal/notes/codex_notes/` |
| Obsidian | `obsidian`、`OBSIDIAN`、`Obsidian教程` 等 | `personal/notes/obsidian/` |

> **匹配优先级**：按上表从上到下匹配，命中即停止。Codex 优先级高于 Obsidian。
> **index.md 要求**：每个主题子目录在 index.md 中拥有独立的索引段落。

---

## 🛠️ 故障排查

| 问题 | 解决 |
|------|------|
| Skill 调用失败 | 确认 Python 3.10 + FFmpeg + pip 包（requests, openai-whisper, moviepy, imageio-ffmpeg, ffmpeg-python） |
| 转录乱码 | 检查并扩展 `text_corrections.json` |
| 链接失效 | 提示用户重新生成抖音分享链接 |
| 文件路径错误 | 使用绝对路径，反斜杠需转义 |
