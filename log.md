# AI 博主知识库 — 日志

> 追加写入，记录所有知识库操作（录入/查询/更新/冲突检测）
> 格式：`## [YYYY-MM-DD] 操作类型 | 描述`

---

## [2026-06-03] init | 知识库初始化
创建知识库目录结构，编写 SCHEMA.md、index.md、log.md。
基于 Karpathy/llm-wiki.md 模式，支持双知识库（个人+AI热点）。
配置 Horizon 作为 AI 信息收集系统。

## [2026-06-03] plan | 规划 Horizon 集成方案
- 克隆 Thysrael/Horizon 项目
- 配置中文输出
- 编写桥接脚本（Horizon 输出 → 知识库 Ingest）
- 配置定时 Lint（逻辑冲突检测）

## [2026-06-03] ingest | Horizon 首次采集成功
- 采集源：Hacker News、Reddit（r/LocalLLaMA、r/artificial）、RSS（Hugging Face Blog、OpenAI Blog）
- 采集时间范围：过去 24 小时
- 采集结果：29 条 → AI 分析后筛选 25 条（score ≥ 5.0）
- 输出文件：`horizon-2026-06-03-en.md`（14 KB，英文）
- 已导入到：`ai-hotspots/hotspots/AI热点-2026-06-03.md`
- 问题解决过程：
  - ❌ `.env` 文件 API 密钥前有多余空格 → ✅ 修复
  - ❌ `config.json` 模型名错误（`gpt-4o` → `deepseek-chat`）→ ✅ 修复
  - ❌ `orchestrator.py` 无条件调用 enrichment 导致卡死 → ✅ 注释掉
  - ✅ 最终成功生成摘要文件

## [2026-06-03] config | Horizon 配置更新
- `config.json` 添加 `ai.languages: ["zh"]`，下次采集将生成中文摘要
- `config.json` 关闭 `webhook`（未配置 URL）
- `config.json` 关闭 GitHub 源（避免 403）

---
## [2026-06-09] ingest | 抖音视频提取成功
- **视频链接**: https://v.douyin.com/3Pa-U3-HhLM/
- **视频标题**: 让Codex干活飞起 | Codex五大插件实测
- **视频作者**: 小韦用AI
- **视频ID**: 7646303972000681267
- **转录字数**: 1080 字
- **保存路径**: `personal/notes/codex_notes/抖音-让Codex干活飞起-小韦用AI.md`
- **使用工具**: `douyin-to-obsidian` Skill
- **AI摘要**: 五大插件（HyperFrame/Computer Use/Chrome/Slides/Coder）完整链路，覆盖动态页面→电脑操控→浏览器自动化→PPT生成→编程开发
- **索引更新**: ✅ 已更新 `index.md` 个人知识库段落
- **统计更新**: ✅ 个人笔记数 2 → 3

## [2026-06-09] ingest | 抖音视频存入 codex_notes 子目录
- **视频链接**: https://v.douyin.com/3Pa-U3-HhLM/
- **视频标题**: 让Codex干活飞起 | Codex五大插件实测
- **视频作者**: 小韦用AI
- **保存路径**: `personal/notes/codex_notes/抖音-让Codex干活飞起-小韦用AI.md`
- **修复**: codex_notes 从文件恢复为正确目录结构
- **索引更新**: ✅ 已更新 `index.md`
## [2026-10-08] moc | 创建 4 个 MOC 主题索引
- MOC-Agent → personal/mocs/MOC-Agent.md
- MOC-Codex → personal/mocs/MOC-Codex.md
- MOC-浏览器自动化 → personal/mocs/MOC-浏览器自动化.md
- MOC-AI学习路径 → personal/mocs/MOC-AI学习路径.md

## [2026-10-08] concept | 生成概念页 Agent
- 概念：Agent（智能体）
- 路径：concepts/Agent.md
- 依据：被 4 篇不同笔记引用，达到 ≥3 阈值

## [2026-10-08] graph-check | 图谱健康检查
- 报告：lint_reports/lint-graph-20261008.md
- 幽灵节点：28 个
- 孤立笔记：8 篇
- 主要问题：wikilink 使用简称，与精确文件名不匹配

## [2026-10-08] graph-repair | 统一修复图谱链接
- 修复范围：personal/notes/、personal/mocs/、concepts/
- 修复内容：将笔记简称统一为精确文件名，修复 `[[[[OpenConnector]]]]`，补建概念页 20 个
- 复检结果：幽灵节点 0 个，孤立 Markdown 笔记 0 篇
- 索引更新：✅ 已更新 `index.md` 概念索引与统计

## [2026-10-08] ai-hotspot | 拉取今日 AI 新闻热点
- 数据来源：AIHOT
- 条目数量：12 条
- 保存路径：`ai-hotspots/hotspots/AI热点-2026-10-08.md`
- 速览路径：`今日热点速览.md`
- 索引状态：✅ `index.md` 已存在今日热点条目，无重复追加

## [2026-10-09] ingest | 抖音「Ai」收藏夹第一条合入个人知识库
- **视频链接**: https://www.douyin.com/video/7693757870375319142
- **视频标题**: 帮你操作windows的开源项目
- **视频作者**: 企鹅加德
- **来源说明**: 通过 `get-ai-video-link` 在线采集抖音「Ai」收藏夹（`collects_id=7610341807192299291`），取**实时第一条**；未使用缓存清单/历史链接降级
- **保存路径**: `personal/notes/抖音-帮你操作windows的开源项目-企鹅加德.md`
- **转录处理**: base 模型 172 字 → small 模型复识别 + `text_corrections.json` + 人工修正（经用户确认）
- **关联建立**: related = `[[MOC-Agent]]`、`[[抖音-让Codex干活飞起-小韦用AI]]`；正文双链 `[[MCP]]`、`[[Agent]]`、`[[Computer Use]]`、`[[EgoLight]]`
- **MOC 更新**: `personal/mocs/MOC-Agent.md` 已追加入口
- **索引更新**: ✅ `index.md` 个人知识库段落（个人笔记 2 → 3），最后更新日期 2026-10-09
- **图谱检查**: `lint_reports/lint-graph-20261009.md`（幽灵节点 1：`MCP`，未达阈值仅记录；新增孤立笔记 0）
- **缓存清单刷新**: `personal/notes/douyin-ai-favorites-links.json` 101 → 120 条（工具增量语义）
- **概念页**: 未新增（`MCP` 引用数 1 < 3 阈值）

## [2026-10-09] verify | 在线查证视频所指项目并补进笔记
- **笔记**: `personal/notes/抖音-帮你操作windows的开源项目-企鹅加德.md`
- **结论**: 视频所指开源项目 = **CursorTouch/Windows-MCP**（MCP Server for Computer Use in Windows，MIT）
- **依据**: Vision Optional（不依赖传统视觉模型）+ Windows UI Automation 可访问性树 + platform 徽章 Windows 7–11 + 官方原文「latency … 0.2 to 0.5 secs」四项逐条对应，其中动作间隔为逐字命中
- **Star 数**: 视频口述 7.7K；第三方快照（2026-08-27）6,836，量级一致；GitHub API 当日限流未取实时值
- **偏差修正**: 视频「不截图」说法不严谨——Windows-MCP 保留 `Screenshot`/`Snapshot` 工具，准确表述为「默认走可访问性树、视觉可选」
- **同步更新**: `index.md` 摘要与标签、`personal/mocs/MOC-Agent.md` 入口描述、笔记 frontmatter 标签新增 `Windows-MCP`
- **图谱检查**: 幽灵节点仍为 1（`MCP`），未达 ≥3 阈值，`concepts/` 不新增页面
## [2026-12-23] ingest | 抖音「Ai」收藏夹 3 条视频合入 AI 热点库
- 来源：当前登录抖音账号的「Ai」收藏夹实时链接，未使用缓存链接或历史链接降级
- 保存路径：
  - ai-hotspots/hotspots/抖音-如何用AI赚企业的钱？开源项目拆解Agnes Harness-数字游牧人Samuel.md
  - ai-hotspots/hotspots/抖音-如何在不同 Agent 之间交接工作流？-云八云.md
  - ai-hotspots/hotspots/抖音-AI视频远景人脸一致性&清晰度硬控-李一帆.md
- 处理：get-douyin-videolink + douyin-to-obsidian Skill；Whisper base 转录；应用 text_corrections.json 与人工专名修正；经用户确认后入库
- 索引/MOC：已更新根索引 index.md 与 personal/mocs/MOC-Agent.md
- 关联补充：Filee 笔记已加入 personal/mocs/MOC-AI学习路径.md
- 关联补充：AI 视频远景人脸一致性笔记已加入 personal/mocs/MOC-AI学习路径.md

## [2026-12-23] graph-check | 抖音「Ai」收藏夹后续 5 条入库后图谱检查
- 报告：lint_reports/lint-graph-20261223.md
- 扫描：64 个 Markdown 文件
- 结果：幽灵节点 4 个，孤立笔记 25 篇；本次连续批次新增笔记孤立数 0
- 处理：历史问题仅记录，不自动补链、创建概念页或归档

## [2026-12-23] ingest | 抖音「Ai」收藏夹第 10–14 条合入 AI 热点库
- 来源：当前登录抖音账号收藏夹实时顺序，以第 9 条为锚点继续获取
- 保存路径：
  - ai-hotspots/hotspots/抖音-Windows-MCP：帮你操作 Windows 的开源项目-企鹅加德.md
  - ai-hotspots/hotspots/抖音-AI 开发微信小程序技巧：选择合适的 Skill-刘多鱼.md
  - ai-hotspots/hotspots/抖音-用 AI 完成数据分析项目：从数据清洗到报告验证-不知渭河-退休版.md
  - ai-hotspots/hotspots/抖音-Umi-OCR：本地离线 OCR 识别工具-阿龙工具箱ALo.md
  - ai-hotspots/hotspots/抖音-Agent 长任务上下文怎么压缩-小哲讲面经.md
- 处理：实时浏览器会话取详情；Whisper small 转录；应用 text_corrections.json 与人工术语修正；经用户确认后入库
- 索引/MOC：已更新根索引、MOC-Agent 与 MOC-AI学习路径

## [2026-12-23] ingest | 抖音「Ai」收藏夹第 23–27 条合入 AI 热点库
- 来源：当前登录抖音账号收藏夹实时顺序，以第 22 条为锚点继续获取
- 结果：本轮 5 条完成实时详情获取、Whisper small 转录、术语校正并经用户确认
- 保存路径：
  - ai-hotspots/hotspots/抖音-微信接入Codex，手机也能操控Ai干活了。-极深网络.md
  - ai-hotspots/hotspots/抖音-Matt Pocock 新 Skill：Wayfinder-Fancy.md
  - ai-hotspots/hotspots/抖音-Codex 自带一套长期记忆系统 Memories-李云放而已.md
  - ai-hotspots/hotspots/抖音-字节二面：Agent长期记忆怎么设计-小哲讲面经.md
  - ai-hotspots/hotspots/抖音-换电脑后，Codex 对话全没了？-Caleb製造.md
- 处理：复用当前 CDP 登录会话；未使用缓存链接或新登录窗口；应用 text_corrections.json 与人工专名修正
- 索引/MOC：已更新根索引 index.md、MOC-Agent 与 MOC-Codex

## [2026-12-23] graph-check | 抖音「Ai」收藏夹累计 20 条入库后最终图谱检查
- 报告：lint_reports/lint-graph-20261223.md
- 扫描：76 个 Markdown 文件
- 结果：本轮累计新增笔记 20 篇均无孤立节点；幽灵节点 4 个，历史孤立笔记 25 篇
- 处理：第 19 条失败视频未创建笔记；历史问题仅记录，不自动补链、创建概念页或归档

## [2026-12-23] ingest | 抖音「Ai」收藏夹第 20–22 条合入 AI 热点库
- 来源：当前登录抖音账号收藏夹实时顺序，以第 18 条为锚点继续获取
- 结果：本轮 3 条全部完成转录、校正并经用户确认
- 保存路径：
  - ai-hotspots/hotspots/抖音-AI Agent 开发岗需要达到什么程度-27小赵学AI.md
  - ai-hotspots/hotspots/抖音-电脑能运行哪些大模型-傅怼怼的AI生活.md
  - ai-hotspots/hotspots/抖音-把 AI 工作台部署成公网网站-老陈是小登.md
- 处理：实时浏览器会话取详情；Whisper small 转录；应用 text_corrections.json 与人工术语修正；经用户确认后入库
- 索引/MOC：已更新根索引、MOC-Agent 与 MOC-AI学习路径

## [2026-12-23] graph-check | 抖音「Ai」收藏夹第 10–14 条入库后图谱检查
- 报告：lint_reports/lint-graph-20261223.md
- 扫描：69 个 Markdown 文件
- 结果：幽灵节点 4 个，孤立笔记 25 篇；本次新增笔记孤立数 0
- 处理：历史问题仅记录，不自动补链、创建概念页或归档


## [2026-12-23] graph-check | 抖音「Ai」收藏夹 3 条视频入库后图谱检查
- 报告：lint_reports/lint-graph-20261223.md
- 扫描：59 个 Markdown 文件
- 结果：幽灵节点 4 个，孤立笔记 26 篇；本次新增笔记孤立数 0
- 处理：历史问题仅记录，不自动创建概念页、不自动补链或归档

## [2026-12-23] ingest | 抖音「Ai」收藏夹后续 5 条视频合入 AI 热点库
- 来源：当前登录抖音账号收藏夹实时顺序中，上次已处理第 4 条之后的第 5–9 条
- 保存路径：
  - ai-hotspots/hotspots/抖音-Vibe知识大赏：Super-agent 是什么？-小白debug.md
  - ai-hotspots/hotspots/抖音-动手前，先让AI拷问你：grill-me-智行olo.md
  - ai-hotspots/hotspots/抖音-让多个 Agent 共用同一份记忆-可事可乐.md
  - ai-hotspots/hotspots/抖音-Filee 文件格式转换工具教程-鱼了个鱼.md
  - ai-hotspots/hotspots/抖音-一周12万Star：高风险开源项目-赛博自由老爹.md
- 处理：实时浏览器会话取详情；Whisper small 转录；网络中断后刷新播放地址并重试；应用 text_corrections.json 与人工专名修正；经用户确认后入库
- 索引/MOC：已更新根索引 index.md 与 personal/mocs/MOC-Agent.md

## [2026-12-23] ingest | 抖音「Ai」收藏夹第 15–18 条合入 AI 热点库
- 来源：当前登录抖音账号收藏夹实时顺序，以第 14 条为锚点继续获取
- 跳过：第 19 条 Harness 插件视频转录仅得到 7 个字，按规则不入库
- 保存路径：
  - ai-hotspots/hotspots/抖音-dsh-synapse：DeepSeek Harness 对话地图-良面Lab.md
  - ai-hotspots/hotspots/抖音-DeepSeek Harness 控制米家智能-BeataCare.md
  - ai-hotspots/hotspots/抖音-DeepSeek Harness 插件怎么选？6 个推荐-林阿福.md
  - ai-hotspots/hotspots/抖音-MOSS：多人语音识别与完整字幕-盛宴学AI.md
- 处理：实时浏览器会话取详情；Whisper small 转录；应用 text_corrections.json 与人工专名修正；经用户确认后入库
- 索引/MOC：已更新根索引、MOC-Agent 与 MOC-AI学习路径

## [2026-12-23] ingest | AI 热点采集（AIHOT 日报）
- 采集源：AIHOT REST API v1（https://aihot.news/api/v1/dailies/latest）
- 日报日期：2026-12-23；版块条目 12 条 + 今日重点 3 条 + 快讯 10 条
- 保存路径：
  - ai-hotspots/hotspots/AI热点-2026-12-23.md
  - 今日热点速览.md（速览版）
- 索引：已更新 index.md「🔥 AI 行业热点库」近期热点段落
- 备注：AIHOT 旧接口 /api/public/* 已于 2026-10-31 停用，本次将 fetch_aihot.py 迁移至 /api/v1（读取 report 字段、字段映射 source→source.name、url→links.original，并新增「今日重点」「快讯」版块；UA 更新为 aihot-api/2.0.0 + 匿名 actor 标识）

## [2026-12-24] ingest | 抖音「Ai」收藏夹实时第二条（新视频）合入个人知识库
- **视频链接**: https://www.douyin.com/video/7720479294253698355
- **视频标题**: 企业做 AI 落地，应该用哪个 Harness？
- **视频作者**: 第四种黑猩猩
- **来源说明**: 实时采集抖音「Ai」收藏夹（collects_id=7610341807192299291）。实时第一条「字节二面：Agent长期记忆怎么设计」已于 2026-12-23 入库为重复，经用户确认改为处理实时第二条新视频；未使用缓存清单/历史链接降级
- **保存路径**: `personal/notes/抖音-企业做 AI 落地，应该用哪个 Harness？-第四种黑猩猩.md`
- **转录处理**: Whisper small 转录；应用 text_corrections.json 与人工专名修正（Agnus→Agnes、MHS→MCP、Azint→Agent、Azint.md→AGENTS.md、公单→工单、复判→复盘、附用→复用 等），经用户确认
- **关联建立**: related = [[抖音-如何用AI赚企业的钱？开源项目拆解Agnes Harness-数字游牧人Samuel]]、[[MOC-Agent]]；正文双链 [[Agent]]、[[Skills]]
- **MOC 更新**: `personal/mocs/MOC-Agent.md` 已追加入口
- **索引更新**: ✅ `index.md` 个人知识库段落（个人笔记 3 → 4），最后更新日期 2026-12-24

## [2026-12-24] graph-check | 抖音「Ai」收藏夹新视频入库后图谱检查
- 报告：lint_reports/lint-graph-20261224.md
- 扫描：84 个 Markdown 文件
- 结果：幽灵节点 4 个（均为历史问题），孤立笔记 27 篇（较上次 +2，为新增的 AI热点-2026-12-23/24 日报文件）
- 本次新增笔记入链 0 孤立，出链全部命中既有页面，未新增幽灵节点
- 处理：历史问题仅记录，不自动补链、创建概念页或归档

## [2026-12-25] tooling | 抖音「Ai」收藏夹取链优化落地（next.cmd + 环境预置 + 术语表）
- 新增 `tools/get-ai-video-link/next_unprocessed.py` + `next.cmd`：实时拉取收藏夹 → 对账已入库笔记 → 自动跳过重复 → 输出 `__NEXT__` JSON（第一条未入库视频 index/aweme_id/title/author/url）
- 脚本内置：TEMP/TMP→`<repo>\.tmp`、DOUYIN_PROFILE_DIR→`<repo>\.tmp\douyin-profile`、API 重试 3 次、多页扫描（默认 200 条）
- 修复对账口径：排除 `douyin-ai-favorites.md` 缓存清单（它含全部历史 aweme_id，不能当已入库证据）；aweme_id 用 `[0-9]{19}` 匹配 + 标题前 16 字回退匹配
- 实测：扫描 173 条，前 8 条均判「已入库」，第一条未入库 = #20 `7674404517789964214`（李不白 Zephyr，12-23 曾因转录失败被跳过）
- 文档更新：AGENTS.md 新增 A0（一条命令取收藏夹链接）；WORKFLOW.md 提速清单环境变量改「必须」+ next.cmd 首选入口 + Blocked by 重试；SKILL.md 增首选入口说明
- `text_corrections.json` 增补 47 条修正对：Agnes Harness 专有名词（AGH/System 1/MCP/AGENTS.md 等）+ AI 技术同音字（公单→工单、复判→复盘、附用→复用 等）

## [2026-12-25] asr | faster-whisper 安装与 A/B 实测（未改默认）
- 安装 faster-whisper 1.2.1（py -3.10；依赖 ctranslate2 4.9.5 / onnxruntime / av 等）；首次下载 small 模型到 HF 缓存
- 改造 `tools/douyin-to-obsidian/douyin_to_obsidian.py`：新增 `transcribe_with_faster_whisper` + `transcribe_audio` 分发；`config.py` 新增 `ASR_BACKEND`（默认 `whisper`），环境变量 `DOUYIN_ASR` 可覆盖；faster 失败自动回退 openai-whisper
- A/B（同一 8.2 分钟音频，16 逻辑核 CPU 无独显）：openai-whisper small 354.3s；faster-whisper small int8 beam5 551.0s；beam1+VAD 153.9s；beam3+VAD 247.5s
- 质量：beam1/3+VAD 相似度 0.951/0.959，出现 AGH→Agent、AGENTS.md→Agnis.md、漏句、作者名乱码 → 不达标
- 决策：默认保持 whisper（质量优先）；faster-whisper 作为可选开关（`DOUYIN_ASR=faster-whisper`）
- 文档：WORKFLOW.md 提速清单 #8、douyin-to-obsidian/SKILL.md 增 ASR 后端说明


