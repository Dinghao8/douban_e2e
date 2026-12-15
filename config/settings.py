# -*- coding: utf-8 -*-
"""
全局配置文件 - 豆瓣电影 E2E 测试项目
所有 URL、超时、浏览器配置集中管理
"""
import os

# ==================== 基础路径 ====================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")

# ==================== 被测系统配置 ====================
class DoubanConfig:
    """豆瓣电影站点的配置"""
    BASE_URL = "https://movie.douban.com"
    SEARCH_URL = "https://search.douban.com/movie/subject_search"
    
    # 首页关键路径
    PATH_HOME = "/"
    
    # 示例电影详情（霸王别姬）
    SAMPLE_MOVIE_ID = "1291546"
    SAMPLE_MOVIE_URL = f"{BASE_URL}/subject/{SAMPLE_MOVIE_ID}/"


# ==================== 浏览器配置 ====================
class BrowserConfig:
    """Playwright 浏览器启动参数"""
    
    # 使用本地预装的 Chromium 1200
    CHROMIUM_PATH = r"C:\Users\Higher\AppData\Local\ms-playwright\chromium-1200\chrome-win64\chrome.exe"
    
    HEADLESS = True          # 设为 False 可看到浏览器操作
    VIEWPORT_WIDTH = 1280
    VIEWPORT_HEIGHT = 800
    
    # 默认 User-Agent
    USER_AGENT = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
    
    LOCALE = "zh-CN"
    TIMEZONE_ID = "Asia/Shanghai"
    IGNORE_HTTPS_ERRORS = True


# ==================== 等待超时 ====================
class TimeoutConfig:
    """各类等待时间配置（秒）"""
    PAGE_LOAD = 30          # 页面加载超时
    ELEMENT_WAIT = 10       # 元素出现等待
    ACTION_WAIT = 3         # 操作后等待（如搜索后等结果加载）
    SHORT_WAIT = 1          # 短暂等待（动画过渡）


# ==================== 截图配置 ====================
class ScreenshotConfig:
    """截图相关配置"""
    SCREENSHOT_DIR = os.path.join(REPORTS_DIR, "screenshots")
    FULL_PAGE = False       # 是否截全屏
    ON_FAILURE = True       # 失败时自动截图
