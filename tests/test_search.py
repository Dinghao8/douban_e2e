# -*- coding: utf-8 -*-
"""
豆瓣电影 E2E 测试 - 搜索模块
关键字驱动风格：用例只调用关键字，数据来自 YAML
"""
import pytest
from keywords.douban_keywords import DoubanKeywords


class TestSearch:
    """搜索功能测试套件"""

    @pytest.mark.smoke
    def test_search_bawangbieji(self, kw: DoubanKeywords, test_data: dict):
        """
        [SEARCH-001] 搜索「霸王别姬」验证结果

        数据驱动: search_keyword 来自 YAML -> search_tests[0]
        步骤:
        1. 打开首页
        2. 输入搜索词并回车搜索
        3. 断言有搜索结果返回
        """
        case = test_data["search_tests"][0]
        keyword = case["search_keyword"]

        # Step 1 & 2: 打开首页并搜索
        kw.打开首页()
        kw.回车搜索(keyword)

        # Step 3: 断言有结果
        kw.断言有搜索结果()

        # 额外：打印首个结果标题（便于调试）
        title = kw.获取首个结果标题()
        print(f"\n    [INFO] 首个搜索结果: {title}")

    def test_search_not_exist(self, kw: DoubanKeywords, test_data: dict):
        """
        [SEARCH-002] 搜索不存在的内容验证容错

        数据驱动: search_keyword 来自 YAML -> search_tests[1]
        """
        case = test_data["search_tests"][1]
        keyword = case["search_keyword"]

        kw.打开首页()
        kw.回车搜索(keyword)

        # YAML 中 expect_no_results: true
        count = kw.获取结果数量()
        assert count == 0, f"搜索'{keyword}'不应有结果，但找到 {count} 个"

    @pytest.mark.regression
    def test_search_xiaoshengkesu(self, kw: DoubanKeywords, test_data: dict):
        """
        [SEARCH-003] 搜索「肖申克的救赎」并进入详情

        数据驱动: search_keyword 来自 YAML -> search_tests[2]
        完整流程: 搜索 → 点击结果 → 进入详情页
        """
        case = test_data["search_tests"][2]
        keyword = case["search_keyword"]
        expected_contains = case["expected_movie_contains"]

        # 打开首页 + 搜索
        kw.打开首页()
        kw.回车搜索(keyword)

        # 断言有结果
        count = kw.获取结果数量()
        print(f"\n    [INFO] 找到 {count} 个结果")
        assert count > 0, "搜索应该有结果"

        # 点击第一个结果
        kw.点击首个结果()

        # 验证已进入详情页
        kw.断言URL包含("/subject/")

        # 提取详情信息
        movie_title = kw.获取电影标题()
        rating = kw.获取评分()
        director = kw.获取导演()
        actors = kw.获取主演列表()[:5]

        print(f"\n    [INFO] 电影: {movie_title}")
        print(f"    [INFO] 评分: {rating}")
        print(f"    [INFO] 导演: {director}")
        print(f"    [INFO] 主演: {', '.join(actors)}")

    @pytest.mark.smoke
    def test_search_qianyukunxing(self, kw: DoubanKeywords, test_data: dict):
        """
        [SEARCH-004] 搜索「千与千寻」验证评分

        数据驱动: search_keyword 来自 YAML -> search_tests[3]
        重点: 验证高评分电影的评分信息正确
        """
        case = test_data["search_tests"][3]
        keyword = case["search_keyword"]
        expected_min_rating = case["min_rating"]

        kw.打开首页()
        kw.回车搜索(keyword)
        kw.断言有搜索结果()
        kw.点击首个结果()

        rating_str = kw.获取评分()
        try:
            actual_rating = float(rating_str)
            assert actual_rating >= expected_min_rating, (
                f"'{keyword}' 评分 {actual_rating} < 预期 {expected_min_rating}"
            )
        except ValueError:
            pytest.fail(f"无法解析评分值: '{rating_str}'")
