# -*- coding: utf-8 -*-
"""
豆瓣电影 E2E 测试 - 关键字库
封装所有业务级别的测试关键字
用例通过调用这些关键字来完成测试步骤
"""
from typing import Any
from playwright.sync_api import Page
from pages.home_page import HomePage
from pages.search_page import SearchPage
from pages.movie_detail_page import MovieDetailPage


class DoubanKeywords:
    """
    豆瓣电影测试关键字库
    
    每个方法 = 一个可复用的业务级关键字
    用例代码只需像读句子一样调用：
    
        keywords.打开首页(page)
        keywords.搜索电影(page, "霸王别姬")
        keywords.进入首个结果(page)
        keywords.断言电影评分高于(page, 9.0)
        
    这就是关键字驱动的核心价值：非技术人员也能看懂
    """
    
    def __init__(self, page: Page):
        self.home = HomePage(page)
        self.search = SearchPage(page)
        self.detail = MovieDetailPage(page)
    
    # ==================== 初始化 ====================
    # 页面对象在 __init__ 中直接创建，无需额外调用 init_pages

    # ==================== 导航关键字 ====================
    
    def 打开首页(self) -> str:
        """
        [关键字: 打开首页]
        打开豆瓣电影首页
        
        Returns:
            当前页面 URL
        """
        self.home.open()
        return self.home.get_current_url()
    
    def 进入电影详情(self, movie_id: str = "1291546") -> str:
        """
        [关键字: 进入电影详情]
        通过 ID 直接打开电影详情页
        
        Args:
            movie_id: 豆瓣电影 ID
            
        Returns:
            当前页面 URL
        """
        self.detail.open_movie(movie_id)
        return self.detail.get_current_url()
    
    # ==================== 搜索关键字 ====================
    
    def 输入搜索词(self, keyword: str) -> None:
        """
        [关键字: 输入搜索词]
        在首页搜索框输入关键词但不提交
        """
        self.home.input_search_keyword(keyword)
    
    def 点击搜索按钮(self) -> None:
        """[关键字: 点击搜索按钮]"""
        self.home.click_search_button()
        # 等待跳转到搜索结果页
        self.home.wait_a_moment(3)
    
    def 回车搜索(self, keyword: str) -> None:
        """
        [关键字: 回车搜索]
        输入关键词并按回车执行搜索（一站式）
        """
        self.home.search_by_enter(keyword)
    
    # ==================== 搜索结果关键字 ====================
    
    def 获取结果数量(self) -> int:
        """[关键字: 获取结果数量]"""
        return self.search.get_search_results_count()
    
    def 获取首个结果标题(self) -> str:
        """[关键字: 获取首个结果标题]"""
        return self.search.get_first_result_title()
    
    def 点击首个结果(self) -> None:
        """[关键字: 点击首个结果] 进入电影详情"""
        self.search.click_first_result()
    
    def 点击第N个结果(self, index: int) -> None:
        """[关键字: 点击第N个结果] 从0开始计数"""
        self.search.click_result_by_index(index)
    
    def 有搜索结果(self) -> bool:
        """[关键字: 有搜索结果]"""
        return self.search.has_search_results()
    
    def 获取所有结果标题(self, limit: int = 10) -> list[str]:
        """[关键字: 获取所有结果标题]"""
        return self.search.get_all_result_titles(limit)
    
    # ==================== 电影详情关键字 ====================
    
    def 获取电影标题(self) -> str:
        """[关键字: 获取电影标题]"""
        return self.detail.get_title()
    
    def 获取评分(self) -> str:
        """[关键字: 获取评分]"""
        return self.detail.get_rating()
    
    def 获取年份(self) -> str:
        """[关键字: 获取年份]"""
        return self.detail.get_year()
    
    def 获取导演(self) -> str:
        """[关键字: 获取导演]"""
        return self.detail.get_director()
    
    def 获取主演列表(self) -> list[str]:
        """[关键字: 获取主演列表]"""
        return self.detail.get_actors()
    
    def 获取类型标签(self) -> list[str]:
        """[关键字: 获取类型标签]"""
        return self.detail.get_genres()
    
    def 获取影片信息(self) -> str:
        """[关键字: 获取影片信息] 完整信息区文本"""
        return self.detail.get_info_text()
    
    # ==================== 断言关键字 ====================
    
    def 断言标题包含(self, text: str) -> None:
        """[关键字: 断言标题包含] 页面 title 包含指定文字"""
        self.detail.assert_page_title_contains(text)
    
    def 断言URL包含(self, path: str) -> None:
        """[关键字: 断言URL包含] 当前 URL 包含指定路径"""
        self.detail.assert_url_contains(path)
    
    def 断言电影标题是(self, expected: str) -> None:
        """[关键字: 断言电影标题是]"""
        self.detail.assert_title_is(expected)
    
    def 断言评分不低于(self, min_score: float) -> None:
        """[关键字: 断言评分不低于]"""
        self.detail.assert_rating_above(min_score)
    
    def 断言有指定导演(self, name: str) -> None:
        """[关键字: 断言有指定导演]"""
        self.detail.assert_has_director(name)
    
    def 断言有搜索结果(self) -> None:
        """[关键字: 断言有搜索结果]"""
        count = self.获取结果数量()
        assert count > 0, f"[ASSERT FAIL] Expected results > 0, got {count}"
    
    # ==================== 组合流程关键字（高级用法） ====================
    
    def 搜索并进入首个结果(self, keyword: str) -> str:
        """
        [组合关键字: 搜索并进入首个结果]
        完整的搜索→点击流程
        
        Args:
            keyword: 搜索关键词
            
        Returns:
            详情页 URL
        """
        self.回车搜索(keyword)
        self.断言有搜索结果()  # 无结果时立即失败，避免后续点击报不相关错误
        self.点击首个结果()
        return self.detail.get_current_url()
    
    def 首页搜索电影完整流程(self, keyword: str, 
                                expected_movie: str,
                                min_rating: float = 0.0) -> dict[str, Any]:
        """
        [组合关键字: 首页搜索完整流程]
        从首页到搜索到详情的端到端流程 + 全量断言
        
        Returns:
            包含所有提取信息的字典（用于数据驱动报告）
        """
        result = {}
        
        # Step 1: 打开首页
        url1 = self.打开首页()
        result["首页URL"] = url1
        
        # Step 2: 搜索
        self.回车搜索(keyword)
        count = self.获取结果数量()
        result["结果数量"] = count
        assert count > 0, "搜索无结果"
        
        # Step 3: 进入详情
        first_title = self.获取首个结果标题()
        result["首个结果标题"] = first_title
        self.点击首个结果()
        
        # Step 4: 提取详情信息
        result["电影标题"] = self.获取电影标题()
        result["评分"] = self.获取评分()
        result["年份"] = self.获取年份()
        result["导演"] = self.获取导演()
        result["主演"] = ", ".join(self.获取主演列表()[:5])
        result["当前URL"] = self.detail.get_current_url()
        
        # Step 5: 断言
        if expected_movie:
            self.断言电影标题是(expected_movie)
        if min_rating > 0:
            self.断言评分不低于(min_rating)
        
        return result
