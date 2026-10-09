---
title: 帮你操作windows的开源项目
tags: [MCP, Windows-MCP, Windows自动化, 桌面自动化, 可访问性接口, AI Agent, 开源项目]
source: https://www.douyin.com/video/7693757870375319142
date: 2026-10-09
author: 企鹅加德
related: [[MOC-Agent]], [[抖音-让Codex干活飞起-小韦用AI]]
---

# 帮你操作windows的开源项目

## 视频摘要

本条视频推荐了一个可以直接帮你操作 Windows 的开源 [[MCP]]，它已在 GitHub 拿下 7.7K Star。视频主打它「不截图、不靠视觉模型」，而是直接读系统自带的可访问性接口，因此每个按钮和输入框都能被精准定位；开应用、管窗口、读写文件、执行命令都已支持，Win7 到 Win11 全覆盖。一条命令即可接上任意大模型，官方称动作间隔 0.2~0.5 秒，用起来几乎无感。

## 核心观点

### 观点一：把「操作 Windows」做成 MCP，而不是再写一套自动化脚本

视频的核心卖点是形态：这是一个 [[MCP]]，**一条命令就能接上任意大模型**，把「操作电脑」这件事直接交给 [[Agent]] 完成。相比自己维护一套自动化脚本，MCP 形态的能力可以直接挂到已有的大模型/Agent 工作流上，复用现成的模型与提示体系。

> ✅ 经在线查证，项目为 **[CursorTouch/Windows-MCP](https://github.com/CursorTouch/Windows-MCP)**（MCP Server for Computer Use in Windows，MIT 协议）。视频本身没有点名，此处为查证补充，依据见下方「项目确认（在线查证）」。

### 观点二：不截图、不靠视觉模型，走系统自带的可访问性接口

它**不截图**，也**不依赖视觉模型**识别界面，而是直接读系统自带的可访问性接口（对应 Windows 的 UI 自动化 / 无障碍树）。这样每个按钮、输入框的位置都能被精准定位，天然避开了视觉方案在分辨率缩放、主题切换、窗口遮挡下的不稳定。

> 这与 [[Computer Use]] 类「看屏幕、点鼠标」的路线形成对照：一条走**界面结构**，一条走**像素**。
>
> ⚠️ 查证补充：Windows-MCP 其实**保留**了 `Screenshot` / `Snapshot` 工具（`Snapshot` 还支持 `use_vision=True`）。所以准确表述是「**默认走可访问性树、视觉可选**」，视频说的「不截图」是简化说法。

### 观点三：覆盖面与响应速度是它的说服力

能力面覆盖「开应用、管窗口、读写文件、执行命令」，兼容 **Win7 到 Win11**；官方称动作间隔 **0.2~0.5 秒**，用起来几乎无感。落点很直接——「电脑上那些重复劳动终于可以正式交出去了」。

## 项目确认（在线查证）

视频只说「GitHub 7.7K Star 的开源项目」，没有点名。按「操作 Windows 的 MCP + 不靠视觉模型 + 可访问性接口 + Win7~Win11 + 动作间隔 0.2~0.5 秒」检索，唯一精确命中的是 **Windows-MCP**：

| 视频描述 | [Windows-MCP](https://github.com/CursorTouch/Windows-MCP) 官方文档 | 判定 |
|---------|------------------------------------------------------------------|------|
| 可以直接帮你操作 Windows 的 MCP | 「MCP Server for Computer Use in Windows」，MCP server 桥接 LLM 与 Windows | ✅ 命中 |
| 不截图、不靠视觉模型 | 「Use Any LLM (Vision Optional)」——*doesn't rely on any traditional computer vision techniques or specific fine-tuned models* | ✅ 命中（逐字对应） |
| 直接读系统自带的可访问性接口 | 基于 Windows **UI Automation**（a11y tree），依赖 `Python-UIAutomation-for-Windows` | ✅ 命中 |
| 开应用、管窗口、读写文件、执行命令 | 工具集含 `App`（启动/移动/切换窗口）、`FileSystem`、`PowerShell`、`Process`、`Registry` 等 | ✅ 命中 |
| Win7 到 Win11 全支持 | 仓库徽章 `platform: Windows 7–11`，文档列 Windows 7 / 8 / 8.1 / 10 / 11 | ✅ 命中 |
| 一条命令接上任意大模型 | `uvx windows-mcp serve` / `claude mcp add … uvx windows-mcp serve`；支持 Claude Desktop、Codex CLI、Gemini CLI、Qwen Code 等 | ✅ 命中 |
| 官方动作间隔 0.2~0.5 秒 | 「Typical latency between actions … ranges from **0.2 to 0.5 secs**」 | ✅ **逐字命中** |

- **Star 数**：视频称 7.7K。第三方快照 [ecosyste.ms](https://awesome.ecosyste.ms/projects/github.com%2Fcursortouch%2Fwindows-mcp)（同步于 2026-08-27）记录 **6,836**，量级一致；GitHub API 本次被限流，未取到 2026-10-09 的实时数值。
- **一处偏差（需注意）**：视频说「不截图」，但 Windows-MCP **保留** `Screenshot` / `Snapshot` 工具，且 `Snapshot` 支持 `use_vision=True`。准确说法是**默认走可访问性树、视觉可选（Vision Optional）**，而不是「完全没有截图能力」。
- 主要来源：[GitHub CursorTouch/Windows-MCP](https://github.com/CursorTouch/Windows-MCP)、[PyPI windows-mcp](https://pypi.org/project/windows-mcp/)、[ecosyste.ms 快照](https://awesome.ecosyste.ms/projects/github.com%2Fcursortouch%2Fwindows-mcp)

## 笔记

- **项目**：[CursorTouch/Windows-MCP](https://github.com/CursorTouch/Windows-MCP)（MIT，Python 3.13+，`uvx windows-mcp serve`）
- **形态**：开源 [[MCP]]，一条命令接入任意大模型
- **热度**：视频称 GitHub 7.7K Star（2026-08-27 快照为 6,836）
- **技术路线**：默认走 Windows UI Automation 可访问性树，精准定位按钮/输入框；视觉可选，不依赖视觉模型
- **能力面**：开应用（`App`）、管窗口、读写文件（`FileSystem`）、执行命令（`PowerShell`）、进程/注册表/剪贴板等
- **兼容性**：Win7 ~ Win11
- **性能**：官方称动作间隔 0.2~0.5 秒，使用几乎无感
- **定位**：把电脑上的重复劳动交给 [[Agent]]
- **风险提示**：官方 SECURITY.md 明确「operates with full system access and can perform irreversible operations」，接 `PowerShell`/`Registry` 前应评估权限边界
- **其他路线对照**：[[EgoLight]]（浏览器自动化底座）、[[Computer Use]]（看屏幕的像素路线）

## 标签

#MCP #Windows-MCP #Windows自动化 #桌面自动化 #可访问性接口 #AIAgent #开源项目

## 原始转录（Whisper，已修正）

> 可以直接帮你操作 Windows 的 MCP 被直接开源了。今天要说的项目是它在 GitHub 已经拿下了 7.7K 的 Star，不截图、不靠视觉模型，直接读系统自带的可访问性接口，每个按钮和输入框的位置都能精准定位；开应用、管窗口、读写文件、执行命令全都接了下来，Win7 到 Win11 全支持。一条命令接上任意大模型，官方说动作间隔 0.2 到 0.5 秒，用起来几乎无感。电脑上那些重复劳动终于可以正式交出去了。

> **修正说明**：原脚本 base 模型输出为「…不结图不靠视觉模型直接独系统自带的可坊运行处…」，另用 small 模型复识别后做人工修正：`可访的新处` → 可访问性接口、`温7到温11` → Win7 到 Win11、`大模式` → 大模型、`全都截了下来` → 全都接了下来、`几度无感` → 几乎无感。仅修正识别错误，未增删视频信息。

## 备注

- 来源链接：https://www.douyin.com/video/7693757870375319142
- 采集时间：2026-10-09
- 内容来源：抖音「Ai」收藏夹**实时第一条**（作者 @企鹅加德）
- 视频时长：28.3 秒
- 转录链路：`douyin-to-obsidian`（下载 + Whisper）→ `text_corrections.json` → small 模型复识别 + 人工修正（经用户确认）
- 项目查证：2026-10-09 在线检索确认视频所指为 [CursorTouch/Windows-MCP](https://github.com/CursorTouch/Windows-MCP)；依据为「Vision Optional + UI Automation + Windows 7–11 + 0.2~0.5 秒动作间隔」四项逐条对应，其中动作间隔为官方原文逐字命中
- 查证遗留：Star 数 7.7K 仅来自视频口述；2026-08-27 的第三方快照为 6,836，GitHub API 当日限流未能取实时值
- 修订记录：
  - 2026-10-09：初始创建（含「项目名待确认」）
  - 2026-10-09：在线查证补充项目名 Windows-MCP、GitHub 依据、Star 数快照与「不截图」表述的偏差说明
