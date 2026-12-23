#!/usr/bin/env python3
"""获取 AIHOT 日报并生成 Markdown 保存到知识库。

新版接口（v1）：https://aihot.news/api/v1/dailies/latest
响应顶层为 { schemaVersion, report }，从 report 读取。
"""

import requests
import json
import os
from datetime import datetime, timezone, timedelta

CST = timezone(timedelta(hours=8))
UA = "aihot-api/2.0.0 aihot-actor/d34dcef2-9f79-4239-bada-9b4d2b047dcb"
HEADERS = {"User-Agent": UA, "Accept-Encoding": "gzip, deflate", "Content-Type": "application/json"}
BASE_URL = "https://aihot.news"
OUT_DIR = r"D:\my_knowledgebase\ai-hotspots\hotspots"
SUMMARY_OUT = r"D:\my_knowledgebase\今日热点速览.md"
INDEX_PATH = r"D:\my_knowledgebase\index.md"


def fetch_daily():
    """拉取最新日报，返回 report 字典。"""
    url = f"{BASE_URL}/api/v1/dailies/latest"
    print(f"📡 请求: {url}")
    resp = requests.get(url, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    payload = resp.json()
    report = payload.get("report")
    if not isinstance(report, dict):
        raise ValueError(f"响应缺少 report 字段: {list(payload.keys())}")
    return report


def utc_to_cst(utc_str):
    """将 UTC ISO 时间转为北京时间可读格式"""
    if not utc_str:
        return ""
    try:
        dt = datetime.fromisoformat(utc_str.replace("Z", "+00:00"))
        cst = dt.astimezone(CST)
        now = datetime.now(CST)
        delta = now - cst
        if delta.days == 0:
            return f"今天 {cst.strftime('%H:%M')}"
        elif delta.days == 1:
            return f"昨天 {cst.strftime('%H:%M')}"
        else:
            return cst.strftime("%m/%d %H:%M")
    except Exception:
        return utc_str


def item_source_name(item):
    src = item.get("source") or {}
    return src.get("name") or ""


def item_source_url(item):
    links = item.get("links") or {}
    return links.get("original") or links.get("aihot") or ""


def _emit_item(lines, item, with_summary=True):
    """渲染单条热点，写入 lines。"""
    title = item.get("title") or item.get("title_en") or "（无标题）"
    summary = item.get("summary") or ""
    source = item_source_name(item)
    url = item_source_url(item)
    pub_at = utc_to_cst(item.get("publishedAt"))
    lines.append(f"### {title}")
    if pub_at or source:
        meta = " | ".join(x for x in [f"🕐 {pub_at}" if pub_at else "", f"📰 {source}" if source else ""] if x)
        if meta:
            lines.append(meta)
    if with_summary and summary:
        lines.append(f"{summary}")
    if url:
        lines.append(f"🔗 [阅读原文]({url})")
    lines.append("")


def build_markdown(report):
    lines = []
    date_str = report.get("date", datetime.now(CST).strftime("%Y-%m-%d"))
    lines.append(f"# AI 热点日报 {date_str}")
    lines.append("")
    lines.append(f"> 数据来源：[AIHOT](https://aihot.news) | 生成时间：{datetime.now(CST).strftime('%Y-%m-%d %H:%M')} CST")
    lines.append("")

    # 主编导语
    lead = report.get("lead") or {}
    if lead.get("title"):
        lines.append("## 💬 主编导语")
        lines.append(f"**{lead['title']}**")
        para = lead.get("leadParagraph") or ""
        if para:
            lines.append(f"{para}")
        lines.append("")

    # 今日重点（highlights）
    highlights = report.get("highlights") or []
    if highlights:
        lines.append(f"## 🔥 今日重点（{len(highlights)} 条）")
        for j, item in enumerate(highlights, 1):
            title = item.get("title") or "（无标题）"
            summary = item.get("summary") or ""
            source = item_source_name(item)
            url = item_source_url(item)
            lines.append(f"### {j}. {title}")
            if source:
                lines.append(f"📰 {source}")
            if summary:
                lines.append(f"{summary}")
            if url:
                lines.append(f"🔗 [阅读原文]({url})")
            lines.append("")

    # 各版块
    sections = report.get("sections") or []
    for sec in sections:
        label = sec.get("label") or "版块"
        items = sec.get("items") or []
        if not items:
            continue
        lines.append(f"## {label}（{len(items)} 条）")
        for j, item in enumerate(items, 1):
            lines.append(f"### {j}. {item.get('title') or '（无标题）'}")
            summary = item.get("summary") or ""
            source = item_source_name(item)
            url = item_source_url(item)
            if source:
                lines.append(f"📰 {source}")
            if summary:
                lines.append(f"{summary}")
            if url:
                lines.append(f"🔗 [阅读原文]({url})")
            lines.append("")

    # 快讯（flashes）
    flashes = report.get("flashes") or []
    if flashes:
        lines.append(f"## ⚡ 快讯（{len(flashes)} 条）")
        for j, item in enumerate(flashes, 1):
            title = item.get("title") or "（无标题）"
            source = item_source_name(item)
            url = item_source_url(item)
            pub_at = utc_to_cst(item.get("publishedAt"))
            lines.append(f"- **{title}**" + (f"（{source}）" if source else "") + (f" — {pub_at}" if pub_at else ""))
            if url:
                lines.append(f"  🔗 [阅读原文]({url})")
        lines.append("")

    return "\n".join(lines)


def build_summary(report):
    """生成今日热点速览（标题+摘要，轻量版）"""
    lines = []
    date_str = report.get("date", datetime.now(CST).strftime("%Y-%m-%d"))
    lines.append(f"# 📰 今日 AI 热点速览（{date_str}）")
    lines.append("")
    lines.append(f"> 数据来源：[AIHOT](https://aihot.news) | 更新：{datetime.now(CST).strftime('%Y-%m-%d %H:%M')} CST")
    lines.append("")

    lead = report.get("lead") or {}
    if lead.get("title"):
        lines.append("## 💬 主编导语")
        lines.append(f"**{lead['title']}**")
        para = lead.get("leadParagraph") or ""
        if para:
            lines.append(f"{para}")
        lines.append("")

    highlights = report.get("highlights") or []
    if highlights:
        lines.append(f"## 🔥 今日重点")
        for j, item in enumerate(highlights, 1):
            title = item.get("title") or "（无标题）"
            summary = item.get("summary") or ""
            url = item_source_url(item)
            lines.append(f"### {j}. {title}")
            if summary:
                lines.append(f"{summary}")
            if url:
                lines.append(f"🔗 [阅读原文]({url})")
            lines.append("")

    sections = report.get("sections") or []
    for sec in sections:
        items = sec.get("items") or []
        if not items:
            continue
        label = sec.get("label") or "版块"
        lines.append(f"## {label}（{len(items)} 条）")
        for j, item in enumerate(items, 1):
            title = item.get("title") or "（无标题）"
            summary = item.get("summary") or "（暂无摘要）"
            url = item_source_url(item)
            source = item_source_name(item)
            lines.append(f"### {j}. {title}")
            if source:
                lines.append(f"⭐ 来源：{source}")
            lines.append(f"{summary}")
            if url:
                lines.append(f"🔗 [阅读原文]({url})")
            lines.append("")

    flashes = report.get("flashes") or []
    if flashes:
        lines.append(f"## ⚡ 快讯")
        for item in flashes:
            title = item.get("title") or "（无标题）"
            url = item_source_url(item)
            lines.append(f"- {title}" + (f" — [阅读原文]({url})" if url else ""))
        lines.append("")

    return "\n".join(lines)


def save_summary(summary_text):
    os.makedirs(os.path.dirname(SUMMARY_OUT), exist_ok=True)
    with open(SUMMARY_OUT, "w", encoding="utf-8") as f:
        f.write(summary_text)
    print(f"✅ 速览已保存: {SUMMARY_OUT}")


def save_markdown(md_text, date_str):
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, f"AI热点-{date_str}.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(md_text)
    print(f"✅ 已保存: {path}")
    return path


def update_index(date_str):
    """更新 index.md，添加今日热点条目"""
    entry = f"- [{date_str} AI热点](ai-hotspots/hotspots/AI热点-{date_str}.md)"
    if not os.path.exists(INDEX_PATH):
        print("⚠️  index.md 不存在，跳过更新")
        return
    with open(INDEX_PATH, "r", encoding="utf-8") as f:
        content = f.read()
    # 精确判断：条目链接已存在才跳过，避免“最后更新”日期误判
    if f"AI热点-{date_str}.md" in content:
        print(f"ℹ️  index.md 已有 {date_str} 条目，跳过")
        return
    marker = "### 近期热点（hotspots/）"
    if marker in content:
        new_content = content.replace(marker, marker + "\n" + entry)
    else:
        new_content = content + f"\n{entry}\n"
    with open(INDEX_PATH, "w", encoding="utf-8") as f:
        f.write(new_content)
    print(f"✅ index.md 已更新，添加 {date_str} 条目")


def main():
    import sys
    args = sys.argv[1:]
    only_summary = "--summary" in args or "-s" in args
    no_summary = "--no-summary" in args

    report = fetch_daily()
    print(f"📦 日报日期: {report.get('date')}")
    total = sum(len((s or {}).get("items") or []) for s in (report.get("sections") or []))
    flashes = len(report.get("flashes") or [])
    highlights = len(report.get("highlights") or [])
    print(f"📊 版块条目: {total} | 今日重点: {highlights} | 快讯: {flashes}")

    date_str = report.get("date", datetime.now(CST).strftime("%Y-%m-%d"))

    if not only_summary:
        md = build_markdown(report)
        path = save_markdown(md, date_str)
        update_index(date_str)
        print(f"✅ 完整日报已保存: {path}")

    if not no_summary:
        summary = build_summary(report)
        save_summary(summary)
        print(f"✅ 今日热点速览已更新: {SUMMARY_OUT}")

    print("\n🎉 完成！")


if __name__ == "__main__":
    main()
