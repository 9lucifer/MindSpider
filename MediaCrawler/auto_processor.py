# -*- coding: utf-8 -*-
"""
自动数据处理触发器
在爬取完成后自动处理数据
"""

import asyncio
from typing import Optional
from loguru import logger
from datetime import datetime
import json

from data_processor import DataPreprocessor, DataAggregator
from analysis_pipeline import DataAnalysisPipeline
from database.db_session import get_session
from database.models import (
    ProcessedContent, ContentAnalysis, AggregatedAnalysis,
    AnalysisReport, AIPrompt, ProcessingTask
)


class AutoDataProcessor:
    """自动数据处理器 - 在爬取完成后自动触发"""

    def __init__(self):
        """初始化自动处理器"""
        self.pipeline = DataAnalysisPipeline()
        self.preprocessor = DataPreprocessor()
        logger.info("自动数据处理器已初始化")

    async def process_after_crawl(
        self,
        platform: str,
        keyword: str,
        raw_data: list,
        analysis_types: Optional[list] = None
    ) -> dict:
        """
        爬取完成后自动处理数据

        Args:
            platform: 平台名称
            keyword: 关键词
            raw_data: 原始爬取数据
            analysis_types: 要执行的分析类型列表

        Returns:
            处理结果
        """
        if analysis_types is None:
            analysis_types = ["summary", "sentiment"]

        logger.info(f"开始自动处理数据: {platform} - {keyword}")
        logger.info(f"数据量: {len(raw_data)}, 分析类型: {analysis_types}")

        # 创建处理任务记录
        async with get_session() as session:
            task = ProcessingTask(
                keyword=keyword,
                platform=platform,
                status="processing",
                raw_data_count=len(raw_data),
                analysis_types=json.dumps(analysis_types),
                created_at=datetime.now(),
                started_at=datetime.now()
            )
            session.add(task)
            await session.commit()
            task_id = task.id

        try:
            # 第一步：数据预处理
            logger.info("第一步：数据预处理")
            formatted_data = DataPreprocessor.batch_format_for_ai(raw_data, platform)
            logger.info(f"✓ 成功格式化 {len(formatted_data)} 条数据")

            # 保存格式化后的数据
            await self._save_processed_content(formatted_data, keyword)

            # 第二步：数据聚合
            logger.info("第二步：数据聚合")
            aggregated = DataAggregator.aggregate_by_keyword(formatted_data, keyword)
            logger.info(f"✓ 数据聚合完成，总互动数: {aggregated['total_engagement']}")

            # 保存聚合数据
            await self._save_aggregated_analysis(aggregated, platform, keyword)

            # 第三步：生成分析报告
            logger.info("第三步：生成分析报告")
            report = DataAggregator.generate_report(aggregated)
            logger.info("✓ 分析报告生成完成")

            # 保存报告
            await self._save_analysis_report(report, keyword, platform, "summary", len(formatted_data), aggregated)

            # 第四步：生成 AI 提示词
            logger.info("第四步：生成 AI 提示词")
            prompts = {}
            for analysis_type in analysis_types:
                prompt = self.pipeline.generate_ai_prompt(formatted_data, analysis_type)
                prompts[analysis_type] = prompt
                # 保存提示词
                await self._save_ai_prompt(prompt, keyword, platform, analysis_type, len(formatted_data))
                logger.info(f"✓ 生成 {analysis_type} 提示词")

            # 更新任务状态
            async with get_session() as session:
                task = await session.get(ProcessingTask, task_id)
                task.status = "completed"
                task.processed_data_count = len(formatted_data)
                task.completed_at = datetime.now()
                task.result_summary = json.dumps({
                    "formatted_count": len(formatted_data),
                    "total_engagement": aggregated['total_engagement'],
                    "sentiment_distribution": aggregated['sentiment_distribution']
                })
                await session.commit()

            result = {
                "status": "success",
                "platform": platform,
                "keyword": keyword,
                "timestamp": datetime.now().isoformat(),
                "raw_count": len(raw_data),
                "formatted_count": len(formatted_data),
                "aggregated_data": aggregated,
                "report": report,
                "prompts": prompts,
                "formatted_data": formatted_data,
                "task_id": task_id
            }

            logger.info("✓ 数据处理完成")
            return result

        except Exception as e:
            logger.error(f"✗ 数据处理失败: {e}")
            # 更新任务状态为失败
            async with get_session() as session:
                task = await session.get(ProcessingTask, task_id)
                task.status = "failed"
                task.error_message = str(e)
                task.completed_at = datetime.now()
                await session.commit()

            return {
                "status": "error",
                "platform": platform,
                "keyword": keyword,
                "error": str(e),
                "task_id": task_id
            }

    async def _save_processed_content(self, formatted_data: list, keyword: str):
        """保存格式化后的内容"""
        try:
            async with get_session() as session:
                for item in formatted_data:
                    content = ProcessedContent(
                        platform=item.get('platform'),
                        original_content_id=item.get('content_id'),
                        author=item.get('author'),
                        content=item.get('content'),
                        title=item.get('title', ''),
                        likes=item.get('engagement', {}).get('likes', 0),
                        comments=item.get('engagement', {}).get('comments', 0),
                        shares=item.get('engagement', {}).get('shares', 0),
                        total_engagement=item.get('engagement', {}).get('total', 0),
                        sentiment_keywords=json.dumps(item.get('sentiment_keywords', [])),
                        original_timestamp=item.get('timestamp'),
                        source_url=item.get('url', ''),
                        keyword=keyword
                    )
                    session.add(content)
                await session.commit()
            logger.info(f"✓ 保存 {len(formatted_data)} 条格式化内容")
        except Exception as e:
            logger.error(f"✗ 保存格式化内容失败: {e}")

    async def _save_aggregated_analysis(self, aggregated: dict, platform: str, keyword: str):
        """保存聚合分析结果"""
        try:
            async with get_session() as session:
                analysis = AggregatedAnalysis(
                    keyword=keyword,
                    platform=platform,
                    total_count=aggregated.get('total_count', 0),
                    total_engagement=aggregated.get('total_engagement', 0),
                    avg_engagement=aggregated.get('avg_engagement', 0),
                    platform_distribution=json.dumps(aggregated.get('platforms', {})),
                    positive_ratio=aggregated.get('sentiment_distribution', {}).get('positive', 0),
                    negative_ratio=aggregated.get('sentiment_distribution', {}).get('negative', 0),
                    neutral_ratio=aggregated.get('sentiment_distribution', {}).get('neutral', 0),
                    created_at=datetime.now()
                )
                session.add(analysis)
                await session.commit()
            logger.info("✓ 保存聚合分析结果")
        except Exception as e:
            logger.error(f"✗ 保存聚合分析失败: {e}")

    async def _save_analysis_report(self, report: str, keyword: str, platform: str, report_type: str, data_count: int, aggregated: dict):
        """保存分析报告"""
        try:
            async with get_session() as session:
                analysis_report = AnalysisReport(
                    keyword=keyword,
                    platform=platform,
                    report_content=report,
                    report_type=report_type,
                    data_count=data_count,
                    analysis_summary=json.dumps({
                        "total_engagement": aggregated.get('total_engagement', 0),
                        "sentiment_distribution": aggregated.get('sentiment_distribution', {})
                    }),
                    generated_at=datetime.now()
                )
                session.add(analysis_report)
                await session.commit()
            logger.info("✓ 保存分析报告")
        except Exception as e:
            logger.error(f"✗ 保存分析报告失败: {e}")

    async def _save_ai_prompt(self, prompt: str, keyword: str, platform: str, prompt_type: str, data_count: int):
        """保存 AI 提示词"""
        try:
            async with get_session() as session:
                ai_prompt = AIPrompt(
                    keyword=keyword,
                    platform=platform,
                    prompt_type=prompt_type,
                    prompt_content=prompt,
                    data_count=data_count,
                    generated_at=datetime.now()
                )
                session.add(ai_prompt)
                await session.commit()
            logger.info(f"✓ 保存 {prompt_type} 提示词")
        except Exception as e:
            logger.error(f"✗ 保存提示词失败: {e}")

    async def process_batch(
        self,
        data_by_platform: dict,
        analysis_types: Optional[list] = None
    ) -> dict:
        """
        批量处理多平台数据

        Args:
            data_by_platform: 按平台分类的数据字典
            analysis_types: 要执行的分析类型列表

        Returns:
            批量处理结果
        """
        if analysis_types is None:
            analysis_types = ["summary", "sentiment"]

        logger.info(f"开始批量处理数据，共 {len(data_by_platform)} 个平台")

        results = {}
        all_formatted_data = []

        for platform, data_info in data_by_platform.items():
            keyword = data_info.get("keyword", "未知")
            raw_data = data_info.get("data", [])

            logger.info(f"处理平台: {platform}, 关键词: {keyword}, 数据量: {len(raw_data)}")

            try:
                result = await self.process_after_crawl(
                    platform=platform,
                    keyword=keyword,
                    raw_data=raw_data,
                    analysis_types=analysis_types
                )
                results[platform] = result
                if result["status"] == "success":
                    all_formatted_data.extend(result.get("formatted_data", []))
            except Exception as e:
                logger.error(f"✗ {platform} 处理失败: {e}")
                results[platform] = {"status": "error", "error": str(e)}

        # 跨平台分析
        logger.info("进行跨平台分析")
        cross_platform_stats = self.pipeline._calculate_cross_platform_stats(all_formatted_data)

        return {
            "status": "success",
            "platforms": results,
            "cross_platform_stats": cross_platform_stats,
            "total_data": len(all_formatted_data),
            "timestamp": datetime.now().isoformat()
        }


class CrawlCompletionHook:
    """爬取完成钩子 - 在爬取完成时自动触发数据处理"""

    def __init__(self):
        """初始化钩子"""
        self.processor = AutoDataProcessor()
        self.processing_queue = []
        logger.info("爬取完成钩子已初始化")

    async def on_crawl_complete(
        self,
        platform: str,
        keyword: str,
        raw_data: list,
        analysis_types: Optional[list] = None
    ):
        """
        爬取完成时调用此方法

        Args:
            platform: 平台名称
            keyword: 关键词
            raw_data: 原始爬取数据
            analysis_types: 要执行的分析类型列表
        """
        logger.info(f"爬取完成钩子触发: {platform} - {keyword}")

        # 添加到处理队列
        task = {
            "platform": platform,
            "keyword": keyword,
            "raw_data": raw_data,
            "analysis_types": analysis_types or ["summary", "sentiment"],
            "status": "pending",
            "created_at": datetime.now().isoformat()
        }
        self.processing_queue.append(task)

        # 异步处理
        asyncio.create_task(self._process_task(task))

    async def _process_task(self, task: dict):
        """处理单个任务"""
        try:
            task["status"] = "processing"
            task["started_at"] = datetime.now().isoformat()

            result = await self.processor.process_after_crawl(
                platform=task["platform"],
                keyword=task["keyword"],
                raw_data=task["raw_data"],
                analysis_types=task["analysis_types"]
            )

            task["status"] = "completed"
            task["result"] = result
            task["completed_at"] = datetime.now().isoformat()

            logger.info(f"✓ 任务完成: {task['platform']} - {task['keyword']}")

        except Exception as e:
            task["status"] = "failed"
            task["error"] = str(e)
            task["failed_at"] = datetime.now().isoformat()
            logger.error(f"✗ 任务失败: {e}")

    def get_queue_status(self) -> dict:
        """获取处理队列状态"""
        return {
            "total_tasks": len(self.processing_queue),
            "pending": sum(1 for t in self.processing_queue if t["status"] == "pending"),
            "processing": sum(1 for t in self.processing_queue if t["status"] == "processing"),
            "completed": sum(1 for t in self.processing_queue if t["status"] == "completed"),
            "failed": sum(1 for t in self.processing_queue if t["status"] == "failed"),
            "tasks": self.processing_queue[-10:]  # 返回最后10个任务
        }

    def get_task_result(self, index: int) -> Optional[dict]:
        """获取任务结果"""
        if 0 <= index < len(self.processing_queue):
            return self.processing_queue[index]
        return None


# 全局实例
_hook = None


def get_crawl_hook() -> CrawlCompletionHook:
    """获取全局爬取完成钩子"""
    global _hook
    if _hook is None:
        _hook = CrawlCompletionHook()
    return _hook


async def trigger_auto_processing(
    platform: str,
    keyword: str,
    raw_data: list,
    analysis_types: Optional[list] = None
) -> dict:
    """
    手动触发自动数据处理

    Args:
        platform: 平台名称
        keyword: 关键词
        raw_data: 原始爬取数据
        analysis_types: 要执行的分析类型列表

    Returns:
        处理结果
    """
    processor = AutoDataProcessor()
    return await processor.process_after_crawl(
        platform=platform,
        keyword=keyword,
        raw_data=raw_data,
        analysis_types=analysis_types
    )
