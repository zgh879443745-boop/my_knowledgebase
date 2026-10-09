from __future__ import annotations

import asyncio
import json
import os
import platform
import re
import socket
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


COLLECTION_PAGE_URL = "https://www.douyin.com/user/self?showTab=favorite_collection"
COLLECTION_API_URL = "https://www.douyin.com/aweme/v1/web/aweme/listcollection/"
# 抖音不同登录入口（扫码、手机号、第三方授权）使用的会话 Cookie 名称并不完全相同。
# 这里只用于本地登录态判断，不会输出 Cookie 值。
SESSION_COOKIE_NAMES = frozenset(
    {
        "sessionid",
        "sessionid_ss",
        "sid_guard",
        "sid_tt",
        "uid_tt",
        "uid_tt_ss",
    }
)
AWEME_ID = re.compile(r"^[0-9]{6,30}$")


def default_profile_dir() -> Path:
    override = os.environ.get("DOUYIN_FAVORITES_PROFILE_DIR")
    if override:
        return Path(override).expanduser().resolve()
    system = platform.system()
    if system == "Darwin":
        root = Path.home() / "Library" / "Application Support"
    elif system == "Windows":
        root = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    else:
        root = Path(os.environ.get("XDG_STATE_HOME", Path.home() / ".local" / "state"))
    return root / "douyin-favorites-to-knowledge" / "browser-profile"


def persistent_cookie_path() -> Path:
    """返回本机持久化会话文件路径，不输出或返回 Cookie 内容。"""
    override = os.environ.get("DOUYIN_PERSISTENT_COOKIE_FILE")
    if override:
        return Path(override).expanduser().resolve()
    return default_profile_dir().parent / "session.cookies.txt"


def _saved_playwright_cookies() -> list[dict[str, Any]]:
    """读取本地 Netscape Cookie 文件，供恢复浏览器配置使用。"""
    path = persistent_cookie_path()
    if not path.exists():
        return []
    cookies: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        if not line or line.startswith("#"):
            continue
        fields = line.split("\t", 6)
        if len(fields) != 7:
            continue
        domain, include_subdomains, cookie_path, secure, expiry, name, value = fields
        item: dict[str, Any] = {
            "domain": domain,
            "path": cookie_path or "/",
            "name": name,
            "value": value,
            "secure": secure.upper() == "TRUE",
        }
        try:
            if int(expiry or "0") > 0:
                item["expires"] = int(expiry)
        except ValueError:
            pass
        cookies.append(item)
    return cookies


def _source_item(raw: dict[str, Any], observed_at: str) -> dict[str, Any] | None:
    aweme_id = str(raw.get("aweme_id") or "").strip()
    if not AWEME_ID.fullmatch(aweme_id):
        return None
    description = str(raw.get("description") or raw.get("desc") or "").strip()
    title = description.splitlines()[0].strip() if description else ""
    if not title:
        title = f"Douyin favorite {aweme_id}"
    return {
        "aweme_id": aweme_id,
        "title": title,
        "author": str(raw.get("author") or "").strip(),
        "description": description,
        "transcript": "",
        "tags": [],
        "observed_at": observed_at,
    }


class BrowserCollector:
    def __init__(self, profile_dir: Path | None = None, channel: str | None = None):
        self.profile_dir = (profile_dir or default_profile_dir()).expanduser().resolve()
        self.channel = channel
        self._playwright = None
        self._context = None
        self._page = None
        self._external_process: subprocess.Popen | None = None

    async def open(self, *, headless: bool) -> None:
        try:
            from playwright.async_api import async_playwright
        except ImportError as exc:
            raise ValueError(
                "browser support is not installed; install the package with its browser dependencies"
            ) from exc

        self.profile_dir.mkdir(parents=True, exist_ok=True)
        self._playwright = await async_playwright().start()
        if not headless:
            try:
                await self._open_visible_system_browser()
                return
            except Exception:
                await self._close_external_browser()
        # 未指定通道时优先使用 Playwright 自带 Chromium，避免系统 Chrome
        # 已被其他实例占用或企业策略关闭后被误判为“无浏览器”。
        channels = [self.channel] if self.channel else [None, "chrome", "msedge"]
        launch_errors: list[str] = []
        for channel in channels:
            kwargs: dict[str, Any] = {
                "user_data_dir": str(self.profile_dir / "system-profile-v2"),
                "headless": headless,
                "viewport": {"width": 1280, "height": 800},
                "locale": "zh-CN",
            }
            if channel:
                kwargs["channel"] = channel
            else:
                kwargs["executable_path"] = self._playwright.chromium.executable_path
            try:
                self._context = await self._playwright.chromium.launch_persistent_context(**kwargs)
                break
            except Exception as exc:
                self._context = None
                launch_errors.append(f"{channel or 'playwright'}: {type(exc).__name__}")
                recovery_dir = self.profile_dir / "system-profile-recovery"
                if kwargs["user_data_dir"] != str(recovery_dir):
                    kwargs["user_data_dir"] = str(recovery_dir)
                    try:
                        self._context = await self._playwright.chromium.launch_persistent_context(**kwargs)
                        break
                    except Exception as recovery_exc:
                        self._context = None
                        launch_errors.append(f"{channel or 'playwright'}-recovery: {type(recovery_exc).__name__}")
        if self._context is None:
            await self._playwright.stop()
            self._playwright = None
            raise ValueError(
                "no supported browser is available; install Chrome, Edge, or Playwright Chromium. "
                + " | ".join(launch_errors)
            )
        self._page = self._context.pages[0] if self._context.pages else await self._context.new_page()
        saved_cookies = _saved_playwright_cookies()
        if saved_cookies:
            try:
                await self._context.add_cookies(saved_cookies)
            except Exception:
                pass

    async def _open_visible_system_browser(self) -> None:
        if self._playwright is None:
            raise ValueError("browser runtime is not open")
        candidates: list[Path] = []
        if os.name == "nt":
            candidates.extend(
                [
                    Path(os.environ.get("PROGRAMFILES", "C:/Program Files"))
                    / "Google/Chrome/Application/chrome.exe",
                    Path(os.environ.get("PROGRAMFILES(X86)", "C:/Program Files (x86)"))
                    / "Microsoft/Edge/Application/msedge.exe",
                ]
            )
        candidates.extend([Path("/usr/bin/google-chrome"), Path("/usr/bin/microsoft-edge")])
        executable = next((path for path in candidates if path.exists()), None)
        if executable is None:
            raise ValueError("system Chrome or Edge is not installed")

        system_profile_dir = self.profile_dir / "system-profile-v2"
        system_profile_dir.mkdir(parents=True, exist_ok=True)

        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        arguments = [
            str(executable),
            f"--user-data-dir={system_profile_dir}",
            f"--remote-debugging-port={port}",
            "--remote-allow-origins=*",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-sync",
            COLLECTION_PAGE_URL,
        ]
        self._external_process = subprocess.Popen(
            arguments,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        endpoint = f"http://127.0.0.1:{port}"
        for _ in range(60):
            if self._external_process.poll() is not None:
                raise ValueError("system browser exited before the login window opened")
            try:
                self._context = await self._playwright.chromium.connect_over_cdp(endpoint)
                self._page = self._context.pages[0] if self._context.pages else await self._context.new_page()
                return
            except Exception:
                await asyncio.sleep(0.25)
        raise ValueError("system browser debugging endpoint did not become ready")

    async def _close_external_browser(self) -> None:
        if self._external_process is None:
            return
        process = self._external_process
        self._external_process = None
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)

    async def close(self) -> None:
        if self._context is not None:
            await self._context.close()
        if self._playwright is not None:
            await self._playwright.stop()
        self._context = None
        self._playwright = None
        self._page = None
        await self._close_external_browser()

    async def navigate(self) -> None:
        if self._page is None:
            raise ValueError("browser is not open")
        await self._page.goto(COLLECTION_PAGE_URL, wait_until="domcontentloaded", timeout=45_000)

    async def authenticated(self) -> bool:
        if self._context is None:
            return False
        cookies = await self._context.cookies("https://www.douyin.com")
        if any(cookie.get("name") in SESSION_COOKIE_NAMES and cookie.get("value") for cookie in cookies):
            return True

        # Cookie 名称会随抖音登录入口变化；页面和收藏接口是第二层确认，
        # 避免用户已完成扫码但固定 Cookie 名称尚未同步时被误判为未登录。
        if self._page is not None:
            try:
                body_text = await self._page.locator("body").inner_text(timeout=3000)
                markers = ("收藏夹", "我的收藏", "退出登录", "个人主页")
                if sum(marker in body_text for marker in markers) >= 2:
                    return True
            except Exception:
                pass
            try:
                result = await self.fetch_page(cursor=0, count=1)
                if result.get("ok"):
                    return True
            except Exception:
                pass
        return False

    async def clear_session(self) -> None:
        if self._context is None:
            raise ValueError("browser is not open")
        await self._context.clear_cookies()
        for page in self._context.pages:
            try:
                await page.evaluate("localStorage.clear(); sessionStorage.clear()")
            except Exception:
                continue

    async def export_cookies(self, output_path: Path) -> Path:
        """将当前授权会话导出为 yt-dlp 可读取的 Netscape Cookie 文件。

        只供当前一次媒体提取使用；调用方负责在提取完成后删除文件。
        Cookie 内容不会返回给调用者，也不会进入日志、审核清单或知识库。
        """
        if self._context is None:
            raise ValueError("browser is not open")
        # 导出整个浏览器上下文的 Cookie，而不是只导出 douyin.com。
        # 抖音解析链路会同时使用 www.douyin.com、通行证及风控相关域名的 Cookie；
        # 仅按 URL 过滤会漏掉这些会话凭据，导致 yt-dlp 报 "Fresh cookies ... needed"。
        cookies = await self._context.cookies()
        if not any(
            cookie.get("name") in SESSION_COOKIE_NAMES
            and cookie.get("value")
            and str(cookie.get("domain") or "").endswith("douyin.com")
            for cookie in cookies
        ):
            raise ValueError("Douyin login is required before exporting the session")

        output_path = output_path.expanduser().resolve()
        output_path.parent.mkdir(parents=True, exist_ok=True)
        lines = [
            "# Netscape HTTP Cookie File",
            "# Generated for one authorized extraction; do not share this file.",
        ]
        for cookie in cookies:
            domain = str(cookie.get("domain") or "").strip()
            name = str(cookie.get("name") or "").strip()
            value = str(cookie.get("value") or "")
            if not domain or not name:
                continue
            if not domain.startswith("."):
                domain = "." + domain
            include_subdomains = "TRUE" if domain.startswith(".") else "FALSE"
            path = str(cookie.get("path") or "/")
            secure = "TRUE" if cookie.get("secure") else "FALSE"
            expires = cookie.get("expires")
            try:
                expiry_value = int(float(expires)) if expires else 0
                expiry = str(max(expiry_value, 0))
            except (TypeError, ValueError):
                expiry = "0"
            lines.append("\t".join((domain, include_subdomains, path, secure, expiry, name, value)))

        fd, temporary_path = tempfile.mkstemp(prefix="douyin-session-", suffix=".txt", dir=str(output_path.parent))
        os.close(fd)
        temporary = Path(temporary_path)
        try:
            temporary.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
            os.replace(temporary, output_path)
        finally:
            if temporary.exists():
                temporary.unlink()
        return output_path

    async def fetch_page(self, *, cursor: int, count: int) -> dict[str, Any]:
        if self._page is None:
            raise ValueError("browser is not open")
        result = await self._page.evaluate(
            """async ({apiUrl, cursor, count}) => {
                const params = new URLSearchParams({
                    device_platform: 'webapp',
                    aid: '6383',
                    channel: 'channel_pc_web',
                    cookie_enabled: String(navigator.cookieEnabled),
                    browser_language: navigator.language || 'zh-CN',
                    browser_platform: navigator.platform || '',
                    browser_name: 'Chrome',
                });
                const body = new URLSearchParams({count: String(count), cursor: String(cursor)});
                const response = await fetch(apiUrl + '?' + params.toString(), {
                    method: 'POST',
                    credentials: 'include',
                    headers: {'Content-Type': 'application/x-www-form-urlencoded'},
                    body: body.toString(),
                });
                if (!response.ok) {
                    return {ok: false, http_status: response.status};
                }
                const data = await response.json();
                return {
                    ok: data.status_code === 0,
                    status_code: data.status_code,
                    cursor: Number(data.cursor || 0),
                    has_more: Boolean(data.has_more),
                    items: (data.aweme_list || []).map(item => ({
                        aweme_id: String(item.aweme_id || ''),
                        description: item.desc || '',
                        author: item.author ? item.author.nickname || '' : '',
                    })),
                };
            }""",
            {"apiUrl": COLLECTION_API_URL, "cursor": cursor, "count": count},
        )
        if not isinstance(result, dict):
            raise ValueError("Douyin returned an invalid collection response")
        return result

    async def fetch_video_detail(self, video_id: str) -> dict[str, Any]:
        """在同一持久化浏览器会话内读取视频详情。

        抖音详情接口会校验浏览器请求环境；仅把 Cookie 交给 yt-dlp
        在近期版本中可能得到 403。因此优先用当前浏览器上下文请求，
        避免无谓地再次弹出登录窗口。
        """
        if self._page is None:
            raise ValueError("browser is not open")
        result = await self._page.evaluate(
            """async ({apiUrl, videoId}) => {
                const response = await fetch(`${apiUrl}?aweme_id=${encodeURIComponent(videoId)}`, {
                    credentials: 'include',
                    headers: {'accept': 'application/json, text/plain, */*'},
                });
                const text = await response.text();
                return {status: response.status, text};
            }""",
            {"apiUrl": COLLECTION_API_URL.replace("listcollection/", "detail/"), "videoId": video_id},
        )
        if not isinstance(result, dict) or result.get("status") != 200:
            raise ValueError(f"Douyin detail request failed: HTTP {result.get('status') if isinstance(result, dict) else 'unknown'}")
        try:
            payload = json.loads(result.get("text") or "")
        except json.JSONDecodeError as exc:
            raise ValueError("Douyin detail response was not valid JSON") from exc
        detail = payload.get("aweme_detail") if isinstance(payload, dict) else None
        if not isinstance(detail, dict):
            raise ValueError("Douyin detail response did not contain aweme_detail")
        return detail


async def _login(*, timeout_seconds: int, channel: str | None) -> dict[str, Any]:
    collector = BrowserCollector(channel=channel)
    await collector.open(headless=False)
    try:
        await collector.navigate()
        deadline = asyncio.get_running_loop().time() + timeout_seconds
        while asyncio.get_running_loop().time() < deadline:
            if await collector.authenticated():
                return {"status": "authenticated"}
            await asyncio.sleep(2)
        raise ValueError("login was not completed before the timeout")
    finally:
        await collector.close()


def login_browser(*, timeout_seconds: int = 300, channel: str | None = None) -> dict[str, Any]:
    if timeout_seconds < 10:
        raise ValueError("login timeout must be at least 10 seconds")
    try:
        return asyncio.run(_login(timeout_seconds=timeout_seconds, channel=channel))
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("browser login failed; close the login window and retry") from exc


async def _login_and_export(
    *, timeout_seconds: int, channel: str | None, output_path: Path, reset_session: bool = False
) -> Path:
    collector = BrowserCollector(channel=channel)
    await collector.open(headless=False)
    authenticated = False
    try:
        if reset_session:
            await collector.clear_session()
        await collector.navigate()
        deadline = asyncio.get_running_loop().time() + timeout_seconds
        while asyncio.get_running_loop().time() < deadline:
            if await collector.authenticated():
                authenticated = True
                return await collector.export_cookies(output_path)
            await asyncio.sleep(2)
        raise ValueError("login was not completed before the timeout")
    finally:
        # 登录未确认时保留窗口，避免用户刚完成扫码但检测延迟时被误关闭。
        # 成功导出后才关闭窗口，Cookie 已经持久化到目标文件。
        if authenticated:
            await collector.close()


def login_and_export_cookie_file(*, timeout_seconds: int = 300, channel: str | None = None) -> Path:
    """打开可见登录窗口并返回一次性 Cookie 文件路径。"""
    if timeout_seconds < 10:
        raise ValueError("login timeout must be at least 10 seconds")
    fd, temporary_path = tempfile.mkstemp(prefix="douyin-session-", suffix=".txt")
    os.close(fd)
    output_path = Path(temporary_path)
    try:
        return asyncio.run(
            _login_and_export(
                timeout_seconds=timeout_seconds,
                channel=channel,
                output_path=output_path,
                reset_session=False,
            )
        )
    except ValueError:
        if output_path.exists():
            output_path.unlink()
        raise
    except Exception as exc:
        if output_path.exists():
            output_path.unlink()
        raise ValueError("browser login failed; close the login window and retry") from exc


def login_and_persist_cookie_file(*, timeout_seconds: int = 300, channel: str | None = None) -> Path:
    """打开可见登录窗口，将授权会话原子写入本机状态目录并保留。"""
    if timeout_seconds < 10:
        raise ValueError("login timeout must be at least 10 seconds")
    output_path = persistent_cookie_path()
    try:
        return asyncio.run(
            _login_and_export(
                timeout_seconds=timeout_seconds,
                channel=channel,
                output_path=output_path,
                reset_session=True,
            )
        )
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("browser login failed; close the login window and retry") from exc


async def _fetch_video_detail(*, video_id: str, channel: str | None) -> dict[str, Any]:
    collector = BrowserCollector(channel=channel)
    await collector.open(headless=True)
    try:
        await collector.navigate()
        return await collector.fetch_video_detail(video_id)
    finally:
        await collector.close()


def fetch_video_detail(*, video_id: str, channel: str | None = None) -> dict[str, Any]:
    """复用持久化浏览器会话读取视频详情，不弹出登录窗口。"""
    if not AWEME_ID.fullmatch(str(video_id)):
        raise ValueError("invalid Douyin video id")
    try:
        return asyncio.run(_fetch_video_detail(video_id=str(video_id), channel=channel))
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("browser video detail request failed") from exc


async def _status(*, channel: str | None) -> dict[str, Any]:
    collector = BrowserCollector(channel=channel)
    await collector.open(headless=True)
    try:
        await collector.navigate()
        if not await collector.authenticated():
            return {"status": "login_required"}
        result = await collector.fetch_page(cursor=0, count=1)
        return {"status": "authenticated" if result.get("ok") else "login_required"}
    finally:
        await collector.close()


def browser_status(*, channel: str | None = None) -> dict[str, Any]:
    try:
        return asyncio.run(_status(channel=channel))
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("browser status check failed; close other sync processes and retry") from exc


async def _logout(*, channel: str | None) -> dict[str, Any]:
    collector = BrowserCollector(channel=channel)
    await collector.open(headless=True)
    try:
        await collector.clear_session()
        return {"status": "logged_out"}
    finally:
        await collector.close()


def logout_browser(*, channel: str | None = None) -> dict[str, Any]:
    try:
        return asyncio.run(_logout(channel=channel))
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("browser logout failed; close other sync processes and retry") from exc


async def _collect(
    *,
    max_items: int,
    interactive_login: bool,
    headed: bool,
    channel: str | None,
) -> list[dict[str, Any]]:
    collector = BrowserCollector(channel=channel)
    await collector.open(headless=not headed)
    try:
        await collector.navigate()
        if not await collector.authenticated():
            await collector.close()
            if not interactive_login:
                raise ValueError("Douyin login is required; run the login command first")
            await _login(timeout_seconds=300, channel=channel)
            await collector.open(headless=not headed)
            await collector.navigate()

        observed_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        collected: dict[str, dict[str, Any]] = {}
        cursor = 0
        seen_cursors: set[int] = set()
        while len(collected) < max_items:
            page_size = min(20, max_items - len(collected))
            result = await collector.fetch_page(cursor=cursor, count=page_size)
            if not result.get("ok"):
                raise ValueError("Douyin collection access failed; login again and retry")
            items = result.get("items")
            if not isinstance(items, list):
                raise ValueError("Douyin returned an invalid collection item list")
            for raw in items:
                if not isinstance(raw, dict):
                    continue
                item = _source_item(raw, observed_at)
                if item is not None:
                    collected[item["aweme_id"]] = item
                    if len(collected) >= max_items:
                        break
            if not result.get("has_more") or not items:
                break
            next_cursor = int(result.get("cursor") or 0)
            if next_cursor in seen_cursors or next_cursor == cursor:
                raise ValueError("Douyin collection pagination stopped advancing")
            seen_cursors.add(cursor)
            cursor = next_cursor
            await asyncio.sleep(0.5)
        return list(collected.values())
    finally:
        await collector.close()


def collect_browser_favorites(
    *,
    max_items: int = 200,
    interactive_login: bool = True,
    headed: bool = False,
    channel: str | None = None,
) -> list[dict[str, Any]]:
    if max_items < 1 or max_items > 10_000:
        raise ValueError("max_items must be between 1 and 10000")
    try:
        return asyncio.run(
            _collect(
                max_items=max_items,
                interactive_login=interactive_login,
                headed=headed,
                channel=channel,
            )
        )
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("browser collection failed; close other sync processes and retry") from exc
