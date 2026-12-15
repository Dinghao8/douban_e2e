# -*- coding: utf-8 -*-
"""
BasePage 基类 - Playwright 版
所有页面对象的父类，封装公共操作方法
遵循 POM 模式：元素定位与操作方法分离
"""
from typing import Any, Optional
import os
import time
from playwright.sync_api import Page, Locator, expect
from config.settings import TimeoutConfig, ScreenshotConfig


class BasePage:
    """
    页面基类
    
    所有页面对象继承此类，获得：
    - 统一的元素等待策略
    - 通用操作方法（点击、输入、获取文本等）
    - 失败自动截图
    - 日志记录
    """
    
    def __init__(self, page: Page):
        self.page = page
        self.timeout = TimeoutConfig
        self.screenshot_config = ScreenshotConfig
    
    # ==================== 导航方法 ====================
    
    def navigate(self, url: str) -> None:
        """导航到指定 URL，等待页面加载完成"""
        self.page.goto(url, timeout=self.timeout.PAGE_LOAD * 1000)
        self.page.wait_for_load_state("domcontentloaded")
    
    def go_back(self) -> None:
        """浏览器后退"""
        self.page.go_back()
    
    # ==================== 元素等待 ====================
    
    def wait_for_element_visible(self, selector: str, timeout: Optional[int] = None) -> Locator:
        """等待元素可见并返回 Locator 对象"""
        t = timeout if timeout is not None else self.timeout.ELEMENT_WAIT
        locator = self.page.locator(selector).first
        locator.wait_for(state="visible", timeout=t * 1000)
        return locator
    
    def wait_for_element_clickable(self, selector: str, timeout: Optional[int] = None) -> Locator:
        """等待元素可点击"""
        t = timeout if timeout is not None else self.timeout.ELEMENT_WAIT
        locator = self.page.locator(selector).first
        locator.wait_for(state="attached", timeout=t * 1000)
        return locator
    
    def wait_for_text_present(self, text: str, timeout: Optional[int] = None) -> bool:
        """等待页面上出现指定文本"""
        t = timeout if timeout is not None else self.timeout.ELEMENT_WAIT
        try:
            expect(self.page.get_by_text(text, exact=False)).to_be_visible(timeout=t * 1000)
            return True
        except Exception:
            return False
    
    # ==================== 核心操作方法（关键字） ====================
    
    def click(self, selector: str, description: str = "") -> bool:
        """
        点击元素 [关键字: 点击]
        
        Args:
            selector: CSS/XPath/Text 选择器
            description: 操作描述（用于日志）
        
        Returns:
            是否成功
        """
        desc = description or f"click({selector})"
        try:
            locator = self.wait_for_element_clickable(selector)
            locator.click()
            return True
        except Exception as e:
            print(f"    [CLICK FAIL] {desc} -> {e}")
            self.screenshot(f"fail_click_{description or 'unknown'}")
            raise
    
    def input_text(self, selector: str, text: str, description: str = "") -> bool:
        """
        输入文字到输入框 [关键字: 输入]
        
        先清空再输入
        
        Args:
            selector: 输入框选择器
            text: 要输入的文字
            description: 操作描述
        """
        desc = description or f"input({selector}, {text})"
        try:
            locator = self.wait_for_element_visible(selector)
            locator.fill(text)
            return True
        except Exception as e:
            print(f"    [INPUT FAIL] {desc} -> {e}")
            self.screenshot(f"fail_input_{description or 'unknown'}")
            raise
    
    def press_enter(self, selector: str = "", description: str = "") -> None:
        """
        按下回车键 [关键字: 按回车]
        
        如果提供了选择器，先聚焦到该元素
        """
        if selector:
            locator = self.wait_for_element_visible(selector)
            locator.press("Enter")
        else:
            self.page.keyboard.press("Enter")
    
    def get_text(self, selector: str, description: str = "") -> str:
        """
        获取元素文本内容 [关键字: 获取文本]"""
        locator = self.wait_for_element_visible(selector)
        return locator.inner_text().strip()
    
    def get_text_by_evaluate(self, js_expr: str) -> Any:
        """
        通过 JavaScript 表达式获取文本
        用于处理含特殊字符的属性选择器 (property=v:xxx 等)
        
        Args:
            js_expr: 如 'document.querySelector("#info")?.textContent'
        """
        return self.page.evaluate(js_expr)
    
    # ==================== 断言关键字 ====================
    
    def assert_text_contains(self, selector: str, expected_text: str,
                              description: str = "") -> None:
        """
        断言元素文本包含指定文字 [关键字: 文本包含断言]"""
        actual = self.get_text(selector)
        assert expected_text in actual, (
            f"[ASSERT FAIL] {description}\n"
            f"  Expected to contain: '{expected_text}'\n"
            f"  Actual: '{actual}'"
        )
    
    def assert_text_equals(self, selector: str, expected_text: str,
                            description: str = "") -> None:
        """
        断言元素文本等于指定值 [关键字: 文本等价断言]"""
        actual = self.get_text(selector)
        assert actual.strip() == expected_text.strip(), (
            f"[ASSERT FAIL] {description}\n"
            f"  Expected: '{expected_text}'\n"
            f"  Actual: '{actual}'"
        )
    
    def assert_element_visible(self, selector: str, 
                                description: str = "") -> None:
        """
        断言元素可见 [关键字: 可见断言]"""
        locator = self.page.locator(selector).first
        expect(locator).to_be_visible(timeout=self.timeout.ELEMENT_WAIT * 1000)
    
    def assert_page_title_contains(self, title_part: str) -> None:
        """
        断言页面标题包含指定文字 [关键字: 标题包含断言]"""
        expect(self.page).to_have_title(title_part)
    
    def assert_url_contains(self, url_part: str) -> None:
        """断言当前 URL 包含指定路径 [关键字: URL 包含断言]"""
        assert url_part in self.page.url, (
            f"[ASSERT FAIL] URL should contain '{url_part}', "
            f"but got: '{self.page.url}'"
        )
    
    # ==================== 截图方法 ====================
    
    def screenshot(self, filename: str = "screenshot", full_page: bool = False) -> str:
        """
        截图并保存到 reports/screenshots/ 目录
        
        Args:
            filename: 文件名（不含路径和后缀）
            full_page: 是否截全屏
        
        Returns:
            保存的文件完整路径
        """
        os.makedirs(self.screenshot_config.SCREENSHOT_DIR, exist_ok=True)
        filepath = os.path.join(
            self.screenshot_config.SCREENSHOT_DIR, f"{filename}.png"
        )
        self.page.screenshot(path=filepath, full_page=full_page or self.screenshot_config.FULL_PAGE)
        print(f"    [SCREENSHOT] {filepath}")
        return filepath
    
    # ==================== 辅助方法 ====================
    
    def wait_a_moment(self, seconds: Optional[int] = None) -> None:
        """短暂等待（用于动画过渡或异步加载）"""
        time.sleep(seconds if seconds is not None else self.timeout.SHORT_WAIT)
    
    def scroll_to_bottom(self) -> None:
        """滚动到页面底部"""
        self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    
    def get_current_url(self) -> str:
        """获取当前页面 URL"""
        return self.page.url
