# -*- coding: utf-8 -*-
"""
豆瓣电影首页 - Page Object
URL: https://movie.douban.com
覆盖: 导航栏、搜索框、正在热映区、热门电影列表
"""
from playwright.sync_api import Page
from pages.base_page import BasePage


class HomePage(BasePage):
    """豆瓣电影首页页面对象"""

    def __init__(self, page: Page):
        super().__init__(page)
        self.url = "https://movie.douban.com"
        
        # ==================== 元素定位器 ====================
        # 搜索区域
        self.SEARCH_INPUT = "#inp-query"          # 搜索输入框
        self.SEARCH_BTN = ".inp-btn"              # 搜索按钮
        
        # 导航栏
        self.NAV_MOVIE_PICK = 'nav a:text("选电影")'   # 选电影导航
        self.NAV_RANKING = 'nav a:text("排行榜")'      # 排行榜导航
        self.NAV_REVIEWS = 'nav a:text("影评")'         # 影评导航
        
        # 正在热映区域
        self.HOT_SHOWING_TITLE = "h2:has-text('正在热映')"
        self.HOT_MOVIE_CARDS = ".list .item"             # 热映电影卡片
        
        # 最近热门电影区域  
        self.HOT_MOVIES_SECTION = "h2:has-text('最近热门')"
        
        # 分类筛选标签（热门/最新/豆瓣高分...）
        self.CATEGORY_TAGS = ".tags-on-hot a"

    # ==================== 页面操作方法 ====================

    def open(self) -> None:
        """打开首页 [关键字: 打开首页]"""
        self.navigate(self.url)

    def input_search_keyword(self, keyword: str) -> None:
        """
        在搜索框中输入关键词 [关键字: 输入搜索词]
        
        Args:
            keyword: 搜索关键词，如 "霸王别姬"
        """
        self.input_text(self.SEARCH_INPUT, keyword, description="搜索框")

    def click_search_button(self) -> None:
        """点击搜索按钮 [关键字: 点击搜索]"""
        self.click(self.SEARCH_BTN, description="搜索按钮")

    def search_by_enter(self, keyword: str) -> None:
        """
        输入关键词并回车搜索 [关键字: 回车搜索]
        
        一站式操作：输入 + 回车
        """
        self.input_search_keyword(keyword)
        self.press_enter(self.SEARCH_INPUT, description="搜索框")
        # 等待跳转到搜索结果页（关键：等待URL变化或结果加载）
        self.page.wait_for_load_state("networkidle", timeout=15000)
        self.wait_a_moment(3)  # 额外等待渲染

    def get_hot_movie_titles(self, limit: int = 10) -> list:
        """
        获取正在热映的电影标题列表 [关键字: 获取热映电影]
        
        Returns:
            电影标题列表
        """
        titles = []
        cards = self.page.locator(".list .item .title").all()
        for card in cards[:limit]:
            try:
                titles.append(card.inner_text().strip())
            except Exception:
                pass
        return titles

    def is_hot_showing_visible(self) -> bool:
        """检查「正在热映」区域是否可见"""
        try:
            locator = self.page.locator(self.HOT_SHOWING_TITLE).first
            locator.wait_for(state="visible", timeout=3000)
            return True
        except Exception:
            return False

    def click_nav_item(self, nav_name: str) -> None:
        """
        点击导航项 [关键字: 点击导航]
        
        Args:
            nav_name: 导航名称，如 "选电影", "排行榜"
        """
        selector = f'nav a:text("{nav_name}")'
        self.click(selector, description=f"导航-{nav_name}")
