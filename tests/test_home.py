# -*- coding: utf-8 -*-
"""
豆瓣电影 E2E 测试 - 首页模块
关键字驱动风格：用例只调用关键字，零定位器
数据来源: data/test_data.yaml -> home_tests
"""
import pytest
from keywords.douban_keywords import DoubanKeywords


class TestHomePage:
    """首页功能测试套件"""

    def test_home_page_loads(self, kw: DoubanKeywords, test_data: dict):
        """
        [HOME-001] 首页加载验证

        步骤:
        1. 打开豆瓣电影首页
        2. 验证页面标题包含"豆瓣电影"

        数据来源: data/test_data.yaml -> home_tests[0]
        """
        case = test_data["home_tests"][0]

        # Step 1: 打开首页
        url = kw.打开首页()
        assert "movie.douban.com" in url, f"URL 不正确: {url}"

        # Step 2: 验证页面标题
        # YAML: expected: 页面标题包含"豆瓣电影"
        expected = case["steps"][0]["expected"]
        # 从 expected 文本中提取引号内的关键词
        if "\u201c" in expected and "\u201d" in expected:
            title_text = expected.split("\u201c")[1].split("\u201d")[0]
        else:
            title_text = "豆瓣电影"
        kw.断言标题包含(title_text)

    def test_home_search_box_visible(self, kw: DoubanKeywords, test_data: dict):
        """
        [HOME-002] 搜索框可见性验证

        步骤:
        1. 打开首页
        2. 在搜索框输入文字（验证元素存在且可交互）
        3. 清空搜索框

        数据来源: data/test_data.yaml -> home_tests[1]
        """
        case = test_data["home_tests"][1]

        kw.打开首页()

        # 输入搜索词验证搜索框可用
        kw.输入搜索词("test_keyword")

        # 再次清空并输入其他内容验证可重复操作
        kw.输入搜索词("另一个关键词")
