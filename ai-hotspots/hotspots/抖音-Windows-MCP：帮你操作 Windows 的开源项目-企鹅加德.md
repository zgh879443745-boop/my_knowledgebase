---
title: Windows-MCP：帮你操作 Windows 的开源项目
tags: [MCP, Windows自动化, Computer Use, UI Automation, Agent]
source: https://www.douyin.com/video/7693757870375319142
date: 2026-12-23
author: 企鹅加德
related: [[抖音-帮你操作windows的开源项目-企鹅加德]], [[MOC-Agent]]
---

# Windows-MCP：帮你操作 Windows 的开源项目

## 视频摘要

视频介绍一个 Windows 平台的 MCP 开源项目：不依赖截图或视觉模型，直接读取 Windows 可访问性树来定位控件，并执行打开应用、操作窗口、读写文件和运行命令等动作。

## 核心观点

### 观点一：通过可访问性树操作 Windows

项目直接读取系统控件和可访问性树，定位按钮、输入框和窗口，减少对截图视觉模型的依赖。

### 观点二：覆盖常见电脑操作

视频演示的能力包括打开应用、操作窗口、读写文件和执行命令，可作为 [[Agent]] 的本地电脑执行层。

### 观点三：速度和权限需要实测

视频提到 Windows 7–11 支持和较短动作间隔；实际部署仍应检查系统版本、权限边界和工具是否真的按本地策略运行。

## 笔记

- 这是把 MCP 与 Windows UI Automation 结合的 Computer Use 路线。
- 默认不依赖视觉模型不等于完全不具备截图能力，使用时应以项目文档和实际工具列表为准。
- 给 Agent 接入本机命令和文件权限前，应设置明确的授权边界。

## 标签

#MCP #Windows自动化 #Computer Use #UI Automation #Agent

## 原始转录（Whisper，已修正）

可以直接帮你操作 Windows 的 MCP 被直接开源了今天要說的項目是它在GitHub已經拿下了7.7K的Star不截图、不靠视觉模型直接讀系統自帶的可访问性树每個按鈕和輸入框的位置都能精準定位開應用管窗口讀寫文件 執行命令全都接了下来Windows 7 到 Windows 11全支持一條命令接上任意大模型官方動作間隔0.2到0.5秒動起來激動無感電腦上那些重複勞動終於可以正式交出去了

## 备注

- 来源链接：https://www.douyin.com/video/7693757870375319142
- 采集时间：2026-12-23

