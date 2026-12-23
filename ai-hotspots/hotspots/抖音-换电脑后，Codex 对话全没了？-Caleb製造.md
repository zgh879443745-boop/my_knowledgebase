---
title: 换电脑后，Codex 对话全没了？
tags: [Codex, Codex Rehome, 换机迁移, Skills, AI工作流]
source: https://www.douyin.com/video/7662591310146145570
date: 2026-12-23
author: Caleb製造
related: [[MOC-Codex]], [[抖音-如何在不同 Agent 之间交接工作流？-云八云]]
---

# 换电脑后，Codex 对话全没了？

## 视频摘要

Codex 的项目、对话和 Skill 分散在不同目录，跨 Windows 与 Mac 换机时容易遗漏。视频将已验证的迁移步骤整理成 Codex Rehome Skill，由旧电脑检查并打包内容，再由新电脑按规则恢复和校验，以便继续原有工作流。

## 核心观点

### 观点一：换机迁移需要清单化

项目文件、对话记录、Skill 和系统路径并不在同一个位置，临时让 Codex 现找现改容易漏项。Codex Rehome 把旧电脑需要查找、新电脑需要放置以及最终检查项固化为规则。

### 观点二：用压缩包完成跨平台交接

旧电脑上的 Codex 按 Skill 检查并生成压缩包，再把压缩包传到新电脑，由新电脑上的 Codex 按 Skill 继续处理。重启 Codex 后，从新电脑的项目文件夹重新打开即可继续工作。

## 笔记

- 适用 Windows ↔ Mac、同系统换机以及重装前后迁移。
- 迁移流程应同时覆盖项目、对话、Skill、路径映射和最终校验。
- Skill 的价值在于把一次跑通的换机经验固化为可重复流程。
- 跨设备传输压缩包时要注意其中可能包含会话记录、配置和敏感凭据。

## 标签

#Codex #CodexRehome #换机迁移 #Skills #工作流可移植性

## 原始转录（Whisper，已修正）

我把工作机从 Windows 换到 Mac，想把 Codex 的项目、对话和 Skill 都一起带过去。我让两台 Codex 一起研究如何实现，结果还是有所遗漏，因为这些东西不在相同的文件夹内，两个系统的路径也都不一样。如果想让 Codex 现找现改，就总会有地方照顾不到。

所以我现在把已经跑通的步骤整理成了一个 Skill，叫 Codex Rehome。告诉 Codex 应该在旧电脑上找什么、新电脑放在哪、最后要检查什么。用的时候把这个 Skill 交给旧电脑上的 Codex 就行，它会按照规则检查换机内容、生成一个压缩包，然后再把压缩包传到新电脑，让那边的 Codex 照着 Skill 继续处理。弄完以后重启 Codex，从新电脑的项目文件夹重新打开，就可以接着干活了。

Windows 换 Mac、Mac 换 Windows、同系统换机，甚至重装前后，我都有跑过。如果有需要的话，可以在 GitHub 上搜索 Codex Rehome。

## 备注

- 来源链接：https://www.douyin.com/video/7662591310146145570
- 采集时间：2026-12-23
