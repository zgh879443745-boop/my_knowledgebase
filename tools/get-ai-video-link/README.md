# get-ai-video-link

从抖音已登录账号的收藏夹「Ai」中自动提取视频链接，生成 JSON + Markdown 双格式文档。首次运行创建文档，后续运行增量更新，自动去重防重。

## 功能

- 🔗 自动采集抖音收藏夹「Ai」中的视频链接
- 📄 输出 JSON + Markdown 双格式文档
- 🔄 增量更新：已有文档不会被覆盖，仅追加新视频
- 🛑 按 aweme_id 全局去重防重
- 🔐 内置浏览器登录模块，无需外部依赖

## 文件结构

```
get-ai-video-link/
├── SKILL.md                    # 技能定义文件
├── collect_ai_links.py         # 主脚本 - 链接采集
├── browser_login.py            # 登录模块 - 浏览器登录/状态/登出
├── config.example.py           # 配置示例
├── config.py                   # 用户配置（不提交）
├── requirements.txt            # Python 依赖
└── README.md                   # 本文件
```

## 安装

### 1. 创建 venv 并安装依赖

```powershell
cd D:\my_knowledgebase\tools\get-ai-video-link
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
```

### 2. 配置

复制 `config.example.py` 为 `config.py`，修改以下配置：

```python
COLLECTS_ID = "7610341807192299291"  # 抖音收藏夹 Ai 的 ID
OUTPUT_DIR = Path("D:/my_knowledgebase/personal/notes")  # 输出目录
```

如果已通过 douyin-favorites-to-knowledge 登录过，可复用其 profile：

```python
BROWSER_PROFILE_DIR = Path("C:/Users/你的用户名/AppData/Local/douyin-favorites-to-knowledge/browser-profile")
```

### 3. 登录抖音

```powershell
python browser_login.py login
```

## 使用

### 命令行

```powershell
# 默认采集 100 条
python collect_ai_links.py

# 指定数量
python collect_ai_links.py --max 200

# 先登录再采集
python collect_ai_links.py --login

# 检查登录状态
python browser_login.py status

# 登出
python browser_login.py logout
```

### 输出文件

| 文件 | 路径 | 说明 |
|------|------|------|
| JSON | `D:/my_knowledgebase/personal/notes/douyin-ai-favorites-links.json` | `[{index, aweme_id, title, author, url}]` |
| MD | `D:/my_knowledgebase/personal/notes/douyin-ai-favorites.md` | 带元数据、链接列表、统计信息 |

## 运行流程

1. 检查登录状态，未登录则报错
2. 加载已有 JSON 文档，构建 aweme_id → item 映射
3. 调用抖音 `collects/video/list` API 分页采集
4. 按 aweme_id 去重合并，新视频追加到列表末尾
5. 写入 JSON + Markdown 双格式文档
6. 输出 `__RESULT__` JSON 块：`{total, new, json, md}`

## 去重与防重

- 去重键：`aweme_id`（抖音视频唯一标识）
- JSON 为唯一数据源（Single Source of Truth）
- 已有数据不会被覆盖，新数据仅追加
- 每个 aweme_id 对应 `https://www.douyin.com/video/{aweme_id}`

## 与 douyin-to-obsidian 的衔接

JSON 中每条记录含 `url` 字段，可直接传入下游 skill：

```powershell
py -3.10 D:\my_knowledgebase\tools\douyin-to-obsidian\douyin_to_obsidian.py --link "https://www.douyin.com/video/7665634161000009014" --target personal
```

## 故障排除

| 问题 | 解决方案 |
|------|---------|
| 未登录 | 运行 `python browser_login.py login` |
| Playwright 未安装 | `pip install playwright && playwright install chromium` |
| API 状态码非 0 | 检查 collects_id 是否变化（抖音可能更换 ID） |
| 无新增 | 正常，报告 `new=0` |
| 找不到浏览器 | 安装 Chrome 或 Edge |

## License

MIT
