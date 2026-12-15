# -*- coding: utf-8 -*-
"""
豆瓣电影 E2E 测试 - 电影详情模块
关键字驱动风格：直接调用关键字，数据来自 YAML -> detail_tests
"""
import pytest
from keywords.douban_keywords import DoubanKeywords


class TestMovieDetail:
    """电影详情页测试套件"""

    @pytest.mark.smoke
    def test_bawangbieji_detail(self, kw: DoubanKeywords, test_data: dict):
        """
        [DETAIL-001] 霸王别姬详情信息完整性

        数据来源: YAML -> detail_tests[0]
        """
        case = test_data["detail_tests"][0]
        movie_id = case["movie_id"]
        movie_name = case["movie_name"]
        min_rating = case["min_rating"]
        director = case["director"]

        # 打开详情页
        kw.进入电影详情(movie_id)

        # 提取并断言各项信息
        title = kw.获取电影标题()
        print(f"\n    [INFO] 标题: {title}")
        kw.断言电影标题是(movie_name)

        rating = kw.获取评分()
        print(f"    [INFO] 评分: {rating}")
        kw.断言评分不低于(min_rating)

        dir_name = kw.获取导演()
        print(f"    [INFO] 导演: {dir_name}")
        kw.断言有指定导演(director)

        year = kw.获取年份()
        print(f"    [INFO] 年份: {year}")

        actors = kw.获取主演列表()
        print(f"    [INFO] 主演前3: {', '.join(actors[:3])}")
        assert len(actors) > 0, "应有主演信息"

    @pytest.mark.regression
    def test_xiaoshengkesu_detail(self, kw: DoubanKeywords, test_data: dict):
        """
        [DETAIL-002] 肖申克的救赎详情验证

        数据来源: YAML -> detail_tests[1]
        """
        case = test_data["detail_tests"][1]
        movie_id = case["movie_id"]
        min_rating = case["min_rating"]

        kw.进入电影详情(movie_id)

        title = kw.获取电影标题()
        expected_title = case["movie_name"]
        assert expected_title[:2] in title, f"标题应含'{expected_title[:2]}': {title}"

        rating_str = kw.获取评分()
        rating = float(rating_str)
        assert rating >= min_rating, f"评分 {rating} < {min_rating}"

        director = kw.获取导演()
        print(f"\n    [INFO] {title} | {rating} | 导演:{director}")

    def test_qianyukunxing_detail(self, kw: DoubanKeywords, test_data: dict):
        """
        [DETAIL-003] 千与千寻动画电影详情

        数据来源: YAML -> detail_tests[2]
        """
        case = test_data["detail_tests"][2]
        movie_id = case["movie_id"]
        movie_name = case["movie_name"]
        director = case["director"]

        kw.进入电影详情(movie_id)

        title = kw.获取电影标题()
        assert movie_name in title

        dir_name = kw.获取导演()
        assert director in dir_name, f"导演应为{director}: {dir_name}"

        genres = kw.获取类型标签()
        print(f"\n    [INFO] 类型标签: {genres}")
        assert len(genres) > 0, "应有类型信息"
