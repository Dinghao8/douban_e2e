# -*- coding: utf-8 -*-
"""
pytest conftest.py - 测试配置和 Fixtures
管理 Playwright 浏览器生命周期、关键字库初始化、失败截图
"""
import sys
import os
import pytest

# 将项目根目录加入 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from typing import Any, Generator
from playwright.sync_api import sync_playwright, Page, Browser, BrowserContext
from config.settings import BrowserConfig, TimeoutConfig, ScreenshotConfig
from keywords.douban_keywords import DoubanKeywords


# ==================== 浏览器 Fixture ====================

@pytest.fixture(scope="session")
def playwright_session() -> Generator[Any, None, None]:
    """
    Session 级别的 Playwright 实例
    整个测试会话共享一个 Playwright 对象
    """
    with sync_playwright() as pw:
        yield pw


@pytest.fixture(scope="function")
def browser(playwright_session, pytestconfig) -> Generator[Browser, None, None]:
    """
    Function 级别的浏览器实例（每个用例独立浏览器）
    用例结束后自动关闭，确保隔离性
    
    使用本地预装的 Chromium 1200
    支持 --headed 命令行参数切换有头/无头模式
    """
    # 优先使用命令行 --headed 参数，否则使用配置文件
    headed = pytestconfig.getoption("--headed", default=False)
    headless = not headed and BrowserConfig.HEADLESS
    browser = playwright_session.chromium.launch(
        headless=headless,
        executable_path=BrowserConfig.CHROMIUM_PATH,
    )
    yield browser
    browser.close()


@pytest.fixture(scope="function")
def context(browser: Browser) -> Generator[BrowserContext, None, None]:
    """Function 级别的浏览器上下文（每个用例独立上下文）"""
    ctx = browser.new_context(
        viewport={
            "width": BrowserConfig.VIEWPORT_WIDTH,
            "height": BrowserConfig.VIEWPORT_HEIGHT,
        },
        locale=BrowserConfig.LOCALE,
        user_agent=BrowserConfig.USER_AGENT,
        ignore_https_errors=BrowserConfig.IGNORE_HTTPS_ERRORS,
    )
    yield ctx
    ctx.close()


@pytest.fixture(scope="function")
def page(context: BrowserContext) -> Generator[Page, None, None]:
    """
    Function 级别的页面实例
    每个测试函数获得一个全新的 page 对象
    """
    page = context.new_page()
    # 设置默认超时
    page.set_default_timeout(TimeoutConfig.PAGE_LOAD * 1000)
    yield page
    # 不需要手动关闭 page（随 context 关闭）


# ==================== 关键字库 Fixture ====================

@pytest.fixture(scope="function")
def kw(page: Page) -> DoubanKeywords:
    """
    关键字库 Fixture
    每个用例获得一个初始化好的关键字库实例
    用例中直接使用 kw.xxx() 调用关键字
    """
    return DoubanKeywords(page)


# ==================== 失败自动截图 Hook ====================

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[Any]) -> Generator[None, None, None]:
    """
    失败自动截图 Hook
    当测试失败时，自动截取当前页面的屏幕截图
    保存到 reports/screenshots/ 目录下
    """
    outcome: Any = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        # 尝试获取 page fixture 来截图
        try:
            funcargs: dict[str, Any] = getattr(item, "funcargs", {})
            page_obj: Any = funcargs.get("page") or funcargs.get("kw", None)
            if hasattr(page_obj, 'page'):
                actual_page: Any = page_obj.page
            else:
                actual_page = page_obj
            
            if actual_page:
                os.makedirs(ScreenshotConfig.SCREENSHOT_DIR, exist_ok=True)
                screenshot_name = f"FAIL_{item.name}"
                filepath = os.path.join(
                    ScreenshotConfig.SCREENSHOT_DIR, f"{screenshot_name}.png"
                )
                actual_page.screenshot(path=filepath, full_page=True)
                print(f"\n    [FAILURE SCREENSHOT] {filepath}")
        except Exception as e:
            print(f"\n    [WARN] Failed to take failure screenshot: {e}")


# ==================== YAML 数据加载工具 ====================

@pytest.fixture(scope="module")
def test_data():
    """加载 YAML 测试数据文件"""
    import yaml
    data_path = os.path.join(os.path.dirname(__file__), "data", "test_data.yaml")
    with open(data_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


# ==================== 命令行标记注册 ====================

def pytest_configure(config):
    """注册自定义 pytest 标记"""
    config.addinivalue_line("markers", "smoke: 冒烟测试（核心流程）")
    config.addinivalue_line("markers", "regression: 回归测试")
    config.addinivalue_line("markers", "slow: 耗时较长的测试")
