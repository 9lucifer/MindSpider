# -*- coding: utf-8 -*-
"""
MindSpider 主程序入口
"""

import asyncio
import argparse
import sys
from datetime import datetime, date
from pathlib import Path
from loguru import logger
from config import settings
from database import db_manager
from news_collector import NewsCollector
from topic_extractor import TopicExtractor
from crawler import CrawlerManager

# 配置日志
log_dir = Path(settings.LOG_DIR)
log_dir.mkdir(exist_ok=True)
logger.add(
    log_dir / "mindspider.log",
    rotation="500 MB",
    retention="7 days",
    level=settings.LOG_LEVEL,
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}"
)


class MindSpider:
    """MindSpider 主程序"""

    def __init__(self):
        """初始化"""
        self.news_collector = NewsCollector()
        self.topic_extractor = TopicExtractor()
        self.crawler_manager = CrawlerManager()
        logger.info("MindSpider 系统已初始化")

    async def run_complete_workflow(
        self,
        keywords: list = None,
        platforms: list = None,
        max_results: int = 50
    ):
        """运行完整工作流程"""
        logger.info("=" * 80)
        logger.info("MindSpider 完整工作流程开始")
        logger.info("=" * 80)

        try:
            # 第一步：收集新闻
            logger.info("\n【第一步】收集热点新闻...")
            news_result = await self.news_collector.run_daily_collection()
            logger.info(f"新闻收集完成: {news_result}")

            # 第二步：提取话题
            logger.info("\n【第二步】提取热点话题...")
            topic_result = await self.topic_extractor.run_daily_extraction()
            logger.info(f"话题提取完成: {topic_result}")

            # 第三步：爬取内容
            if keywords:
                logger.info(f"\n【第三步】爬取内容 (关键词: {keywords})...")
                crawl_result = await self.crawler_manager.crawl_keywords(
                    keywords,
                    platforms=platforms,
                    max_results=max_results
                )
                logger.info(f"内容爬取完成")

                # 显示爬取结果
                logger.info("\n爬取结果统计:")
                for keyword, platform_results in crawl_result.items():
                    logger.info(f"  关键词: {keyword}")
                    for platform, items in platform_results.items():
                        logger.info(f"    {platform}: {len(items)} 条")
            else:
                logger.info("\n【第三步】未指定关键词，跳过内容爬取")

            logger.info("\n" + "=" * 80)
            logger.info("MindSpider 完整工作流程完成")
            logger.info("=" * 80)

        except Exception as e:
            logger.error(f"工作流程执行失败: {e}", exc_info=True)

    async def collect_news_only(self):
        """仅收集新闻"""
        logger.info("开始收集新闻...")
        result = await self.news_collector.run_daily_collection()
        logger.info(f"新闻收集完成: {result}")
        return result

    async def extract_topics_only(self):
        """仅提取话题"""
        logger.info("开始提取话题...")
        result = await self.topic_extractor.run_daily_extraction()
        logger.info(f"话题提取完成: {result}")
        return result

    async def crawl_keywords(
        self,
        keywords: list,
        platforms: list = None,
        max_results: int = 50
    ):
        """爬取关键词"""
        logger.info(f"开始爬取关键词: {keywords}")
        result = await self.crawler_manager.crawl_keywords(
            keywords,
            platforms=platforms,
            max_results=max_results
        )
        logger.info(f"爬取完成")
        return result

    def init_database(self):
        """初始化数据库"""
        logger.info("初始化数据库...")
        if db_manager.init_database():
            logger.info("数据库初始化成功")
            return True
        else:
            logger.error("数据库初始化失败")
            return False

    def check_database(self):
        """检查数据库连接"""
        logger.info("检查数据库连接...")
        try:
            session = db_manager.get_session()
            session.execute("SELECT 1")
            session.close()
            logger.info("数据库连接正常")
            return True
        except Exception as e:
            logger.error(f"数据库连接失败: {e}")
            return False


async def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="MindSpider - AI 驱动的舆情爬虫系统"
    )

    # 基本操作
    parser.add_argument(
        "--init-db",
        action="store_true",
        help="初始化数据库"
    )
    parser.add_argument(
        "--check-db",
        action="store_true",
        help="检查数据库连接"
    )

    # 工作流程
    parser.add_argument(
        "--complete",
        action="store_true",
        help="运行完整工作流程（收集新闻 -> 提取话题 -> 爬取内容）"
    )
    parser.add_argument(
        "--collect-news",
        action="store_true",
        help="仅收集新闻"
    )
    parser.add_argument(
        "--extract-topics",
        action="store_true",
        help="仅提取话题"
    )
    parser.add_argument(
        "--crawl",
        action="store_true",
        help="爬取关键词内容"
    )

    # 参数
    parser.add_argument(
        "--keywords",
        type=str,
        nargs="+",
        help="要爬取的关键词列表"
    )
    parser.add_argument(
        "--platforms",
        type=str,
        nargs="+",
        choices=["weibo", "douyin", "xhs", "bilibili", "zhihu"],
        help="目标平台"
    )
    parser.add_argument(
        "--max-results",
        type=int,
        default=50,
        help="每个平台最大结果数"
    )

    args = parser.parse_args()

    # 创建 MindSpider 实例
    spider = MindSpider()

    try:
        # 初始化数据库
        if args.init_db:
            spider.init_database()
            return

        # 检查数据库
        if args.check_db:
            spider.check_database()
            return

        # 运行完整工作流程
        if args.complete:
            await spider.run_complete_workflow(
                keywords=args.keywords,
                platforms=args.platforms,
                max_results=args.max_results
            )
            return

        # 仅收集新闻
        if args.collect_news:
            await spider.collect_news_only()
            return

        # 仅提取话题
        if args.extract_topics:
            await spider.extract_topics_only()
            return

        # 爬取关键词
        if args.crawl:
            if not args.keywords:
                logger.error("爬取模式需要指定 --keywords 参数")
                parser.print_help()
                return

            await spider.crawl_keywords(
                args.keywords,
                platforms=args.platforms,
                max_results=args.max_results
            )
            return

        # 默认显示帮助
        parser.print_help()

    except KeyboardInterrupt:
        logger.info("用户中断操作")
    except Exception as e:
        logger.exception(f"执行出错: {e}")


if __name__ == "__main__":
    asyncio.run(main())
