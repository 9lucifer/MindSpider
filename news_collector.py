# -*- coding: utf-8 -*-
"""
新闻收集模块 - 从多个新闻源获取热点新闻
"""

import asyncio
import httpx
import json
from datetime import datetime, date
from typing import List, Dict, Optional
from loguru import logger
from config import settings
from database import db_manager, DailyNews

# 新闻源中文名称映射
SOURCE_NAMES = {
    "weibo": "微博热搜",
    "zhihu": "知乎热榜",
    "bilibili-hot-search": "B站热搜",
    "toutiao": "今日头条",
    "douyin": "抖音热榜",
    "github-trending-today": "GitHub趋势",
    "coolapk": "酷安热榜",
    "tieba": "百度贴吧",
    "wallstreetcn": "华尔街见闻",
    "thepaper": "澎湃新闻",
    "cls-hot": "财联社",
    "xueqiu": "雪球热榜"
}


class NewsCollector:
    """新闻收集器"""

    def __init__(self):
        """初始化新闻收集器"""
        self.base_url = settings.NEWS_API_BASE_URL
        self.supported_sources = list(SOURCE_NAMES.keys())
        self.timeout = httpx.Timeout(settings.CRAWLER_TIMEOUT)

    async def fetch_news(self, source: str) -> Dict:
        """从指定源获取最新新闻"""
        url = f"{self.base_url}/api/s?id={source}&latest"
        headers = {
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "zh-CN,zh;q=0.9",
            "User-Agent": settings.CRAWLER_USER_AGENT,
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(url, headers=headers)
                response.raise_for_status()
                data = response.json()
                logger.info(f"成功获取 {SOURCE_NAMES.get(source, source)} 新闻")
                return data
        except Exception as e:
            logger.error(f"获取 {source} 新闻失败: {e}")
            return {"data": []}

    async def collect_all_news(self, sources: Optional[List[str]] = None) -> Dict[str, List[Dict]]:
        """收集所有新闻源的新闻"""
        if sources is None:
            sources = self.supported_sources

        logger.info(f"开始收集 {len(sources)} 个新闻源的新闻")

        tasks = [self.fetch_news(source) for source in sources]
        results = await asyncio.gather(*tasks)

        news_dict = {}
        for source, result in zip(sources, results):
            news_dict[source] = result.get("data", [])
            logger.info(f"{SOURCE_NAMES.get(source, source)}: {len(news_dict[source])} 条新闻")

        return news_dict

    def save_news_to_db(self, news_dict: Dict[str, List[Dict]]) -> int:
        """保存新闻到数据库"""
        session = db_manager.get_session()
        saved_count = 0

        try:
            for source, news_list in news_dict.items():
                for news in news_list:
                    try:
                        # 检查是否已存在
                        existing = session.query(DailyNews).filter_by(
                            url=news.get("link")
                        ).first()

                        if not existing:
                            daily_news = DailyNews(
                                title=news.get("title", "")[:500],
                                content=news.get("desc", ""),
                                source=source,
                                url=news.get("link"),
                                publish_time=datetime.now(),
                                hot_score=float(news.get("hot", 0)) if news.get("hot") else 0
                            )
                            session.add(daily_news)
                            saved_count += 1
                    except Exception as e:
                        logger.warning(f"保存新闻失败: {e}")
                        continue

            session.commit()
            logger.info(f"成功保存 {saved_count} 条新闻到数据库")
            return saved_count

        except Exception as e:
            session.rollback()
            logger.error(f"保存新闻到数据库失败: {e}")
            return 0
        finally:
            session.close()

    async def run_daily_collection(self, sources: Optional[List[str]] = None) -> Dict:
        """运行每日新闻收集"""
        logger.info("=" * 60)
        logger.info("开始每日新闻收集")
        logger.info("=" * 60)

        # 收集新闻
        news_dict = await self.collect_all_news(sources)

        # 保存到数据库
        saved_count = self.save_news_to_db(news_dict)

        result = {
            "success": True,
            "timestamp": datetime.now().isoformat(),
            "sources_count": len(news_dict),
            "total_news": sum(len(v) for v in news_dict.values()),
            "saved_count": saved_count,
            "sources": {
                source: len(news_list)
                for source, news_list in news_dict.items()
            }
        }

        logger.info(f"新闻收集完成: 共收集 {result['total_news']} 条新闻，保存 {saved_count} 条")
        return result
