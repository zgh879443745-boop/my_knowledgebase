# 🔄 标准操作流程 (SOP)

> **本文件定义所有 Agent 必须遵循的操作剧本。**

## 🎬 流程一：抖音视频 → 个人知识库

### 触发条件
- 用户输入包含 `v.douyin.com` 或 `douyin.com` 链接。
- 用户语义包含：“提取抖音”、“合入个人知识库”、“下载这个视频内容”。

### ⚠️ 强制规则
**每次用户给链接并要求合入个人知识库时，都必须尝试使用 `douyin-to-obsidian` skill 提取内容。**

---

### 操作步骤

#### 1. 识别与预处理
- **链接提取**：使用正则提取 `https://v.douyin.com/...` 或长链接。
- **获取失败硬规则**：不得使用项目缓存文件、历史链接或缓存清单中的链接作为降级路径。如果无法从用户当前抖音账号获取要求的视频链接或内容，立即中断并明确告知用户，不得继续提取或写入。
- **环境校验**：
  - 检查 `py -3.10` 是否可用。
  - 检查 `ffmpeg` 是否在 PATH 中（Skill 依赖）。
- **Skill 调用**：**必须**指定使用 `douyin-to-obsidian` (路径：`D:\my_knowledgebase\tools\douyin-to-obsidian\`)。**禁止使用其他工具或手动下载。**

#### 1.5 登录会话连续性（强制，避免重复扫码）
- 用户已经在抖音窗口登录时，先复用当前正在运行的浏览器进程和 profile，不得为了调用下一个步骤重新打开一个新的 profile 或新的登录窗口。
- `get-ai-video-link`、`douyin-favorites-to-knowledge`、`douyin-to-obsidian` 可能默认使用不同的 profile。三者必须显式统一到同一个可读写 profile，或直接连接当前已登录浏览器的页面上下文；不得把“新窗口显示登录页”误判为账号掉线。
- 如果 profile 被占用、出现 `ProcessSingleton`/Lock file 错误，禁止复制 profile 后再次扫码。优先连接现有浏览器的远程调试会话（例如 CDP 端口 9229）；只有当前已登录页面本身显示未登录时，才请求用户重新登录。
- Cookie 文件能够导出不等于 `yt-dlp` 一定能解析抖音详情。出现 `Fresh cookies (not necessarily logged in) are needed` 时，先复核当前浏览器页面和会话，不得立即打开第二个登录窗口。
- 标准 CLI 解析失败但当前浏览器确认已登录时，允许在项目 Skill 范围内从当前页面请求 `aweme/detail`，取得本次会话生成的 `play_addr`，再交给 `douyin_downloader.py` 的下载、音频和转录函数继续处理。该路径仍必须使用当前实时视频地址，禁止使用缓存链接。
- 处理完成后仅保留正式笔记和必要日志；Cookie、profile 副本、视频、音频、转录中间 JSON 均放入临时目录，禁止进入笔记、日志或 Git 提交。

#### 2. 内容提取与修正
- **执行 Skill**：运行 `py -3.10 D:\my_knowledgebase\tools\douyin-to-obsidian\douyin_to_obsidian.py --link "链接" --target personal`（AI热点则用 `--target aihot`）。
- **加载修正规则**：读取 `D:\my_knowledgebase\tools\douyin-to-obsidian\text_corrections.json`。
- **自动替换**：对 Whisper 转录结果应用 JSON 中的映射规则（如"人设部"->"人社部"）。
- **人工校验**：将修正后的文本展示给用户，询问："错字修正结果是否正确？是否需要补充？"
- **等待确认**：**必须**等到用户确认后，才能执行写入操作。

#### 3. 文件命名与冲突检测
- **命名规则**：`抖音-视频标题前20字-作者.md`（例如：`抖音-公司要求学AI考证书指南-宁说宁话.md`）。
- **冲突检测**：先按主题关键词判断目标子目录（见 AGENTS.md 主题关键词自动分类总表），再检查对应路径下是否有同名文件。
  - 检查 `D:\my_knowledgebase\personal\notes\` 下是否存在同名文件。
  - **如果冲突**：
    1. 提示用户："⚠️ 视频重复，知识库中已存在该内容：" + [展示旧内容]。
    2. 询问："是否覆盖更新？"
    3. **若用户同意**：读取旧文件，用新提取的内容**替换**原有内容（保留原文件元数据如创建时间）。
    4. **若用户拒绝**：停止操作，提示用户手动检查。

#### 4. 合入知识库
- **写入路径**：按主题关键词自动分流（详见 AGENTS.md 🏷️ 主题关键词自动分类总表）
  - Codex 类：`D:\my_knowledgebase\personal\notes\codex_notes\`（目录不存在时自动创建）
  - Obsidian 类：`D:\my_knowledgebase\personal\notes\obsidian\`（目录不存在时自动创建）
  - 默认：`D:\my_knowledgebase\personal\notes\`
- **更新索引**：
  - 打开 `D:\my_knowledgebase\index.md`。
  - 在 `🧠 个人知识库` 表格中追加新行（或更新旧行）。
  - 更新统计信息（笔记总数 +1 或不变）。
- **更新日志**：
  - 在 `D:\my_knowledgebase\log.md` 中记录操作时间、链接、文件路径。

#### 4.5. 建立关联

- **标签检查**：确认 frontmatter `tags:` 包含具体主题词（禁止仅 `[抖音, 视频笔记, 2026]`）。
- **双链注入**：在正文核心概念首次出现处插入 `[[wikilink]]`（如 `[[Agent]]`、`[[Codex]]`）。
- **related 填写**：在 frontmatter 中填写至少 1-2 条 `related:` 关联笔记。
- **MOC 维护**：检查 personal/mocs/ 下对应 MOC 页面（如 MOC-Agent.md、MOC-Codex.md）是否已收录本条笔记，未收录则追加；若同一新主题已累积 ≥2 篇且无 MOC 覆盖，按 AGENTS.md 规则自动创建新 MOC。
- **概念页生成**：检查正文 wikilink 是否被 ≥3 篇不同笔记引用，达到阈值且 concepts/ 无页面时自动创建概念页。
- **图谱健康检查**：合入完成后扫描幽灵节点与孤立笔记，问题清单追加至 lint_reports/lint-graph-YYYYMMDD.md。
- **log 记录**：将「笔记入库 / MOC 创建 / 概念页生成 / 图谱检查」事件均追加至 log.md。

#### 5. 结果反馈
- 向用户展示：
  - 保存路径。
  - 索引更新状态。
  - 核心观点总结（从视频内容中提取）。

#### 6. 提速清单（Agent 必读，避免重复踩坑）

> 2026-12-23 沉淀：抖音入库曾因「沙箱试错 + 重复扫码 + 通读源码」耗时约 51 分钟，其中真正下载 + 转录仅约 11 分钟。以下规则把环境摩擦降到最低。

1. **先判定子进程与沙箱**：抖音入库 = 浏览器采集 + 下载 + Whisper 转录，全走子进程（Playwright/ffmpeg），需命名管道。会话沙箱为 `workspace-write`/`read-only` 时，这些命令必须用 `danger-full-access` 提权；已是 `danger-full-access` 则直接跑。判断法：任务是否「启动浏览器 / 下载 / 转录 / 编译」？是 → 需要子进程。

2. **环境变量（必须；2026-12-24 实测：全访问下不设 TEMP/TMP 仍报 mkdtemp EPERM）**：
   - `TEMP`/`TMP`：**必须**设为工作区可写目录 `D:\my_knowledgebase\.tmp`（否则 Playwright 报 `EPERM mkdtemp`）。
   - `DOUYIN_PROFILE_DIR`：指向 `D:\my_knowledgebase\.tmp\douyin-profile`（已登录 profile 副本）。
   - **省事**：直接跑 `tools\get-ai-video-link\next.cmd`，脚本已内置这些环境预置。

3. **登录态先查再扫码**：先跑 `get-ai-video-link\.venv\Scripts\python.exe browser_login.py status`；两个 profile 都 `login_required` 才让用户扫码；复用现有 profile，禁止新建 profile 或重复扫码。

4. **先跑后读**：先 `py -3.10 douyin_downloader.py --link "<url>" --action info` 看真实报错，再针对性读代码，不要通读源码。

5. **取实时第一条，勿读缓存**：`personal/notes/douyin-ai-favorites-links.json` 的 `index:1` ≠ 收藏夹实时第一条。**直接跑**：

   ```powershell
   D:\my_knowledgebase\tools\get-ai-video-link\next.cmd
   ```

   它实时拉取收藏夹、自动跳过已入库笔记，给出「实时顺序中第一条未入库视频」的 `__NEXT__` JSON（含 url）。别再手工 grep 查重 + 问用户挑哪条。
   - 对账只认 notes 里的 aweme_id / 标题；`douyin-ai-favorites.md` 缓存清单**不算**已入库。
   - 实时第 1 条已入库（被重新收藏顶上来）→ 脚本自动取第一条未入库的。

6. **模型按标题预判**：标题含英文/专名（Harness / Agent / System 1 / MCP 等）→ `small`；纯中文闲聊 → `base`。

7. **「Blocked by」瞬时风控**：导航后先 `sleep 2s` 再 `fetch`；拿不到 JSON 就重试 3 次（`next_unprocessed.py` 已内置）。不要因一次失败就判登录失效或改读缓存。

8. **ASR 后端（2026-12-25 A/B 实测 → 默认仍用 openai-whisper）**：已装 faster-whisper 1.2.1，`config.py` 的 `ASR_BACKEND` 默认 `whisper`；`DOUYIN_ASR=faster-whisper` 可切换（失败自动回退）。本机 16 核 CPU 同一 8.2 分钟音频：openai-whisper small 354s；faster-whisper(beam5) 551s 更慢；beam1+VAD 154s、beam3+VAD 248s 更快但质量下降（AGH→Agent、AGENTS.md→Agnis.md、漏句、作者名乱码，相似度 0.951/0.959）。→ **质量优先用 whisper**；只有赶时间才切 faster-whisper 并人工复核。

---

## 🔥 流程二：AI 热点采集 → AI-Hotspots

### 触发条件
- 用户语义包含：“采集AI热点”、“更新AI热点库”、“合入AI热点”。

### 操作步骤
1. 执行 `D:\my_knowledgebase\ai-hotspots\fetch_aihot.py`。
2. 验证输出：`D:\my_knowledgebase\ai-hotspots\hotspots\AI热点-日期.md`。
3. 更新 `index.md` 的 `🔥 AI 行业热点库` 段落。
4. 提示用户：“✅ AI 热点已更新。”

---

## 🚨 异常处理

### 场景 A：Skill 调用失败 (FFmpeg 错误)
- **现象**：`FileNotFoundError: ffmpeg`。
- **处理**：
  1. 提示用户：“⚠️ 缺少 FFmpeg，正在尝试自动修复...”
  2. 搜索 `imageio-ffmpeg` 的二进制路径。
  3. 将 `ffmpeg.exe` 路径写入 `config.py` 或添加到系统 PATH。

### 场景 B：链接失效
- **现象**：下载失败，返回 403 或 404。
- **处理**：提示用户：“⚠️ 抖音链接已失效，请重新生成分享链接。”

### 场景 C：转录质量极差
- **现象**：修正后依然大量乱码。
- **处理**：提示用户：“⚠️ 语音识别质量较低，建议手动校对或提供视频字幕文件。”
