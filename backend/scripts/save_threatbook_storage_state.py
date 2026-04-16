from __future__ import annotations

import sys
from pathlib import Path


BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.domain.agent.providers.threatbook_lookup import (  # noqa: E402
    THREATBOOK_ENTRY_URL,
    _build_launch_kwargs,
    _load_playwright,
    _storage_state_path,
)


def main() -> int:
    sync_playwright, _ = _load_playwright()
    storage_path = _storage_state_path()
    storage_path.parent.mkdir(parents=True, exist_ok=True)

    print(f"[ThreatBook] 将保存登录态到: {storage_path}")
    print("[ThreatBook] 浏览器即将打开，请在页面里完成扫码/登录。")
    print("[ThreatBook] 登录完成后，回到当前终端按回车保存。")

    playwright_manager = sync_playwright()
    playwright = playwright_manager.start()
    browser = None
    context = None
    try:
        launch_kwargs = _build_launch_kwargs()
        launch_kwargs["headless"] = False
        browser = playwright.chromium.launch(**launch_kwargs)
        context = browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/135.0.0.0 Safari/537.36"
            ),
            locale="zh-CN",
            viewport={"width": 1440, "height": 960},
        )
        page = context.new_page()
        page.goto(THREATBOOK_ENTRY_URL, wait_until="domcontentloaded", timeout=30000)
        input("登录成功后请按 Enter 保存登录态...")
        context.storage_state(path=str(storage_path))
        print(f"[ThreatBook] 登录态已保存: {storage_path}")
        return 0
    finally:
        try:
            if context is not None:
                context.close()
        except Exception:
            pass
        try:
            if browser is not None:
                browser.close()
        except Exception:
            pass
        try:
            playwright_manager.stop()
        except Exception:
            pass


if __name__ == "__main__":
    raise SystemExit(main())
