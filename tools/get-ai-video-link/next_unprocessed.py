# -*- coding: utf-8 -*-
"""实时拉取抖音「Ai」收藏夹，对账已入库笔记，输出「实时顺序中第一条未入库视频」。

用法（任意目录）：
    D:\\my_knowledgebase\\tools\\get-ai-video-link\\next.cmd
    # 或
    D:\\my_knowledgebase\\tools\\get-ai-video-link\\.venv\\Scripts\\python.exe ^
        D:\\my_knowledgebase\\tools\\get-ai-video-link\\next_unprocessed.py

性质：只读。不写笔记，不改 douyin-ai-favorites-links.json（缓存清单）。
实时：每次调用都现场请求 collects/video/list API，不读本地缓存链接。
环境：自动把 TEMP/TMP 指到 <repo>\\.tmp，并复用 <repo>\\.tmp\\douyin-profile。
对账：扫描 personal/、ai-hotspots/、concepts/ 的 .md（19 位 aweme_id）与笔记文件名，
      跳过已入库视频；「实时第一条」已入库时自动继续找下一条未入库的。

输出：最后一行 `__NEXT__ {json}`（含 index/aweme_id/title/author/url）。
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import sys
from pathlib import Path

TOOL_DIR = Path(__file__).resolve().parent
ROOT = TOOL_DIR.parents[1]

# ---- 环境预置（必须）：TEMP/TMP 不指到工作区，Playwright 会 EPERM mkdtemp ----
TMP_DIR = ROOT / ".tmp"
TMP_DIR.mkdir(parents=True, exist_ok=True)
os.environ["TEMP"] = str(TMP_DIR)
os.environ["TMP"] = str(TMP_DIR)
if not os.environ.get("DOUYIN_PROFILE_DIR"):
    _profile = TMP_DIR / "douyin-profile"
    if _profile.exists():
        os.environ["DOUYIN_PROFILE_DIR"] = str(_profile)

sys.path.insert(0, str(TOOL_DIR))

from browser_login import BrowserSession  # noqa: E402

try:
    from config import COLLECTS_ID  # noqa: E402
except Exception:
    COLLECTS_ID = "7610341807192299291"

API_URL = "https://www.douyin.com/aweme/v1/web/collects/video/list/"

FETCH_JS = """async ({apiUrl, collectsId, cursor, count}) => {
    try {
        var params = new URLSearchParams({
            device_platform: "webapp", aid: "6383",
            channel: "channel_pc_web", collects_id: collectsId,
            cursor: String(cursor), count: String(count),
            cookie_enabled: String(navigator.cookieEnabled),
            browser_language: navigator.language || "zh-CN",
            browser_platform: navigator.platform || "",
            browser_name: "Chrome",
        });
        var r = await fetch(apiUrl + "?" + params.toString(), {credentials: "include"});
        var text = await r.text();
        var data;
        try { data = JSON.parse(text); }
        catch (e) { return {ok: false, error: "non_json_response", detail: text.slice(0, 200)}; }
        return {
            ok: data.status_code === 0,
            status_code: data.status_code,
            cursor: Number(data.cursor || 0),
            has_more: Boolean(data.has_more),
            items: (data.aweme_list || []).map(function (it) {
                return {
                    aweme_id: String(it.aweme_id || ""),
                    title: ((it.desc || "").split("\\n")[0] || "").trim(),
                    author: it.author ? (it.author.nickname || "") : "",
                };
            }),
        };
    } catch (e) {
        return {ok: false, error: String(e)};
    }
}"""


def _norm(s: str) -> str:
    return re.sub(r"\s+", "", s or "").lower()


def load_processed():
    """返回 (已入库 aweme_id 集合, 归一化后的笔记文件名列表)。"""
    ids: set[str] = set()
    names: list[str] = []
    for base in ("personal", "ai-hotspots", "concepts"):
        d = ROOT / base
        if not d.exists():
            continue
        for p in d.rglob("*.md"):
            if p.name == "douyin-ai-favorites.md":
                continue  # 缓存清单（非笔记），不能算已入库证据
            names.append(_norm(p.name))
            try:
                text = p.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            ids.update(re.findall(r"(?<![0-9])[0-9]{19}(?![0-9])", text))
    return ids, names


async def _fetch_page(session, cursor: int, count: int) -> dict:
    last = None
    for attempt in range(3):
        res = await session._page.evaluate(
            FETCH_JS,
            {"apiUrl": API_URL, "collectsId": COLLECTS_ID, "cursor": cursor, "count": count},
        )
        if res.get("ok"):
            return res
        last = res
        print(f"[retry] cursor={cursor} 第 {attempt + 1}/3 次失败："
              f"{json.dumps(res, ensure_ascii=False)[:200]}", file=sys.stderr, flush=True)
        await asyncio.sleep(2)
    raise RuntimeError(f"收藏夹 API 连续失败：{json.dumps(last, ensure_ascii=False)[:400]}")


async def collect(max_scan: int, page_size: int) -> list[dict]:
    session = BrowserSession()
    await session.open(headless=True)
    try:
        await session.navigate()
        await asyncio.sleep(2)
        if not await session.authenticated():
            raise RuntimeError(
                "login_required：抖音未登录。请确认 DOUYIN_PROFILE_DIR 指向已登录 profile"
                "（工作区默认 .tmp\\douyin-profile），或运行 browser_login.py login。"
            )
        items: list[dict] = []
        seen: set[str] = set()
        seen_cursors: set[int] = set()
        cursor = 0
        while len(items) < max_scan:
            res = await _fetch_page(session, cursor, min(page_size, max_scan))
            for it in res.get("items", []):
                aid = it.get("aweme_id", "")
                if aid and aid not in seen:
                    seen.add(aid)
                    items.append(it)
            if not res.get("has_more"):
                break
            nxt = int(res.get("cursor") or 0)
            if nxt == cursor or nxt in seen_cursors:
                break
            seen_cursors.add(cursor)
            cursor = nxt
            await asyncio.sleep(0.5)
        return items[:max_scan]
    finally:
        await session.close()


def main() -> int:
    ap = argparse.ArgumentParser(
        description="实时拉取抖音「Ai」收藏夹并找出第一条未入库视频")
    ap.add_argument("--max-scan", type=int, default=200, help="最多扫描多少条（默认 200）")
    ap.add_argument("--page-size", type=int, default=20, help="每页条数（默认 20）")
    ap.add_argument("--show-top", type=int, default=8, help="展示实时顺序前几条（默认 8）")
    ap.add_argument("--json", action="store_true", help="只输出 JSON（不打印人类可读表格）")
    args = ap.parse_args()

    try:
        items = asyncio.run(collect(args.max_scan, args.page_size))
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"status": "error", "error": str(exc)}, ensure_ascii=False))
        return 1

    ids, norm_names = load_processed()
    for i, it in enumerate(items, 1):
        it["index"] = i
        it["url"] = f"https://www.douyin.com/video/{it['aweme_id']}"
        title_norm = _norm(it.get("title", ""))
        key = title_norm[:16]
        by_title = bool(key) and any(key in n for n in norm_names)
        it["processed"] = it["aweme_id"] in ids or by_title

    first = next((it for it in items if not it["processed"]), None)
    payload = {
        "status": "ok" if first else "no_unprocessed",
        "collects_id": COLLECTS_ID,
        "scanned": len(items),
        "next": first,
    }

    if args.json:
        print(json.dumps(payload, ensure_ascii=False))
        return 0

    print(f"[scan] 实时收藏夹已扫描 {len(items)} 条（collects_id={COLLECTS_ID}）")
    print(f"[order] 实时顺序前 {min(args.show_top, len(items))} 条（最新收藏在前）：")
    for it in items[: args.show_top]:
        flag = "已入库" if it["processed"] else "新"
        print(f"  #{it['index']} [{flag}] {it['title']} @{it['author']}  ({it['aweme_id']})")
    if first:
        print()
        print(f"[NEXT] 实时顺序中第一条未入库：# {first['index']} | {first['title']} @{first['author']}")
        print(f"[NEXT_URL] {first['url']}")
        print("[NEXT_STEP] 用 douyin-to-obsidian --no-save --author \"<作者>\" --model small 转录该链接；"
              "按 AGENTS.md 流程A 确认后写入笔记。")
    else:
        print(f"[NEXT] 扫描的 {len(items)} 条全部已入库，无未入库视频。")
    print("__NEXT__ " + json.dumps(payload, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
