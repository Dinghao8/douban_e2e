# -*- coding: utf-8 -*-
"""
豆瓣电影搜索结果页 - Page Object
URL: https://search.douban.com/movie/subject_search
覆盖: 搜索结果列表、电影条目、分页
"""
from playwright.sync_api import Page
from pages.base_page import BasePage


class SearchPage(BasePage):
    """搜索结果页面对象"""

    def __init__(self, page: Page):
        super().__init__(page)
        self.base_url = "https://search.douban.com/movie/subject_search"
        
        # ==================== 元素定位器 ====================
        # 搜索结果容器（通过 JS 获取，因页面结构动态变化）
        self.RESULT_LIST = ".result-list"           # 结果列表容器
        
        # 结果项内的关键元素
        self.RESULT_ITEMS = "div.result"            # 单个结果项
        self.RESULT_TITLE = ".result h3 > a"        # 电影标题链接
        self.RESULT_POSTER = ".result .pic img"     # 海报图片
        self.RESULT_RATING = ".rating_nums"          # 评分数字

    # ==================== 页面操作方法 ====================

    def get_search_results_count(self) -> int:
        """
        获取搜索结果数量 [关键字: 获取结果数量]
        
        通过多种策略尝试获取（兼容豆瓣不同版本的结构）
        """
        count = self.page.evaluate("""() => {
            // 策略1: 豆瓣搜索结果页的标准结构
            let items = document.querySelectorAll('.result-list .item');
            if (items.length > 0) return items.length;
            
            // 策略2: 直接在 content 区域找
            items = document.querySelectorAll('.content .result, .content > div.result-item');
            if (items.length > 0) return items.length;
            
            // 策略3: 找所有包含 subject 链接的结果项
            items = document.querySelectorAll('div[class*="result"], div[class*="item"]');
            // 过滤：至少包含一个 /subject/ 链接的才是电影结果
            const movieItems = Array.from(items).filter(div => {
                return div.querySelector('a[href*="/subject/"]');
            });
            if (movieItems.length > 0) return movieItems.length;
            
            // 策略4: 统计 h3 > a[href*="/subject/"] 的数量
            const links = document.querySelectorAll('h3 > a[href*="/subject/"]');
            return links.length;
        }""")
        return count if count else 0

    def get_first_result_title(self) -> str:
        """获取第一个结果的标题文本 [关键字: 获取首个结果标题]"""
        title = self.page.evaluate("""() => {
            const link = document.querySelector('h3 > a[href*="/subject/"], .result h3 a, .item h3 a');
            return link ? link.textContent.trim() : '';
        }""") or ""
        return title

    def get_first_result_link(self) -> str:
        """获取第一个电影详情链接 [关键字: 获取首个结果链接]"""
        href = self.page.evaluate("""() => {
            const link = document.querySelector('h3 > a[href*="/subject/"], .result h3 a, .item h3 a');
            return link ? link.href : '';
        }""") or ""
        return href

    def click_first_result(self) -> None:
        """点击第一个搜索结果进入详情 [关键字: 点击首个结果]"""
        # 使用更健壮的 JS 选择器
        clicked = self.page.evaluate("""() => {
            const link = document.querySelector('h3 > a[href*="/subject/"], .result h3 a, .item h3 a');
            if (link) { link.click(); return true; }
            return false;
        }""")
        if not clicked:
            # fallback: 用 Playwright locator
            self.page.locator('h3 >> a[href*="/subject/"]').first.click()
        self.wait_a_moment(self.timeout.ACTION_WAIT)

    def click_result_by_index(self, index: int = 0) -> None:
        """按索引点击第 N 个搜索结果 [关键字: 按索引点结果]"""
        js = f"""() => {{
            const links = document.querySelectorAll('h3 > a[href*="/subject/"]');
            if (links[{index}]) links[{index}].click();
        }}"""
        self.page.evaluate(js)
        self.wait_a_moment(self.timeout.ACTION_WAIT)

    def has_search_results(self) -> bool:
        """检查是否有搜索结果 [关键字: 有结果断言]"""
        return self.get_search_results_count() > 0

    def get_all_result_titles(self, limit: int = 10) -> list:
        """获取所有结果的电影标题列表 [关键字: 获取所有结果]"""
        titles = self.page.evaluate(f"""(limit) => {{
            const links = Array.from(document.querySelectorAll('h3 > a[href*="/subject/"]'));
            return links.slice(0, limit).map(a => a.textContent.trim());
        }}""", limit)
        return titles or []
