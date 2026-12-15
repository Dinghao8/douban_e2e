# -*- coding: utf-8 -*-
"""
豆瓣电影详情页 - Page Object
URL: https://movie.douban.com/subject/{id}/
覆盖: 电影标题、评分、导演演员、简介等
"""
from playwright.sync_api import Page
from pages.base_page import BasePage


class MovieDetailPage(BasePage):
    """电影详情页面对象"""

    def __init__(self, page: Page):
        super().__init__(page)
        
        # ==================== 元素定位器（通过 evaluate 获取） ====================
        # 注意：豆瓣使用 Microdata 属性 (property="v:xxx")
        # Playwright 1.40 的 query_selector 不支持含冒号的属性选择器
        # 所以使用 JS evaluate 方式获取

    # ==================== 页面操作方法（全部通过 JS evaluate） ====================

    def open_movie(self, movie_id: str) -> None:
        """
        打开指定电影的详情页 [关键字: 打开电影详情]
        
        Args:
            movie_id: 豆瓣电影 ID，如 "1291546"（霸王别姬）
        """
        url = f"https://movie.douban.com/subject/{movie_id}/"
        self.page.goto(url, timeout=self.timeout.PAGE_LOAD * 1000)
        # 关键：等待网络空闲 + 额外等待JS渲染
        self.page.wait_for_load_state("networkidle", timeout=self.timeout.PAGE_LOAD * 1000)
        # 等待核心内容渲染（豆瓣是SPA/动态加载）
        try:
            self.page.wait_for_selector("#content h1", timeout=15000)
        except Exception:
            pass  # 如果超时也继续
        self.wait_a_moment(2)

    def get_title(self) -> str:
        """获取电影标题 [关键字: 获取标题]"""
        return self.get_text_by_evaluate(
            "document.querySelector('#content h1 > span')?.textContent?.trim()"
        ) or ""

    def get_year(self) -> str:
        """获取上映年份 [关键字: 获取年份]"""
        return self.get_text_by_evaluate(
            "document.querySelector('#content h1 > span.year')?.textContent?.trim()"
        ) or ""

    def get_rating(self) -> str:
        """获取评分数字 [关键字: 获取评分]"""
        return self.get_text_by_evaluate(
            "document.querySelector('strong.ll.rating_num')?.textContent?.trim()"
        ) or ""

    def get_vote_count(self) -> str:
        """获取评分人数 [关键字: 获取评分人数]"""
        return self.get_text_by_evaluate(
            "document.querySelector('span[property=\"v:votes\"]')?.textContent?.trim()"
        ) or ""

    def get_info_text(self) -> str:
        """
        获取完整信息区文本（导演、编剧、主演...）[关键字: 获取影片信息]
        
        返回格式如：
        "导演: 陈凯歌\n编剧: 芦苇 / 李碧华\n主演: 张国荣 / 张丰毅 / ..."
        """
        info = self.get_text_by_evaluate(
            "document.querySelector('#info')?.textContent?.trim()"
        ) or ""
        # 清理多余空白
        import re
        info = re.sub(r'\s+', ' ', info)
        return info

    def get_director(self) -> str:
        """提取导演名字 [关键字: 获取导演]"""
        text = self.get_info_text()
        if "导演:" in text:
            # 取导演行到换行或主演之前的部分
            director_part = text.split("导演:")[1].split("\n")[0]
            # 清理编剧部分
            if "编剧:" in director_part:
                director_part = director_part.split("编剧:")[0].strip()
            return director_part.strip()
        return ""

    def get_actors(self) -> list:
        """提取主演列表 [关键字: 获取主演]"""
        text = self.get_info_text()
        if "主演:" in text:
            actors_str = text.split("主演:")[1].split("\n")[0].strip()
            # 按斜杠分隔
            actors = [a.strip() for a in actors_str.replace("...", "").split("/")]
            return [a for a in actors if a][:10]  # 最多返回 10 个
        return []

    def get_genres(self) -> list:
        """提取类型标签 [关键字: 获取类型]"""
        genres = self.page.evaluate("""() => {
            const els = document.querySelectorAll('#info span[property="v:genre"]');
            return Array.from(els).map(e => e.textContent.trim());
        }""")
        return genres or []

    # ==================== 断言方法 ====================

    def assert_title_is(self, expected_title: str) -> None:
        """断言电影标题匹配"""
        actual = self.get_title()
        assert expected_title in actual, (
            f"[ASSERT FAIL] Title mismatch\n"
            f"  Expected: '{expected_title}'\n"
            f"  Actual: '{actual}'"
        )

    def assert_rating_above(self, min_rating: float) -> None:
        """断言评分高于指定值"""
        rating_str = self.get_rating()
        try:
            rating = float(rating_str)
            assert rating >= min_rating, (
                f"[ASSERT FAIL] Rating {rating} < {min_rating}"
            )
        except ValueError:
            raise AssertionError(f"[ASSERT FAIL] Cannot parse rating: '{rating_str}'")

    def assert_has_director(self, name: str) -> None:
        """断言包含指定导演"""
        director = self.get_director()
        assert name in director, (
            f"[ASSERT FAIL] Director '{name}' not found in '{director}'"
        )
