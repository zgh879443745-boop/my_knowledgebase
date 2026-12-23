---
title: Matt Pocock 新 Skill：Wayfinder
tags: [Wayfinder, Matt Pocock, Skills, 项目管理, AI编程]
source: https://www.douyin.com/video/7669711858962208326
date: 2026-12-23
author: Fancy
related: [[MOC-Agent]], [[抖音-动手前，先让AI拷问你：grill-me-智行olo]]
---

# Matt Pocock 新 Skill：Wayfinder

## 视频摘要

Wayfinder 面向大到无法在一轮 Agent 会话中完成、且路线仍然模糊的项目。它先通过对话构建决策地图，再把决策落到 GitHub 或 Linear 的任务图中，后续交给 `to-spec`、`to-tickets` 和 `implement` 等流程继续执行。

## 核心观点

### 观点一：编码前先消除“迷雾”

大型需求常常跨越多个会话，直接让 Agent 写代码容易遗漏上下文。Wayfinder 先通过类似 [[Skill]] 的探路过程，把模糊需求拆成需要解决的决策问题。

### 观点二：只规划，不写码

Wayfinder 的核心原则是 “Plans, doesn't do”。它在 GitHub 或 Linear 中生成决策地图，把主事项、子任务、阻塞关系、关联信息和决议串起来，完成后再交给规范、工单和实现阶段。

### 观点三：人负责边界，AI 负责推进

项目负责人以 Tech Lead 身份设定边界，AI 分头进行技术探勘、调研和原型验证。地图清晰后，再按 `to-spec` → `to-tickets` → `implement` → Code Review 的路径收割成果。

## 笔记

- 适用场景：项目大到无法装进单次 Agent 会话，且尚不能直接写成可靠规格。
- 不需要完美 Prompt，含糊的口语也可以作为探路输入。
- 决策地图的产物是可继续推进的决策和任务关系，不是直接交付的代码。
- Wayfinder 与 GitHub、Linear 等 issue tracker 结合，便于多人或多个 Agent 并行推进。

## 标签

#Wayfinder #MattPocock #Skills #项目管理 #决策地图 #AI编程

## 原始转录（Whisper，已修正）

Matt Pocock 最近更新了一个新的 Skill，叫 Wayfinder。你有没有过这种时刻：接到一个超大需求，脑子瞬间乱成一团？小事还好，聊两句、梳理一下就清楚了；可要是这活大到一轮对话装不下，还得跨好几个会话才能理顺，工程里管这个叫“迷雾”。

Wayfinder 是 `grill` 的升级。更准确地说，这是一个项目管理类 [[Skill]]：编码前先探路，而且会在 GitHub、Linear 这些平台上把决策真正落成一张图，而不是空想。第一阶段，叫它帮你构建决策地图。记住一句话：只规划，不写代码（Plans, doesn't do）。你不用准备完美 Prompt，开会怎么聊就怎么跟它说，含糊的口语也没关系。

它摸完你的代码库，就会在 GitHub 或 Linear 上生成一张决策地图。主事项下面挂着子任务，阻塞、关联、决议都能挂在同一张图上，相关信息被串起来，这才是能接着干的项目管理。

第二阶段最爽：多开几个窗口，分头做技术勘探，该聊的聊、该调研的调研、该出原型的出原型。别一天到晚只想着画模型，模型只是一块；工具怎么串、仓库上下文够不够，往往更决定使用体验。这阶段，你才是 Tech Lead，你定边界，AI 打下手。

Clear 之后进入收割：Wayfinder 把地图定住，`to-spec` 写成规范，`to-tickets` 拆成工单，`implement` 挂机写码，最后你端着咖啡做 Code Review。这就是 Wayfinder。大家别硬扛，先把路和决策图找清楚。

## 备注

- 来源链接：https://www.douyin.com/video/7669711858962208326
- 采集时间：2026-12-23
