# -*- coding: utf-8 -*-
"""
MindSpider 后端 API
"""

import asyncio
import sys
import os
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import logging

# 加载 .env 文件
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)

# 导入数据处理模块
from data_processor import DataPreprocessor, SentimentAnalyzer, DataAggregator
from ai_integration import router as ai_router
from auto_processor import get_crawl_hook, trigger_auto_processing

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
from database.db_session import get_session

app = FastAPI(
    title="MindSpider API",
    description="舆情爬虫系统 API",
    version="1.0.0"
)

# 添加 CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 包含 AI 集成路由
app.include_router(ai_router)


# ==================== 静态文件服务 ====================

@app.get("/")
async def root():
    """返回前端页面"""
    return FileResponse("index.html")


@app.get("/index.html")
async def get_index():
    """返回前端页面"""
    return FileResponse("index.html")


# ==================== 数据模型 ====================

class CrawlRequest(BaseModel):
    """爬取请求"""
    platform: str
    keywords: str
    crawler_type: str = "search"
    max_notes: int = 20
    get_comments: bool = False


class CrawlResponse(BaseModel):
    """爬取响应"""
    status: str
    platform: str
    keywords: str
    timestamp: str
    message: Optional[str] = None
    error: Optional[str] = None


class WeiboNote(BaseModel):
    """微博笔记"""
    id: Optional[int] = None
    note_id: str
    content: str
    nickname: str
    liked_count: int
    comments_count: int
    shared_count: int
    create_time: str
    url: str


class DouyinVideo(BaseModel):
    """抖音视频"""
    id: Optional[int] = None
    video_id: str
    title: str
    nickname: str
    liked_count: int
    comments_count: int
    share_count: int
    create_time: str
    url: str


# ==================== 健康检查 ====================

@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "MindSpider API"
    }


# ==================== 爬虫 API ====================

@app.post("/api/v1/crawl")
async def crawl(request: CrawlRequest, background_tasks: BackgroundTasks):
    """
    启动爬取任务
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
        config.SAVE_DATA_OPTION = "db"

        # 创建爬虫实例
        crawler = CrawlerFactory.create_crawler(platform=request.platform)
        crawler_type_var.set(request.crawler_type)

        # 后台执行爬取，并在完成后自动处理数据
        background_tasks.add_task(
            _crawl_and_process,
            crawler=crawler,
            platform=request.platform,
            keyword=request.keywords
        )

        return {
            "status": "started",
            "platform": request.platform,
            "keywords": request.keywords,
            "timestamp": datetime.now().isoformat(),
            "message": "爬取任务已启动，完成后将自动处理数据"
        }

    except Exception as e:
        logger.error(f"爬取失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


async def _crawl_and_process(crawler, platform: str, keyword: str):
    """
    爬取并自动处理数据
    """
    try:
        logger.info(f"开始爬取: {platform} - {keyword}")

        # 执行爬取
        await crawler.start()

        logger.info(f"爬取完成: {platform} - {keyword}")

        # 从数据库获取刚爬取的数据
        async with get_session() as session:
            if platform == "weibo":
                from database.models import WeiboNote
                from sqlalchemy import select, desc

                query = select(WeiboNote).where(
                    WeiboNote.source_keyword == keyword
                ).order_by(desc(WeiboNote.create_time)).limit(100)

                result = await session.execute(query)
                raw_data = result.scalars().all()

                data_list = [
                    {
                        "note_id": item.note_id,
                        "nickname": item.nickname,
                        "content": item.content,
                        "liked_count": item.liked_count,
                        "comments_count": item.comments_count,
                        "shared_count": item.shared_count,
                        "create_time": item.create_time,
                        "note_url": item.note_url,
                    }
                    for item in raw_data
                ]
            else:
                data_list = []

        # 自动处理数据
        if data_list:
            logger.info(f"开始自动处理数据，共 {len(data_list)} 条")
            result = await trigger_auto_processing(
                platform=platform,
                keyword=keyword,
                raw_data=data_list,
                analysis_types=["summary", "sentiment", "trend"]
            )
            logger.info(f"✓ 数据处理完成: {result['status']}")
        else:
            logger.warning(f"未获取到爬取数据")

    except Exception as e:
        logger.error(f"爬取和处理失败: {e}")


# ==================== 自动处理管理 API ====================

@app.get("/api/v1/auto-process/queue")
async def get_processing_queue():
    """
    获取自动处理队列状态
    """
    try:
        hook = get_crawl_hook()
        queue_status = hook.get_queue_status()

        return {
            "status": "success",
            "queue": queue_status
        }
    except Exception as e:
        logger.error(f"获取队列状态失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/auto-process/trigger")
async def trigger_processing(request: CrawlRequest):
    """
    手动触发自动数据处理

    用于在已有爬取数据的情况下，手动触发数据处理
    """
    try:
        logger.info(f"手动触发数据处理: {request.platform} - {request.keywords}")

        # 从数据库获取数据
        async with get_session() as session:
            if request.platform == "weibo":
                from database.models import WeiboNote
                from sqlalchemy import select, desc

                query = select(WeiboNote).where(
                    WeiboNote.content.like(f"%{request.keywords}%")
                ).order_by(desc(WeiboNote.create_time)).limit(request.max_notes)

                result = await session.execute(query)
                raw_data = result.scalars().all()

                data_list = [
                    {
                        "note_id": item.note_id,
                        "nickname": item.nickname,
                        "content": item.content,
                        "liked_count": item.liked_count,
                        "comments_count": item.comments_count,
                        "shared_count": item.shared_count,
                        "create_time": item.create_time,
                        "note_url": item.note_url,
                    }
                    for item in raw_data
                ]
            else:
                data_list = []

        if not data_list:
            raise ValueError(f"未找到关键词 '{request.keywords}' 的数据")

        # 触发自动处理
        result = await trigger_auto_processing(
            platform=request.platform,
            keyword=request.keywords,
            raw_data=data_list,
            analysis_types=["summary", "sentiment", "trend"]
        )

        return {
            "status": "success",
            "platform": request.platform,
            "keyword": request.keywords,
            "data_count": len(data_list),
            "processing_result": result
        }

    except Exception as e:
        logger.error(f"手动触发处理失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/auto-process/task/{task_id}")
async def get_task_result(task_id: int):
    """
    获取特定任务的处理结果
    """
    try:
        hook = get_crawl_hook()
        task = hook.get_task_result(task_id)

        if task is None:
            raise ValueError(f"任务 {task_id} 不存在")

        return {
            "status": "success",
            "task": task
        }
    except Exception as e:
        logger.error(f"获取任务结果失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== 数据查询 API ====================

@app.get("/api/v1/weibo/notes")
async def get_weibo_notes(
    keyword: Optional[str] = None,
    limit: int = 20,
    offset: int = 0
):
    """
    获取微博笔记列表
    """
    try:
        async with get_session() as session:
            from database.models import WeiboNote as WeiboNoteModel
            from sqlalchemy import select, desc

            query = select(WeiboNoteModel)

            if keyword:
                query = query.where(WeiboNoteModel.content.like(f"%{keyword}%"))

            query = query.order_by(desc(WeiboNoteModel.create_time)).limit(limit).offset(offset)

            result = await session.execute(query)
            notes = result.scalars().all()

            return {
                "status": "success",
                "data": [
                    {
                        "id": note.id,
                        "note_id": note.note_id,
                        "content": note.content,
                        "nickname": note.nickname,
                        "liked_count": note.liked_count,
                        "comments_count": note.comments_count,
                        "shared_count": note.shared_count,
                        "create_time": note.create_time,
                        "url": note.note_url
                    }
                    for note in notes
                ],
                "total": len(notes)
            }

    except Exception as e:
        logger.error(f"查询失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/weibo/stats")
async def get_weibo_stats():
    """
    获取微博统计信息
    """
    try:
        async with get_session() as session:
            from database.models import WeiboNote as WeiboNoteModel
            from sqlalchemy import select, func

            # 总数
            result = await session.execute(select(func.count(WeiboNoteModel.id)))
            total = result.scalar() or 0

            # 平均点赞数
            result = await session.execute(select(func.avg(WeiboNoteModel.liked_count)))
            avg_likes = result.scalar() or 0

            # 平均评论数
            result = await session.execute(select(func.avg(WeiboNoteModel.comments_count)))
            avg_comments = result.scalar() or 0

            return {
                "status": "success",
                "data": {
                    "total_notes": total,
                    "avg_likes": round(float(avg_likes), 2),
                    "avg_comments": round(float(avg_comments), 2)
                }
            }

    except Exception as e:
        logger.error(f"统计失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/douyin/videos")
async def get_douyin_videos(
    keyword: Optional[str] = None,
    limit: int = 20,
    offset: int = 0
):
    """获取抖音视频"""
    try:
        async with get_session() as session:
            from database.models import DouyinAweme
            from sqlalchemy import select, desc

            query = select(DouyinAweme)
            if keyword:
                query = query.where(DouyinAweme.desc.like(f"%{keyword}%"))
            query = query.order_by(desc(DouyinAweme.create_time)).limit(limit).offset(offset)

            result = await session.execute(query)
            videos = result.scalars().all()

            return {
                "status": "success",
                "data": [
                    {
                        "id": video.id,
                        "title": video.desc or '',
                        "nickname": video.nickname or '未知用户',
                        "liked_count": video.aweme_like_count or 0,
                        "comments_count": video.comment_count or 0,
                        "share_count": video.share_count or 0,
                        "create_time": video.create_time or '',
                    }
                    for video in videos
                ],
                "total": len(videos)
            }
    except Exception as e:
        logger.error(f"查询失败: {e}")
        return {"status": "success", "data": [], "total": 0}


@app.get("/api/v1/xhs/notes")
async def get_xhs_notes(
    keyword: Optional[str] = None,
    limit: int = 20,
    offset: int = 0
):
    """获取小红书笔记"""
    try:
        async with get_session() as session:
            from database.models import XhsNote
            from sqlalchemy import select, desc

            query = select(XhsNote)
            if keyword:
                query = query.where(XhsNote.title.like(f"%{keyword}%"))
            query = query.order_by(desc(XhsNote.create_time)).limit(limit).offset(offset)

            result = await session.execute(query)
            notes = result.scalars().all()

            return {
                "status": "success",
                "data": [
                    {
                        "id": note.id,
                        "title": note.title or '',
                        "nickname": note.nickname or '未知用户',
                        "liked_count": note.liked_count or 0,
                        "comments_count": note.comment_count or 0,
                        "share_count": note.share_count or 0,
                        "create_time": note.create_time or '',
                    }
                    for note in notes
                ],
                "total": len(notes)
            }
    except Exception as e:
        logger.error(f"查询失败: {e}")
        return {"status": "success", "data": [], "total": 0}


@app.get("/api/v1/bili/videos")
async def get_bili_videos(
    keyword: Optional[str] = None,
    limit: int = 20,
    offset: int = 0
):
    """获取B站视频"""
    try:
        async with get_session() as session:
            from database.models import BilibiliVideo
            from sqlalchemy import select, desc

            query = select(BilibiliVideo)
            if keyword:
                query = query.where(BilibiliVideo.title.like(f"%{keyword}%"))
            query = query.order_by(desc(BilibiliVideo.create_time)).limit(limit).offset(offset)

            result = await session.execute(query)
            videos = result.scalars().all()

            return {
                "status": "success",
                "data": [
                    {
                        "id": video.id,
                        "title": video.title or '',
                        "nickname": video.nickname or '未知用户',
                        "liked_count": video.liked_count or 0,
                        "comments_count": video.video_comment or 0,
                        "share_count": video.video_share_count or 0,
                        "create_time": video.create_time or '',
                    }
                    for video in videos
                ],
                "total": len(videos)
            }
    except Exception as e:
        logger.error(f"查询失败: {e}")
        return {"status": "success", "data": [], "total": 0}


@app.get("/api/v1/ks/videos")
async def get_ks_videos(
    keyword: Optional[str] = None,
    limit: int = 20,
    offset: int = 0
):
    """获取快手视频"""
    try:
        async with get_session() as session:
            from database.models import KuaishouVideo
            from sqlalchemy import select, desc

            query = select(KuaishouVideo)
            if keyword:
                query = query.where(KuaishouVideo.caption.like(f"%{keyword}%"))
            query = query.order_by(desc(KuaishouVideo.create_time)).limit(limit).offset(offset)

            result = await session.execute(query)
            videos = result.scalars().all()

            return {
                "status": "success",
                "data": [
                    {
                        "id": video.id,
                        "title": video.caption or '',
                        "nickname": video.nickname or '未知用户',
                        "liked_count": video.liked_count or 0,
                        "comments_count": video.comment_count or 0,
                        "share_count": video.share_count or 0,
                        "create_time": video.create_time or '',
                    }
                    for video in videos
                ],
                "total": len(videos)
            }
    except Exception as e:
        logger.error(f"查询失败: {e}")
        return {"status": "success", "data": [], "total": 0}


@app.get("/api/v1/tieba/notes")
async def get_tieba_notes(
    keyword: Optional[str] = None,
    limit: int = 20,
    offset: int = 0
):
    """获取贴吧帖子"""
    try:
        async with get_session() as session:
            from database.models import TiebaNote
            from sqlalchemy import select, desc

            query = select(TiebaNote)
            if keyword:
                query = query.where(TiebaNote.title.like(f"%{keyword}%"))
            query = query.order_by(desc(TiebaNote.create_time)).limit(limit).offset(offset)

            result = await session.execute(query)
            notes = result.scalars().all()

            return {
                "status": "success",
                "data": [
                    {
                        "id": note.id,
                        "title": note.title or '',
                        "nickname": note.author or '未知用户',
                        "liked_count": note.agree_num or 0,
                        "comments_count": note.reply_num or 0,
                        "share_count": 0,
                        "create_time": note.create_time or '',
                    }
                    for note in notes
                ],
                "total": len(notes)
            }
    except Exception as e:
        logger.error(f"查询失败: {e}")
        return {"status": "success", "data": [], "total": 0}


@app.get("/api/v1/zhihu/notes")
async def get_zhihu_notes(
    keyword: Optional[str] = None,
    limit: int = 20,
    offset: int = 0
):
    """获取知乎内容"""
    try:
        async with get_session() as session:
            from database.models import ZhihuContent
            from sqlalchemy import select, desc

            query = select(ZhihuContent)
            if keyword:
                query = query.where(ZhihuContent.title.like(f"%{keyword}%"))
            query = query.order_by(desc(ZhihuContent.create_time)).limit(limit).offset(offset)

            result = await session.execute(query)
            contents = result.scalars().all()

            return {
                "status": "success",
                "data": [
                    {
                        "id": content.id,
                        "title": content.title or '',
                        "nickname": content.author or '未知用户',
                        "liked_count": content.liked_count or 0,
                        "comments_count": content.comment_count or 0,
                        "share_count": 0,
                        "create_time": content.create_time or '',
                    }
                    for content in contents
                ],
                "total": len(contents)
            }
    except Exception as e:
        logger.error(f"查询失败: {e}")
        return {"status": "success", "data": [], "total": 0}


# ==================== 数据处理 API ====================

@app.get("/api/v1/data/format/{platform}")
async def format_data_for_ai(platform: str, keyword: Optional[str] = None, limit: int = 50):
    """
    将爬取的原始数据格式化为AI可用的格式
    """
    try:
        async with get_session() as session:
            # 根据平台获取数据
            if platform == "weibo":
                from database.models import WeiboNote
                from sqlalchemy import select, desc

                query = select(WeiboNote)
                if keyword:
                    query = query.where(WeiboNote.content.like(f"%{keyword}%"))
                query = query.order_by(desc(WeiboNote.create_time)).limit(limit)

                result = await session.execute(query)
                raw_data = result.scalars().all()

                # 转换为字典列表
                data_list = [
                    {
                        "note_id": item.note_id,
                        "nickname": item.nickname,
                        "content": item.content,
                        "liked_count": item.liked_count,
                        "comments_count": item.comments_count,
                        "shared_count": item.shared_count,
                        "create_time": item.create_time,
                        "note_url": item.note_url,
                    }
                    for item in raw_data
                ]

                # 格式化为AI可用格式
                formatted_data = DataPreprocessor.batch_format_for_ai(data_list, "weibo")

                return {
                    "status": "success",
                    "platform": platform,
                    "count": len(formatted_data),
                    "data": formatted_data
                }

            elif platform == "douyin":
                from database.models import DouyinAweme
                from sqlalchemy import select, desc

                query = select(DouyinAweme)
                if keyword:
                    query = query.where(DouyinAweme.desc.like(f"%{keyword}%"))
                query = query.order_by(desc(DouyinAweme.create_time)).limit(limit)

                result = await session.execute(query)
                raw_data = result.scalars().all()

                data_list = [
                    {
                        "video_id": item.video_id,
                        "nickname": item.nickname,
                        "desc": item.desc,
                        "aweme_like_count": item.aweme_like_count,
                        "comment_count": item.comment_count,
                        "share_count": item.share_count,
                        "create_time": item.create_time,
                    }
                    for item in raw_data
                ]

                formatted_data = DataPreprocessor.batch_format_for_ai(data_list, "douyin")

                return {
                    "status": "success",
                    "platform": platform,
                    "count": len(formatted_data),
                    "data": formatted_data
                }

            else:
                raise ValueError(f"不支持的平台: {platform}")

    except Exception as e:
        logger.error(f"数据格式化失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/data/aggregate/{platform}")
async def aggregate_data(platform: str, keyword: str, limit: int = 100):
    """
    聚合数据并生成分析报告
    """
    try:
        async with get_session() as session:
            # 获取格式化后的数据
            if platform == "weibo":
                from database.models import WeiboNote
                from sqlalchemy import select, desc

                query = select(WeiboNote)
                query = query.where(WeiboNote.content.like(f"%{keyword}%"))
                query = query.order_by(desc(WeiboNote.create_time)).limit(limit)

                result = await session.execute(query)
                raw_data = result.scalars().all()

                data_list = [
                    {
                        "note_id": item.note_id,
                        "nickname": item.nickname,
                        "content": item.content,
                        "liked_count": item.liked_count,
                        "comments_count": item.comments_count,
                        "shared_count": item.shared_count,
                        "create_time": item.create_time,
                        "note_url": item.note_url,
                    }
                    for item in raw_data
                ]

                formatted_data = DataPreprocessor.batch_format_for_ai(data_list, "weibo")

            else:
                raise ValueError(f"不支持的平台: {platform}")

            # 聚合数据
            aggregated = DataAggregator.aggregate_by_keyword(formatted_data, keyword)

            # 生成报告
            report = DataAggregator.generate_report(aggregated)

            return {
                "status": "success",
                "platform": platform,
                "keyword": keyword,
                "summary": aggregated,
                "report": report
            }

    except Exception as e:
        logger.error(f"数据聚合失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/data/sentiment/{platform}")
async def analyze_sentiment(platform: str, keyword: str, limit: int = 50):
    """
    分析情感倾向
    """
    try:
        async with get_session() as session:
            # 获取数据
            if platform == "weibo":
                from database.models import WeiboNote
                from sqlalchemy import select, desc

                query = select(WeiboNote)
                query = query.where(WeiboNote.content.like(f"%{keyword}%"))
                query = query.order_by(desc(WeiboNote.create_time)).limit(limit)

                result = await session.execute(query)
                raw_data = result.scalars().all()

                data_list = [
                    {
                        "note_id": item.note_id,
                        "nickname": item.nickname,
                        "content": item.content,
                        "liked_count": item.liked_count,
                        "comments_count": item.comments_count,
                        "shared_count": item.shared_count,
                        "create_time": item.create_time,
                        "note_url": item.note_url,
                    }
                    for item in raw_data
                ]

                formatted_data = DataPreprocessor.batch_format_for_ai(data_list, "weibo")

            else:
                raise ValueError(f"不支持的平台: {platform}")

            # 统计情感
            sentiment_stats = {
                "positive": 0,
                "negative": 0,
                "neutral": 0,
                "total": len(formatted_data)
            }

            for item in formatted_data:
                keywords = item.get('sentiment_keywords', [])
                if not keywords:
                    sentiment_stats["neutral"] += 1
                else:
                    for sentiment, _ in keywords:
                        if sentiment == "positive":
                            sentiment_stats["positive"] += 1
                        elif sentiment == "negative":
                            sentiment_stats["negative"] += 1

            # 计算百分比
            total = sentiment_stats["total"]
            if total > 0:
                sentiment_stats["positive_ratio"] = sentiment_stats["positive"] / total
                sentiment_stats["negative_ratio"] = sentiment_stats["negative"] / total
                sentiment_stats["neutral_ratio"] = sentiment_stats["neutral"] / total
            else:
                sentiment_stats["positive_ratio"] = 0
                sentiment_stats["negative_ratio"] = 0
                sentiment_stats["neutral_ratio"] = 0

            return {
                "status": "success",
                "platform": platform,
                "keyword": keyword,
                "sentiment": sentiment_stats,
                "data": formatted_data[:10]  # 返回前10条作为示例
            }

    except Exception as e:
        logger.error(f"情感分析失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== 舆情分析 API ====================

class SentimentAnalysisRequest(BaseModel):
    """舆情分析请求"""
    platforms: List[str]
    keyword: str
    limit: int = 20


@app.post("/api/v1/sentiment/analyze")
async def analyze_sentiment(request: SentimentAnalysisRequest):
    """
    进行舆情分析
    """
    try:
        logger.info(f"舆情分析请求: {request.platforms} - {request.keyword}")

        # 导入舆情分析器
        from sentiment_analyzer import SentimentAnalyzer

        analyzer = SentimentAnalyzer()

        # 获取数据
        data = await analyzer.get_data_by_platform_keyword(
            request.platforms,
            request.keyword,
            request.limit
        )

        if not data:
            return {
                "status": "error",
                "message": f"未找到关于 '{request.keyword}' 的数据"
            }

        # 进行分析
        result = await analyzer.analyze_sentiment(data, request.keyword)

        return {
            "status": "success",
            "platforms": request.platforms,
            "keyword": request.keyword,
            "data_count": len(data),
            "raw_data": data,  # 返回原始数据给前端显示
            "analysis": result
        }

    except Exception as e:
        logger.error(f"舆情分析失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/sentiment/platforms")
async def get_sentiment_platforms():
    """获取舆情分析支持的平台"""
    return {
        "platforms": [
            {"code": "weibo", "name": "微博"},
            {"code": "douyin", "name": "抖音"},
            {"code": "bilibili", "name": "B站"},
            {"code": "xhs", "name": "小红书"},
            {"code": "ks", "name": "快手"},
            {"code": "tieba", "name": "贴吧"},
            {"code": "zhihu", "name": "知乎"}
        ]
    }


# ==================== 平台信息 API ====================

@app.get("/api/v1/platforms")
async def get_platforms():
    """获取支持的平台"""
    return {
        "platforms": [
            {"code": "xhs", "name": "小红书"},
            {"code": "dy", "name": "抖音"},
            {"code": "ks", "name": "快手"},
            {"code": "bili", "name": "B站"},
            {"code": "wb", "name": "微博"},
            {"code": "tieba", "name": "百度贴吧"},
            {"code": "zhihu", "name": "知乎"}
        ]
    }


@app.get("/api/v1/crawler-types")
async def get_crawler_types():
    """获取爬取类型"""
    return {
        "types": [
            {"code": "search", "name": "关键词搜索"},
            {"code": "detail", "name": "帖子详情"},
            {"code": "creator", "name": "创作者主页"}
        ]
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
