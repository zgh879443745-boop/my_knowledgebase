# -*- coding: utf-8 -*-
"""get-ai-video-link 配置文件

复制本文件为 config.py 并修改配置。
如果不创建 config.py，脚本将使用默认值。
"""

from pathlib import Path

# ---- 收藏夹配置 ----
# 抖音收藏夹「Ai」的 collects_id
# 如果抖音更新了 ID，可通过浏览器开发者工具截获
COLLECTS_ID = "7610341807192299291"

# ---- 输出路径 ----
# 链接文档输出目录
OUTPUT_DIR = Path("D:/my_knowledgebase/personal/notes")

# ---- 浏览器 profile ----
# 如果之前已通过 douyin-favorites-to-knowledge 登录，
# 可指向其 profile 目录以复用登录态
# BROWSER_PROFILE_DIR = Path("C:/Users/v_qqghzhang/AppData/Local/douyin-favorites-to-knowledge/browser-profile")

# 默认使用 get-ai-video-link 自己的 profile，首次使用需要运行 login
BROWSER_PROFILE_DIR = None  # None = 使用默认位置 (%LOCALAPPDATA%/get-ai-video-link/browser-profile)

# ---- 采集配置 ----
# 单次采集最大条数
MAX_ITEMS = 100

# 分页大小（每页最多 20）
PAGE_SIZE = 20

# 分页间隔（秒），避免请求过快
FETCH_DELAY = 0.5
