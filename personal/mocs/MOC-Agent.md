---
title: MOC-Agent
tags: [MOC, Agent, AI]
date: 2026-07-29
---

# 🤖 Agent（智能体）— 主题索引

> 地图总览：所有与 AI Agent 相关的笔记入口。

## 📂 已入库笔记

| 笔记 | 关联主题 |
|------|---------|
| [[抖音-让Codex干活飞起-小韦用AI]] | Codex 插件生态，Agent 工具链 |
| [[抖音-AI不是变笨了，是你装的工具太吵 AI Agent Skills 怎么管理？当工具说明、触发条件和插件越来越多，AI 可能更容易选错，而不是变得更聪明。 #AI工具 #AIAgent #codex #Skills #Github-未知作者]] | Agent Skills 管理策略 |
| [[抖音-Pi Agent：比 Codex 更适合普通人的AI工具 #PiAgent#AI新星计划#抖音前沿科技首发计划#vibecoding大赏 #ClaudeCode-未知作者]] | 日常任务型 Agent vs 编码型 Agent |
| [[抖音-一个Skill让Agent自动操作浏览器，告别重复枯燥任务 #AI #科技 #计算机 #编程 #Agent-未知作者]] | EgoLight，浏览器自动化 Agent |
| [[抖音-Agent 接 SaaS 别直接塞密钥 Agent 想进邮箱、文档、数据表和代码仓库，真正危险的是凭证边界。OpenConnector 官方描述是开源认证...-未知作者]] | Agent 凭证安全，OpenConnector |
| [[抖音-LLM Wiki 和 GBrain 真正的差别-Frank的Agent实验室]] | Agent 长期记忆，知识操作系统 |
| [[抖音-帮你操作windows的开源项目-企鹅加德]] | Windows-MCP：MCP 操作 Windows，UI Automation 路线（视觉可选） |
| [[抖音-如何用AI赚企业的钱？开源项目拆解Agnes Harness-数字游牧人Samuel]] | 企业级 Agent 运行时、插件化交付与审计 |
| [[抖音-企业做 AI 落地，应该用哪个 Harness？-第四种黑猩猩]] | Agnes Harness 企业落地：四层架构、RSI/System 1、分层插件与安全合规 |
| [[抖音-如何在不同 Agent 之间交接工作流？-云八云]] | Agent 工作流迁移、Skills/MCP 解耦与项目可移植性 |
| [[抖音-Vibe知识大赏：Super-agent 是什么？-小白debug]] | Router/Walker、事件驱动与 Super Agent 架构 |
| [[抖音-动手前，先让AI拷问你：grill-me-智行olo]] | Agent 编程前置澄清、测试、审查与复盘 |
| [[抖音-让多个 Agent 共用同一份记忆-可事可乐]] | 跨 Agent 共享记忆与上下文连续性 |
| [[抖音-一周12万Star：高风险开源项目-赛博自由老爹]] | Agent 软件分析能力与逆向安全边界 |
| [[抖音-Windows-MCP：帮你操作 Windows 的开源项目-企鹅加德]] | Windows MCP、可访问性树与电脑自动化 |
| [[抖音-AI 开发微信小程序技巧：选择合适的 Skill-刘多鱼]] | 小程序开发环境与 Skill 选择 |
| [[抖音-Agent 长任务上下文怎么压缩-小哲讲面经]] | 上下文压缩、状态管理与回滚 |
| [[抖音-dsh-synapse：DeepSeek Harness 对话地图-良面Lab]] | 非线性对话、分支与可视化工作台 |
| [[抖音-DeepSeek Harness 控制米家智能-BeataCare]] | 插件化智能家居控制 |
| [[抖音-DeepSeek Harness 插件怎么选？6 个推荐-林阿福]] | 插件生态与工具组合 |
| [[抖音-AI Agent 开发岗需要达到什么程度-27小赵学AI]] | AI Agent 求职学习路径与项目实践 |
| [[抖音-把 AI 工作台部署成公网网站-老陈是小登]] | 服务器部署、域名与安全凭据 |
| [[抖音-微信接入Codex，手机也能操控Ai干活了。-极深网络]] | CodexBridge、微信远程控制与移动 Agent |
| [[抖音-Matt Pocock 新 Skill：Wayfinder-Fancy]] | 大型项目决策地图与规划流程 |
| [[抖音-Codex 自带一套长期记忆系统 Memories-李云放而已]] | Codex Memories、长期记忆与按需召回 |
| [[抖音-字节二面：Agent长期记忆怎么设计-小哲讲面经]] | Agent 用户状态、生命周期与可观测性 |
| [[抖音-换电脑后，Codex 对话全没了？-Caleb製造]] | Codex Rehome 与跨平台工作流迁移 |

## 🔗 关联概念

- [[Skill]] — Agent 的能力插件
- [[Codex]] — 编码型 Agent 代表
- [[PiAgent]] — 日常任务型 Agent 代表
- [[EgoLight]] — 浏览器自动化 Agent 底座
- [[OpenConnector]] — Agent-SaaS 认证网关
- [[LLM Wiki]] / [[GBrain]] — Agent 知识层架构

## 📝 关键问题

- Agent 工具太多时如何管理？（→ [[抖音-AI不是变笨了，是你装的工具太吵 AI Agent Skills 怎么管理？当工具说明、触发条件和插件越来越多，AI 可能更容易选错，而不是变得更聪明。 #AI工具 #AIAgent #codex #Skills #Github-未知作者]]）
- Agent 接第三方服务如何保障安全？（→ [[抖音-Agent 接 SaaS 别直接塞密钥 Agent 想进邮箱、文档、数据表和代码仓库，真正危险的是凭证边界。OpenConnector 官方描述是开源认证...-未知作者]]）
- 编码 Agent vs 任务 Agent 怎么选？（→ [[抖音-Pi Agent：比 Codex 更适合普通人的AI工具 #PiAgent#AI新星计划#抖音前沿科技首发计划#vibecoding大赏 #ClaudeCode-未知作者]]）
