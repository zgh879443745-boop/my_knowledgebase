---
name: "douyin-to-obsidian"
description: "抖音视频自动转Obsidian笔记。解析链接、下载无水印视频、Whisper本地语音识别、自动修正错字、生成结构化Obsidian笔记。触发：'总结这个抖音视频'、'把视频导入Obsidian'、'处理这个抖音'、发送抖音链接。"
---

# 抖音视频转 Obsidian 笔记

将抖音视频自动转换为结构化的 Obsidian 笔记，包含完整的语音转录和视频信息。

## 功能

- 解析抖音分享链接，获取视频信息和下载地址
- 下载无水印视频
- 使用 Whisper 本地语音识别（中文优化）
- 自动修正常见识别错误
- 生成带 Frontmatter 的 Obsidian 笔记

## 文件结构

```
douyin-to-obsidian/
├── SKILL.md                    # 本文件 - 技能定义
├── douyin_to_obsidian.py       # 主脚本 - 完整工作流
├── douyin_downloader.py        # 下载模块 - 视频解析和下载（内含，无需额外安装）
├── config.example.py           # 配置示例 - 复制为 config.py 后修改
├── text_corrections.json       # 错字修正配置
└── README.md                   # 详细文档
```

> **重要**：`douyin_downloader.py` 已包含在本 skill 目录中，无需额外下载。如果缺少此文件，脚本会给出清晰的错误提示。

## 前置依赖

### Python 包

```bash
pip install requests ffmpeg-python openai-whisper moviepy imageio-ffmpeg
```

### FFmpeg

Whisper 需要 FFmpeg。安装 `imageio-ffmpeg` 后会自动提供：

```python
import imageio_ffmpeg
print(imageio_ffmpeg.get_ffmpeg_exe())
```

### 硅基流动 API Key（可选）

如果使用云端语音识别（而非本地 Whisper），需要设置环境变量：

```bash
set API_KEY=your_siliconflow_api_key
```

## 配置

1. 复制 `config.example.py` 为 `config.py`
2. 修改以下配置项：

```python
OBSIDIAN_PATH = Path("你的Obsidian笔记仓库路径")
TEMP_PATH = Path("临时文件目录")
WHISPER_MODEL = "small"  # 可选: tiny, base, small, medium, large
PYTHON_PATH = sys.executable  # Python 解释器路径
```

> 如果不创建 `config.py`，脚本会使用默认值（Obsidian 路径为用户主目录下的 ObsidianVault）。
>
> **模型选择**：中文短视频建议 `small` 起步（默认值）。`base` 明显更容易出同音错字（实测同一段 28 秒视频，`base` 出现「不结图 / 可坊运行处 / Stock」等错误，`small` 基本正确）；`small` 首次运行会下载约 **461MB** 模型到 `~/.cache/whisper/`，CPU 识别也慢一些。临时切换：`--model base`。

## 使用方式

### 方式一：对话触发（推荐）

直接对 AI 助手说：
- "总结这个抖音视频：[链接]"
- "把这个视频导入Obsidian：[链接]"
- "处理这个抖音：[链接]"

### 方式二：命令行

```bash
# 完整处理（下载+识别+落盘）
python douyin_to_obsidian.py --link "抖音分享链接"

# 只取转录、不落盘（推荐给知识库合入流程：正式笔记由知识库模板写入）
python douyin_to_obsidian.py --link "抖音分享链接" --no-save

# 指定作者（写入文件名与 frontmatter，避免出现「未知作者」）
python douyin_to_obsidian.py --link "抖音分享链接" --author "某博主"

# 指定 Whisper 模型（覆盖 config.py）
python douyin_to_obsidian.py --link "抖音分享链接" --model base

# 仅获取视频信息，不处理音频
python douyin_to_obsidian.py --link "抖音分享链接" --no-audio

# 保留临时文件（视频、音频）
python douyin_to_obsidian.py --link "抖音分享链接" --keep-temp
```

> 无论是否落盘，脚本结束都会输出 `__RESULT__` JSON：`{video_id, title, author, transcript, note_path}`，便于 Agent 直接取转录。

### 方式三：单独使用下载模块

```bash
# 获取视频信息
python douyin_downloader.py --link "链接" --action info

# 下载视频
python douyin_downloader.py --link "链接" --action download --output ./videos

# 提取文案（需要 API_KEY）
python douyin_downloader.py --link "链接" --action extract --output ./output
```

## 输出格式

落盘时生成的笔记是**极简原始稿**（用于快速留存转录），**不是**知识库的正式模板：

```markdown
---
title: 视频标题
tags: [抖音, 视频笔记, 2026]
source: 视频链接
date: 2026-05-14
author: 作者名   # 仅在传入 --author 时出现
---

# 视频标题

## 原始内容

（Whisper 转录的完整文本，已自动修正错字）

## 笔记

- 
```

> ⚠️ **与知识库模板的分工**：本脚本的模板不含「视频摘要 / 核心观点 / related 双链 / 具体标签」，标签也只有通用词。知识库合入（流程A）应使用 `--no-save` 只取转录，再按 `AGENTS.md` 的笔记模板由 Agent 写入正式笔记——**不要**让本脚本的原始稿充数，也不要留下它产生的 `-未知作者` 稿造成重复。

## 错字修正

`text_corrections.json` 中配置了常见 Whisper 识别错误及修正，可自行扩展：

```json
{
  "common": {
    "音乐局": "Claude",
    "米游": "米哈游"
  }
}
```

## 故障排除

| 问题 | 解决方案 |
|------|---------|
| `找不到 douyin_downloader.py` | 确保该文件与 `douyin_to_obsidian.py` 在同一目录 |
| Whisper 识别失败 | 检查 FFmpeg 是否安装：`python -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"` |
| 视频下载失败 | 抖音链接可能过期，重新获取分享链接 |
| Obsidian 路径错误 | 检查 `config.py` 中的 `OBSIDIAN_PATH` 是否正确 |
| **转录错字明显偏多** | 换更大的模型：`--model small`（默认）或 `medium`；`base` 仅适合快速预览 |
| **解析报 `Fresh cookies (not necessarily logged in) are needed`** | 抖音详情接口需要有效 Cookie。脚本按「持久化 Cookie → yt-dlp → 打开登录窗口」链路降级，可用环境变量显式指定有效会话：`DOUYIN_PERSISTENT_COOKIE_FILE`（Netscape 格式 Cookie 文件）、`DOUYIN_FAVORITES_PROFILE_DIR`（浏览器 profile 目录）。 |
| **无人值守时突然弹出登录窗口并等待** | Cookie 全部失效时脚本会 `login_and_persist_cookie_file(timeout_seconds=300)` 打开可见窗口等扫码。这不是“登录态被人弄丢”，而是降级弹窗；请先用上面两个环境变量喂入有效会话，或事先登录 `douyin-favorites-to-knowledge`。注意该链路默认用的是 **douyin-favorites-to-knowledge 自己的 profile**，与 `get-ai-video-link` 的 profile 不是同一个。 |
| **用户已登录，但脚本新开窗口后又要求扫码** | 不要重新扫码。先连接当前已登录浏览器并复用同一 profile；不同 Skill 的 profile 必须统一，profile 被占用时优先使用已有浏览器的 CDP 会话。 |
| **Cookie 文件有效但 `yt-dlp` 仍报 Fresh cookies** | Cookie 文件不代表完整会话。若当前浏览器页面已登录，直接在该页面上下文请求 `aweme/detail`，使用本次返回的 `play_addr`，再调用本 Skill 内的 downloader、音频和 Whisper 流程；不得使用缓存地址。 |
| **受限环境（沙箱/权限）下工具失败** | 子进程可能写不了工作区外路径。做法：① `TEMP`/`TMP` 指向工作区内；② profile 与 Cookie 文件都放到工作区内，用上面两个环境变量指向它们。 |
| **出现 `-未知作者` 的稿子** | 未传 `--author` 时的默认命名；知识库合入请用 `--no-save`，避免产生半成品稿 |

### 本地转录质量规则（新增）

- 中文 AI 技术视频默认使用 `small` 或更大模型；`base` 只能用于快速预览。
- 如果视频包含项目名、产品名、英文术语或命令，`base` 转录后必须重点复核专名；出现明显同音错误时，应改用 `small` 重新转录，而不是只依赖少量 `text_corrections.json` 替换。
- 下载/转录过程中如果输出大量进度行，使用 Skill 内部函数时关闭进度显示，避免终端输出阻塞；无论成功或失败，都要清理视频、音频和中间 JSON。
- 临时 Cookie、profile 副本和转录文件不得进入笔记或日志，也不得提交到 Git。

### ASR 后端选择（ASR_BACKEND / DOUYIN_ASR，2026-12-25 A/B 实测）

- 默认：`whisper`（openai-whisper，质量优先）。
- 可选：`faster-whisper`（CPU int8，beam=3 + VAD）或 `auto`（优先 faster-whisper，失败自动回退 openai-whisper）。
- 切换：改 `config.py` 的 `ASR_BACKEND`，或设环境变量 `DOUYIN_ASR=faster-whisper`（优先级更高）。
- 本机（16 逻辑核 CPU、无独显）同一 8.2 分钟音频实测：
  - openai-whisper small：354s
  - faster-whisper small int8（默认 beam5）：551s（更慢）
  - faster-whisper small int8（beam1+VAD）：154s，质量下降（相似度 0.951）
  - faster-whisper small int8（beam3+VAD）：248s（约 1.4×），质量仍下降（AGH→Agent、AGENTS.md→Agnis.md、漏句、作者名乱码）
- 结论：**质量优先默认 whisper**；赶时间才切 faster-whisper 并人工复核。装 faster-whisper 后首次会从 HuggingFace 下载模型（small 约 460MB）。
