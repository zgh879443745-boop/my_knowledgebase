---
name: get-ai-video-link
description: 从抖音收藏夹「Ai」提取视频链接，生成结构化文档。首次运行时创建 JSON + Markdown 双格式文档；后续运行时增量更新，仅追加新视频，自动去重防重。所有链接格式为 https://www.douyin.com/video/{aweme_id}，可直接喂给 douyin-to-obsidian skill 做后续解析。
---

# get-ai-video-link — 抖音 Ai 收藏夹链接采集

## 用途

自动从抖音已登录账号的收藏夹「Ai」中提取视频链接，输出 JSON + Markdown 双格式结构化文档。支持增量更新：已有文档不会丢失数据，只追加新增视频。

## 前置条件

- Python 3.10+ 且已安装 venv（见安装步骤）
- 已通过 `python browser_login.py login` 登录抖音
- **受限环境附加项**（目录不可写、沙箱、CI 等）：
  - `TEMP` / `TMP` 指向可写目录（否则 Playwright 会 `EPERM mkdtemp`）
  - `DOUYIN_PROFILE_DIR` 指向可写且可读的浏览器 profile 目录（默认在 `%LOCALAPPDATA%`，此类环境常读写受限）
  - 示例：
    ```powershell
    $env:TEMP = "D:\my_knowledgebase\.tmp"; $env:TMP = $env:TEMP
    $env:DOUYIN_PROFILE_DIR = "D:\my_knowledgebase\.tmp\douyin-profile"
    ```

## 执行命令

```powershell
# 进入项目目录
cd D:\my_knowledgebase\tools\get-ai-video-link

# 激活 venv
.venv\Scripts\activate

# 默认采集 100 条
python collect_ai_links.py

# 指定数量
python collect_ai_links.py --max 200

# 登录管理
python browser_login.py login    # 登录
python browser_login.py status   # 状态检查
python browser_login.py logout   # 登出
```

### ⚡ 首选入口：next.cmd（取「第一条未入库视频」）

```powershell
D:\my_knowledgebase\tools\get-ai-video-link\next.cmd
```

- 实时拉取收藏夹（不走缓存），对账已入库笔记并跳过重复，输出 `__NEXT__` JSON（`index/aweme_id/title/author/url`）。
- 内置：`TEMP/TMP` 环境预置、`DOUYIN_PROFILE_DIR` 复用、API 重试 3 次、多页扫描（默认最多 200 条）。
- `--json` 只输出 JSON；`--show-top N` 调展示条数。
- 返回 `no_unprocessed` → 扫描范围内全部已入库，如实告诉用户。

## 运行流程

1. **检查登录态**：未登录则报错，提示先运行 login
2. **加载已有数据**：读取 `douyin-ai-favorites-links.json`，构建 `aweme_id → item` 映射
3. **调用抖音 API**：使用 Playwright 复用登录 session，调用 `collects/video/list` API（`collects_id=7610341807192299291`）分页采集
4. **去重合并**：按 `aweme_id` 去重，新视频追加到已有列表末尾
5. **写入双格式文档**：
   - `D:\my_knowledgebase\personal\notes\douyin-ai-favorites-links.json` — 结构化数据
   - `D:\my_knowledgebase\personal\notes\douyin-ai-favorites.md` — 可读文档

## 输出文件

| 文件 | 路径 | 说明 |
|------|------|------|
| JSON | `D:\my_knowledgebase\personal\notes\douyin-ai-favorites-links.json` | `[{index, aweme_id, title, author, url}]` |
| MD | `D:\my_knowledgebase\personal\notes\douyin-ai-favorites.md` | 带元数据、链接列表、统计信息 |

## Agent 使用指引

当用户要求“更新 Ai 收藏夹链接”或“刷新抖音收藏”，或要求取收藏夹某条视频时：

1. 执行上述命令
2. 解析终端输出的 `__RESULT__` JSON 块，获取 `{total, new, json, md}`
3. 向用户报告：总数 X 条，本次新增 Y 条
4. 如 `new > 0`，提示用户可以运行 `douyin-to-obsidian` 解析新增链接

### 硬性约束

- **禁止用本地清单降级**：`douyin-ai-favorites-links.json` / `douyin-ai-favorites.md` 只是本地缓存清单。取不到线上数据时（未登录、API 非 0、浏览器起不来），必须中断并如实报告，**不得**拿清单里的历史链接充当“当前收藏夹内容”。
- **“第一条”要取实时顺序**：见上方「顺序语义」，`index: 1` 不是收藏夹第一条。
- **受限环境先铺路**：若当前环境子进程写不了 `%TEMP%` / 用户目录，先设 `TEMP`、`TMP` 到工作区内，并把 profile 复制进工作区后用 `DOUYIN_PROFILE_DIR` 指定，再执行采集。

### 登录会话连续性（新增强制规则）

- 如果用户已经在抖音页面登录，采集脚本必须复用当前浏览器进程和同一个 profile，不能为了调用采集或转录再次启动一个新的 profile。
- 本 Skill 的 profile 可能与 `douyin-favorites-to-knowledge`、`douyin-to-obsidian` 的 profile 不同。跨 Skill 衔接前，必须统一 `DOUYIN_PROFILE_DIR`/对应 profile，或连接当前已登录浏览器的页面上下文。
- 新窗口显示登录页不等于登录失效。先检查当前已登录窗口；如果 profile 被占用或出现 `ProcessSingleton`/Lock file 错误，优先连接现有浏览器的 CDP 会话（例如 9229），不得复制 profile 后要求用户再次扫码。
- 只有当前已登录页面明确显示未登录时，才执行 `browser_login.py login`；不要因子进程读不到 Cookie 就直接要求用户重复登录。
- 仍须遵守“禁止缓存降级”规则：浏览器会话恢复失败时必须中断，不能从 JSON/Markdown 历史清单补取链接。

## 去重与防重机制

- 去重键：`aweme_id`（抖音视频唯一标识）
- 已有文档不会被覆盖，新数据只追加
- 每个 `aweme_id` 对应唯一 URL：`https://www.douyin.com/video/{aweme_id}`
- JSON 文件作为唯一真实数据源（Single Source of Truth），Markdown 由 JSON 派生

### ⚠️ 顺序语义（易踩坑）

抖音 `collects/video/list` 返回的是**收藏夹当前顺序**（最新收藏在前），但本脚本采用**增量合并**：新视频只追加到本地列表**末尾**。因此：

- **JSON 里的 `index: 1` ≠ 收藏夹当前第一条**。它只是本地文档最早入库的那条。
- 用户说“收藏夹第一个/最新一条视频”时，必须取**本次实时 API 返回的第 1 条**，不能直接读 JSON 的 `index: 1`。
- 需要“干净按线上顺序”的快照时：先把 `douyin-ai-favorites-links.json` 移开（备份），再运行采集，脚本会按线上顺序重建；用完自行决定保留还是还原备份。
- 同一条视频的 `index` 会随合并重新编号，不要把 `index` 当作稳定标识，稳定标识只有 `aweme_id`。
- **推荐直接跑 `next.cmd`**：按实时顺序自动跳过已入库，返回「第一条未入库视频」；无需手工备份/重建缓存清单。

## 故障处理

| 问题 | 处理 |
|------|------|
| 登录过期 | 先运行 `python browser_login.py login` |
| Playwright 未安装 | 安装 `pip install playwright && playwright install chromium` |
| API 状态码非 0 | 检查 `collects_id` 是否变化（抖音可能更换 ID） |
| 无新增 | 正常，报告 `new=0` |
| **受限环境（沙箱/权限）下浏览器起不来** | 子进程可能写不了工作区外的路径，报 `EPERM mkdtemp`、Chrome `Lock file can not be created`、`ProcessSingleton` 失败等。做法：① 把 `TEMP`/`TMP` 指向工作区内目录；② 把 profile 复制到工作区内，并用 `DOUYIN_PROFILE_DIR` 指向它（`browser_login.py` 与采集脚本都会读取该变量）。 |
| **`status` 报 `login_required` 但手机端明明已登录** | 可能是**假阴性**：profile 在工作区外、当前环境读不到 Cookie 时，`ctx.cookies()` 会返回 0，于是被判为未登录。先确认 profile 可读（`DOUYIN_PROFILE_DIR` 指向工作区内副本），再下“真的掉线”的结论；也可用浏览器打开 `douyin.com` 看页面是否显示「未登录」复核。 |
| **已登录窗口正常，但新窗口要求重新扫码** | 这是 profile/浏览器进程不连续，不要再次扫码；复用原窗口和原 profile，必要时连接当前浏览器的 CDP 会话。 |
| **Cookie 文件显示已登录，但详情解析仍报 Fresh cookies** | Cookie 文件不是完整浏览器会话。优先在当前已登录页面请求 `aweme/detail` 获取实时详情，不要立即切换到新窗口或使用历史链接。 |
| `Execution context was destroyed` | 登录成功后页面会跳转，接口校验可能撞上导航。`browser_login.py` 已对 `fetch_test()` 做 3 次重试；若仍出现，稍等几秒重跑 `status`，不要据此判定登录失败。 |
| 报错只说“未找到可用浏览器” | 已改为输出每个通道（chrome / msedge / 内置 chromium）的真实异常，按提示定位：多为 profile 不可写、浏览器未安装或 profile 被占用。 |

## 与 douyin-to-obsidian 的衔接

采集完成后，JSON 文件中的每条记录含 `url` 字段，可直接传入：

```powershell
# 知识库合入流程（推荐）：只取转录，不落盘，正式笔记按知识库模板写入
py -3.10 D:\my_knowledgebase\tools\douyin-to-obsidian\douyin_to_obsidian.py --link "https://www.douyin.com/video/7665634161000009014" --target personal --no-save --author "作者名"

# 需要脚本自带的极简原始稿时才省略 --no-save
py -3.10 D:\my_knowledgebase\tools\douyin-to-obsidian\douyin_to_obsidian.py --link "https://www.douyin.com/video/7665634161000009014" --target personal
```

批量处理时遍历 JSON 的 `url` 字段即可；结束时脚本会打印 `__RESULT__` JSON（含 `transcript`），便于直接取用。
