# -*- coding: utf-8 -*-
"""
MediaCrawler REST API 服务
供其他服务（如Java后端）调用
"""

import asyncio
import sys
from pathlib import Path
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 添加项目路径
project_root = Path(__file__).resolve().parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import config
from database import db
from main import CrawlerFactory
from var import crawler_type_var

app = FastAPI(
    title="MediaCrawler API",
    description="爬虫服务 API",
    version="1.0.0"
)


# ==================== 数据模型 ====================

class CrawlRequest(BaseModel):
    """爬取请求"""
    platform: str  # xhs|dy|ks|bili|wb|tieba|zhihu
    keywords: str
    crawler_type: str = "search"  # search|detail|creator
    max_notes: int = 20
    get_comments: bool = False


class CrawlResponse(BaseModel):
    """爬取响应"""
    status: str  # success|error
    platform: str
    keywords: str
    timestamp: str
    message: Optional[str] = None
    error: Optional[str] = None


# ==================== 健康检查 ====================

@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "MediaCrawler API"
    }


# ==================== 爬虫 API ====================

@app.post("/api/v1/crawl", response_model=CrawlResponse)
async def crawl(request: CrawlRequest, background_tasks: BackgroundTasks):
    """
    爬取单个平台

    支持的平台:
    - xhs: 小红书
    - dy: 抖音
    - ks: 快手
    - bili: B站
    - wb: 微博
    - tieba: 百度贴吧
    - zhihu: 知乎

    爬取类型:
    - search: 关键词搜索
    - detail: 帖子详情
    - creator: 创作者主页
    """
    try:
        logger.info(f"收到爬取请求: {request.platform} - {request.keywords}")

        # 验证平台
        supported_platforms = ["xhs", "dy", "ks", "bili", "wb", "tieba", "zhihu"]
        if request.platform not in supported_platforms:
            raise ValueError(f"不支持的平台: {request.platform}")

        # 配置爬虫参数
        config.PLATFORM = request.platform
        config.KEYWORDS = request.keywords
        config.CRAWLER_TYPE = request.crawler_type
        config.CRAWLER_MAX_NOTES_COUNT = request.max_notes
        config.ENABLE_GET_COMMENTS = request.get_comments
        config.SAVE_DATA_OPTION = "db"  # 保存到MySQL

        # 创建爬虫实例
        crawler = CrawlerFactory.create_crawler(platform=request.platform)
        crawler_type_var.set(request.crawler_type)

        # 执行爬取
        await crawler.start()

        logger.info(f"{request.platform} 爬取完成")

        return CrawlResponse(
            status="success",
            platform=request.platform,
            keywords=request.keywords,
            timestamp=datetime.now().isoformat(),
            message=f"成功爬取 {request.platform}"
        )

    except Exception as e:
        logger.error(f"爬取失败: {e}")
        return CrawlResponse(
            status="error",
            platform=request.platform,
            keywords=request.keywords,
            timestamp=datetime.now().isoformat(),
            error=str(e)
        )


# ==================== 信息 API ====================

@app.get("/api/v1/platforms")
async def get_supported_platforms():
    """获取支持的平台列表"""
    return {
        "platforms": {
            "xhs": "小红书",
            "dy": "抖音",
            "ks": "快手",
            "bili": "B站",
            "wb": "微博",
            "tieba": "百度贴吧",
            "zhihu": "知乎"
        }
    }


@app.get("/api/v1/crawler-types")
async def get_crawler_types():
    """获取支持的爬取类型"""
    return {
        "types": {
            "search": "关键词搜索",
            "detail": "帖子详情",
            "creator": "创作者主页"
        }
    }


# ==================== 错误处理 ====================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """HTTP异常处理"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status": "error",
            "error": exc.detail,
            "timestamp": datetime.now().isoformat()
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """通用异常处理"""
    logger.error(f"未处理的异常: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "error": "内部服务器错误",
            "timestamp": datetime.now().isoformat()
        }
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
