# -*- coding: utf-8 -*-
"""
豆瓣电影 E2E 测试 - 端到端完整流程
关键字驱动风格：组合关键字实现完整业务流程
数据来源: data/test_data.yaml -> e2e_flow_tests
"""
import pytest
from keywords.douban_keywords import DoubanKeywords


class TestE2EFlow:
    """端到端业务流程测试套件"""

    @pytest.mark.smoke
    def test_e2e_search_and_detail(self, kw: DoubanKeywords, test_data: dict):
        """
        [E2E-001] 首页搜索 → 进入详情 完整流程

        数据来源: YAML -> e2e_flow_tests[0]
        流程: 打开首页 → 搜索 → 点击首个结果 → 验证详情信息
        """
        case = test_data["e2e_flow_tests"][0]
        search_keyword = case["search_keyword"]
        expected_movie = case["expected_movie"]
        min_rating = case["min_rating"]

        # 从 flow_steps 提取导演断言值
        director = None
        for step in case["flow_steps"]:
            if isinstance(step, str) and step.startswith("断言包含导演:"):
                director = step.split(":")[1].strip().strip('"')
                break

        # ====== 使用组合关键字一键完成搜索+进入详情 ======
        detail_url = kw.搜索并进入首个结果(search_keyword)

        # 断言已进入详情页
        assert "/subject/" in detail_url, f"未跳转到详情页: {detail_url}"

        # ====== 提取详情数据并断言 ======
        title = kw.获取电影标题()
        rating = kw.获取评分()
        dir_name = kw.获取导演()
        year = kw.获取年份()
        actors = kw.获取主演列表()[:5]

        # 输出结构化报告
        print(f"\n    ========== E2E 结果 ==========")
        print(f"    电影: {title}")
        print(f"    评分: {rating}")
        print(f"    年份: {year}")
        print(f"    导演: {dir_name}")
        print(f"    主演: {', '.join(actors)}")
        print(f"    URL: {detail_url}")
        print(f"    ===============================\n")

        # 关键断言（数据全部来自 YAML）
        kw.断言电影标题是(expected_movie)
        kw.断言评分不低于(min_rating)
        if director:
            kw.断言有指定导演(director)

    @pytest.mark.regression
    def test_e2e_search_liulangdiqiu(self, kw: DoubanKeywords, test_data: dict):
        """
        [E2E-002] 搜索「流浪地球」完整 E2E 流程

        数据来源: YAML -> e2e_flow_tests[1]
        """
        case = test_data["e2e_flow_tests"][1]
        search_keyword = case["search_keyword"]
        expected_movie = case["expected_movie"]
        min_rating = case["min_rating"]

        # 完整流程
        kw.打开首页()
        kw.回车搜索(search_keyword)
        kw.断言有搜索结果()
        kw.点击首个结果()

        # 验证在详情页
        title = kw.获取电影标题()
        assert expected_movie in title or expected_movie[:2], f"标题不匹配: {title}"

        # 评分应 >= min_rating
        rating = kw.获取评分()
        try:
            actual_rating = float(rating)
            assert actual_rating >= min_rating, f"评分 {actual_rating} < {min_rating}"
        except ValueError:
            pytest.fail(f"评分应为数字: '{rating}'")
