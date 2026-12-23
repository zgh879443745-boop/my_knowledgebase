# -*- coding: utf-8 -*-
"""browser_login.py - 抶音浏览器登录模块

提供登录、状态检查、登出功能，使用 Playwright 持久化 Chromium context 维护登录态。
可单独使用或作为模块被其他脚本引入。

用法:
    python browser_login.py login      # 打开浏览器登录
    python browser_login.py status     # 检查登录状态
    python browser_login.py logout     # 清除登录态
"""

from __future__ import annotations

import asyncio
import os
import platform
import sys
from pathlib import Path
from typing import Any

# 默认 profile 目录，可通过环境变量 DOUYIN_PROFILE_DIR 覆盖
def default_profile_dir() -> Path:
    override = os.environ.get("DOUYIN_PROFILE_DIR")
    if override:
        return Path(override).expanduser().resolve()
    system = platform.system()
    if system == "Darwin":
        root = Path.home() / "Library" / "Application Support"
    elif system == "Windows":
        root = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    else:
        root = Path(os.environ.get("XDG_STATE_HOME", Path.home() / ".local" / "state"))
    return root / "get-ai-video-link" / "browser-profile"


COLLECTION_PAGE_URL = "https://www.douyin.com/user/self?showTab=favorite_collection"
API_URL = "https://www.douyin.com/aweme/v1/web/aweme/listcollection/"
SESSION_COOKIE_NAMES = frozenset({"sessionid", "sessionid_ss", "sid_guard"})


class BrowserSession:
    """浏览器会话管理，封装 Playwright 持久化 context"""

    def __init__(self, profile_dir: Path | None = None, channel: str | None = None):
        self.profile_dir = (profile_dir or default_profile_dir()).expanduser().resolve()
        self.channel = channel
        self._playwright = None
        self._context = None
        self._page = None

    async def open(self, *, headless: bool) -> None:
        try:
            from playwright.async_api import async_playwright
        except ImportError as exc:
            raise RuntimeError(
                "Playwright 未安装，请运行: pip install playwright && playwright install chromium"
            ) from exc

        try:
            self.profile_dir.mkdir(parents=True, exist_ok=True)
            self._playwright = await async_playwright().start()
        except OSError as exc:
            raise RuntimeError(
                f"无法准备浏览器 profile 目录 {self.profile_dir}：{exc}。"
                "若该目录在当前环境不可写（例如路径在工作区之外、受权限或沙箱限制），"
                "请设置环境变量 DOUYIN_PROFILE_DIR 指向一个可写目录后重试。"
            ) from exc

        channels = [self.channel] if self.channel else ["chrome", "msedge", None]
        failures: list[str] = []
        for ch in channels:
            kwargs: dict[str, Any] = {
                # 与 douyin-favorites-to-knowledge 的 BrowserCollector 保持一致，
                # 统一使用 system-profile-v2 子目录，使两套工具的登录态可共享。
                "user_data_dir": str(self.profile_dir / "system-profile-v2"),
                "headless": headless,
                "viewport": {"width": 1280, "height": 800},
                "locale": "zh-CN",
            }
            if ch:
                kwargs["channel"] = ch
            try:
                self._context = await self._playwright.chromium.launch_persistent_context(**kwargs)
                break
            except Exception as exc:
                self._context = None
                label = ch or "chromium(内置)"
                first_line = str(exc).splitlines()[0][:200] if str(exc) else ""
                failures.append(f"{label} -> {type(exc).__name__}: {first_line}")

        if self._context is None:
            await self._playwright.stop()
            self._playwright = None
            # 不吞掉真实错误：把每个通道的失败原因原样带出来，便于定位
            tried = "、".join(item.split(" -> ", 1)[0] for item in failures)
            raise RuntimeError(
                "未找到可用浏览器。已依次尝试 "
                + tried
                + "；各通道真实错误："
                + " ｜ ".join(failures)
                + "。常见原因：profile 目录不可写（受限环境请用 DOUYIN_PROFILE_DIR 指向可写目录）、"
                "未安装 Chrome/Edge、或同一 profile 已被其他实例占用。"
            )

        self._page = self._context.pages[0] if self._context.pages else await self._context.new_page()

    async def close(self) -> None:
        if self._context:
            await self._context.close()
        if self._playwright:
            await self._playwright.stop()
        self._context = None
        self._playwright = None
        self._page = None

    async def navigate(self) -> None:
        if self._page is None:
            raise RuntimeError("浏览器未打开")
        await self._page.goto(COLLECTION_PAGE_URL, wait_until="domcontentloaded", timeout=45_000)

    async def authenticated(self) -> bool:
        if self._context is None:
            return False
        cookies = await self._context.cookies("https://www.douyin.com")
        return any(c.get("name") in SESSION_COOKIE_NAMES and c.get("value") for c in cookies)

    async def clear_session(self) -> None:
        if self._context is None:
            raise RuntimeError("浏览器未打开")
        await self._context.clear_cookies()
        for p in self._context.pages:
            try:
                await p.evaluate("localStorage.clear(); sessionStorage.clear()")
            except Exception:
                continue

    async def fetch_test(self) -> dict[str, Any]:
        """调用 listcollection API 验证登录有效性"""
        if self._page is None:
            raise RuntimeError("浏览器未打开")
        last_error: Exception | None = None
        # 登录成功后抖音页面往往会立刻跳转，evaluate 可能报
        # "Execution context was destroyed"；此时应重试，而不是把已成功的登录判成失败。
        for attempt in range(3):
            try:
                return await self._page.evaluate(
                    """async ({apiUrl}) => {
                var params = new URLSearchParams({
                    device_platform: "webapp", aid: "6383", channel: "channel_pc_web",
                    cookie_enabled: String(navigator.cookieEnabled),
                    browser_language: navigator.language || "zh-CN",
                    browser_platform: navigator.platform || "",
                    browser_name: "Chrome",
                });
                var body = new URLSearchParams({count: "1", cursor: "0"});
                var r = await fetch(apiUrl + "?" + params.toString(), {
                    method: "POST", credentials: "include",
                    headers: {"Content-Type": "application/x-www-form-urlencoded"},
                    body: body.toString(),
                });
                var data = await r.json();
                return {ok: data.status_code === 0};
            }""",
                    {"apiUrl": API_URL},
                )
            except Exception as exc:
                last_error = exc
                if attempt < 2:
                    await asyncio.sleep(2)
        raise RuntimeError(f"接口校验连续失败（页面可能仍在跳转）：{last_error}")


# ---- 公共接口 ----

async def _login(timeout_seconds: int = 300, channel: str | None = None) -> dict[str, Any]:
    session = BrowserSession(channel=channel)
    await session.open(headless=False)
    try:
        await session.navigate()
        deadline = asyncio.get_running_loop().time() + timeout_seconds
        last_error: Exception | None = None
        while asyncio.get_running_loop().time() < deadline:
            if await session.authenticated():
                try:
                    result = await session.fetch_test()
                except Exception as exc:
                    # 页面跳转导致的瞬时失败不应中断登录流程
                    last_error = exc
                    await asyncio.sleep(2)
                    continue
                if result.get("ok"):
                    return {"status": "ok", "message": "登录成功"}
            await asyncio.sleep(2)
        detail = f"；最后一次接口校验错误：{last_error}" if last_error else ""
        raise TimeoutError(f"登录超时（{timeout_seconds}秒），请重试{detail}")
    finally:
        await session.close()


def login(timeout_seconds: int = 300, channel: str | None = None) -> dict[str, Any]:
    """打开浏览器，等待用户手动登录抖音"""
    if timeout_seconds < 10:
        raise ValueError("登录超时至少 10 秒")
    return asyncio.run(_login(timeout_seconds=timeout_seconds, channel=channel))


async def _status(channel: str | None = None) -> dict[str, Any]:
    session = BrowserSession(channel=channel)
    await session.open(headless=True)
    try:
        await session.navigate()
        if not await session.authenticated():
            return {"status": "login_required", "message": "未登录，请运行 login"}
        try:
            result = await session.fetch_test()
        except Exception as exc:
            return {
                "status": "login_required",
                "message": f"接口校验失败（页面可能仍在跳转）：{exc}",
            }
        if result.get("ok"):
            return {"status": "authenticated", "message": "已登录"}
        return {"status": "login_required", "message": "登录已过期，请重新登录"}
    finally:
        await session.close()


def status(channel: str | None = None) -> dict[str, Any]:
    """检查登录状态（静默模式）"""
    return asyncio.run(_status(channel=channel))


async def _logout(channel: str | None = None) -> dict[str, Any]:
    session = BrowserSession(channel=channel)
    await session.open(headless=True)
    try:
        await session.clear_session()
        return {"status": "ok", "message": "已登出"}
    finally:
        await session.close()


def logout(channel: str | None = None) -> dict[str, Any]:
    """清除登录态"""
    return asyncio.run(_logout(channel=channel))


async def ensure_authenticated(channel: str | None = None) -> BrowserSession:
    """确保已登录，返回已打开的 BrowserSession（静默 headless=True）"""
    session = BrowserSession(channel=channel)
    await session.open(headless=True)
    await session.navigate()
    if not await session.authenticated():
        await session.close()
        raise RuntimeError("未登录抖音，请先运行: python browser_login.py login")
    result = await session.fetch_test()
    if not result.get("ok"):
        await session.close()
        raise RuntimeError("抖音登录已过期，请重新登录: python browser_login.py login")
    return session


# ---- CLI ----

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="抖音浏览器登录管理")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("login", help="打开浏览器登录抖音")
    sub.add_parser("status", help="检查登录状态")
    sub.add_parser("logout", help="清除登录态")

    args = parser.parse_args()

    if args.command == "login":
        print(login())
    elif args.command == "status":
        print(status())
    elif args.command == "logout":
        print(logout())
