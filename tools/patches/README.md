# tools/patches — 本地补丁存档

## 这是什么

`tools/douyin-favorites-to-knowledge` 原先是以「借来的独立 Git 仓库」形式（gitlink）引入本知识库的第三方项目
（上游：<https://github.com/tars1230/douyin-favorites-to-knowledge>，版本 1.2.0）。

它带着 **351 行未提交的本地改动**，而这些改动正是抖音视频下载链路能跑通的前提。

2026-10-09 已按决策把它**改为知识库自带的普通文件夹（vendoring）**：本地改动随之纳入知识库版本控制，
不再有「被 `git checkout` / `git submodule update` 悄悄冲掉」的风险。本目录保留补丁存档，用于：

- 追溯「我们相对上游改了什么」；
- 需要把改动搬回上游、或重建该工具时重放补丁。

## 文件

| 文件 | 说明 |
|---|---|
| `douyin-favorites-to-knowledge-local.patch` | 相对上游基线 `2b19f49` 的完整本地叠加层（`git diff` 格式，21,080 字节，3 个文件） |

## 上游基线

| 项 | 值 |
|---|---|
| 仓库 | <https://github.com/tars1230/douyin-favorites-to-knowledge> |
| 版本 | 1.2.0（`pyproject.toml`） |
| 基线提交 | `2b19f49c21f8e75485cbbd81bc97c1ca40defb6c`（"Simplify onboarding to setup and sync"） |
| 原 `.git` 备份 | `.vendor-backup/douyin-favorites-to-knowledge.git`（父仓库 `.gitignore` 已忽略，仅本机保留） |

## 补丁内容（`git diff --numstat` 实测）

| 文件 | 行数 | 说明 |
|---|---|---|
| `src/douyin_favorites_knowledge/browser_collector.py` | +351 / −9 | 新增 9 个定义（见下） |
| `src/douyin_favorites_knowledge/workflow.py` | +1 / −1 | `open("rb")` → `open("r+b")`，修复 Windows 下对只读句柄调用 `os.fsync()` 失败 |
| `.gitignore` | +3 / −0 | 新增 `state/` 忽略规则：调试遗留的浏览器 profile（含抖音登录 Cookie） |

`browser_collector.py` 新增的 9 个定义：

- `persistent_cookie_path()`、`_saved_playwright_cookies()`、`export_cookies()`
- `_open_visible_system_browser()`、`_close_external_browser()`
- `fetch_video_detail()`（异步实现 + 同步包装）
- `login_and_export_cookie_file()`、`login_and_persist_cookie_file()`

> 说明：上游仓库里 `README.md` 与 `skill/SKILL.md` 曾显示为「已修改」，但 `git diff --ignore-cr-at-eol`
> 为 0 行差异——纯粹是 CRLF/LF 换行噪音，**没有内容改动**，因此不在补丁内。

## ✅ 可重放性验证（2026-10-09 实测）

把补丁应用到从基线 `2b19f49` 取出的三个文件（在**仓库之外**的目录执行，避免父仓库 `core.autocrlf=true` 干扰），
结果与当前 `tools/douyin-favorites-to-knowledge/` 中的文件**逐字节一致**：

| 文件 | 应用补丁后字节数 | 与仓库现状 |
|---|---|---|
| `.gitignore` | 201 | 一致 |
| `src/.../browser_collector.py` | 27,281 | 一致 |
| `src/.../workflow.py` | 13,615 | 一致 |

`git apply` 退出码 0。即：**本补丁可从上游基线精确重现当前状态。**

## ⚠️ 为什么这 351 行不能丢

`tools/douyin-to-obsidian/douyin_downloader.py` 直接依赖补丁新增的函数：

```python
from douyin_favorites_knowledge.browser_collector import persistent_cookie_path
from douyin_favorites_knowledge.browser_collector import fetch_video_detail
from douyin_favorites_knowledge.browser_collector import login_and_persist_cookie_file
```

`py -3.10` 通过 **editable 安装**解析该包
（`__editable__.douyin_favorites_to_knowledge-1.2.0.pth` → `tools/douyin-favorites-to-knowledge/src`）。

**结论：若该目录被还原成上游版本，抖音视频解析（下载 + 转录的第一步）会立刻失效。**

## 重放方式

```powershell
# 在一个干净的上游 clone 里重放本地改动
git apply --3way tools/patches/douyin-favorites-to-knowledge-local.patch
```

## 变更记录

- 2026-10-09：建立存档；同日将该工具目录由 gitlink 改为知识库自带文件，并删除 `state/` 凭据目录。
  当时 `git status` 记录：`M .gitignore`、`M README.md`、`M skill/SKILL.md`、
  `M src/douyin_favorites_knowledge/browser_collector.py`、`M src/douyin_favorites_knowledge/workflow.py`、`?? state/`。
