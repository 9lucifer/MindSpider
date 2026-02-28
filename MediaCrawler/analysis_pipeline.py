# -*- coding: utf-8 -*-
"""
完整的数据分析工作流程示例
展示如何将爬取的数据转换为AI可用的格式并进行分析
"""

import asyncio
import json
from typing import List, Dict, Any
from loguru import logger

from data_processor import DataPreprocessor, SentimentAnalyzer, DataAggregator


class DataAnalysisPipeline:
    """数据分析管道 - 完整的工作流程"""

    def __init__(self):
        """初始化管道"""
        self.preprocessor = DataPreprocessor()
        logger.info("数据分析管道已初始化")

    async def process_weibo_data(self, raw_data: List[Dict]) -> Dict[str, Any]:
        """
        处理微博数据的完整流程

        Args:
            raw_data: 从数据库获取的原始微博数据

        Returns:
            包含处理结果的字典
        """
        logger.info(f"开始处理 {len(raw_data)} 条微博数据")

        # 第一步：数据预处理和格式化
        logger.info("第一步：数据预处理和格式化")
        formatted_data = DataPreprocessor.batch_format_for_ai(raw_data, "weibo")
        logger.info(f"✓ 成功格式化 {len(formatted_data)} 条数据")

        # 第二步：数据聚合和统计
        logger.info("第二步：数据聚合和统计")
        keyword = raw_data[0].get('content', '')[:20] if raw_data else '未知'
        aggregated = DataAggregator.aggregate_by_keyword(formatted_data, keyword)
        logger.info(f"✓ 数据聚合完成，总互动数：{aggregated['total_engagement']}")

        # 第三步：生成分析报告
        logger.info("第三步：生成分析报告")
        report = DataAggregator.generate_report(aggregated)
        logger.info("✓ 分析报告生成完成")

        return {
            "status": "success",
            "raw_count": len(raw_data),
            "formatted_count": len(formatted_data),
            "aggregated_data": aggregated,
            "report": report,
            "formatted_data": formatted_data
        }

    async def process_multiplatform_data(self, data_by_platform: Dict[str, List[Dict]]) -> Dict[str, Any]:
        """
        处理多平台数据

        Args:
            data_by_platform: 按平台分类的数据字典

        Returns:
            多平台分析结果
        """
        logger.info(f"开始处理多平台数据，共 {len(data_by_platform)} 个平台")

        results = {}
        all_formatted_data = []

        for platform, raw_data in data_by_platform.items():
            logger.info(f"处理平台：{platform}，数据量：{len(raw_data)}")

            try:
                formatted = DataPreprocessor.batch_format_for_ai(raw_data, platform)
                results[platform] = {
                    "raw_count": len(raw_data),
                    "formatted_count": len(formatted),
                    "data": formatted
                }
                all_formatted_data.extend(formatted)
                logger.info(f"✓ {platform} 处理完成")
            except Exception as e:
                logger.error(f"✗ {platform} 处理失败: {e}")
                results[platform] = {"error": str(e)}

        # 跨平台聚合
        logger.info("进行跨平台聚合分析")
        cross_platform_stats = self._calculate_cross_platform_stats(all_formatted_data)

        return {
            "status": "success",
            "platforms": results,
            "total_data": len(all_formatted_data),
            "cross_platform_stats": cross_platform_stats
        }

    def _calculate_cross_platform_stats(self, data: List[Dict]) -> Dict[str, Any]:
        """计算跨平台统计"""
        stats = {
            "total_content": len(data),
            "platforms": {},
            "total_engagement": 0,
            "avg_engagement": 0,
            "sentiment_distribution": {
                "positive": 0,
                "negative": 0,
                "neutral": 0
            },
            "top_platforms": {}
        }

        # 按平台统计
        platform_engagement = {}
        for item in data:
            platform = item.get('platform', 'unknown')
            engagement = item.get('engagement', {}).get('total', 0)

            if platform not in platform_engagement:
                platform_engagement[platform] = {
                    "count": 0,
                    "total_engagement": 0,
                    "avg_engagement": 0
                }

            platform_engagement[platform]["count"] += 1
            platform_engagement[platform]["total_engagement"] += engagement
            stats["total_engagement"] += engagement

            # 统计情感
            keywords = item.get('sentiment_keywords', [])
            if not keywords:
                stats["sentiment_distribution"]["neutral"] += 1
            else:
                for sentiment, _ in keywords:
                    if sentiment in stats["sentiment_distribution"]:
                        stats["sentiment_distribution"][sentiment] += 1

        # 计算平均值
        if data:
            stats["avg_engagement"] = stats["total_engagement"] / len(data)

        # 计算平台平均值
        for platform, data_stats in platform_engagement.items():
            data_stats["avg_engagement"] = (
                data_stats["total_engagement"] / data_stats["count"]
                if data_stats["count"] > 0 else 0
            )
            stats["platforms"][platform] = data_stats

        # 获取互动最高的平台
        stats["top_platforms"] = sorted(
            platform_engagement.items(),
            key=lambda x: x[1]["total_engagement"],
            reverse=True
        )[:3]

        return stats

    def generate_ai_prompt(self, formatted_data: List[Dict], analysis_type: str = "summary") -> str:
        """
        生成AI提示词

        Args:
            formatted_data: 格式化后的数据
            analysis_type: 分析类型 (summary|sentiment|trend|risk)

        Returns:
            AI提示词
        """
        if analysis_type == "summary":
            return self._generate_summary_prompt(formatted_data)
        elif analysis_type == "sentiment":
            return self._generate_sentiment_prompt(formatted_data)
        elif analysis_type == "trend":
            return self._generate_trend_prompt(formatted_data)
        elif analysis_type == "risk":
            return self._generate_risk_prompt(formatted_data)
        else:
            return self._generate_summary_prompt(formatted_data)

    def _generate_summary_prompt(self, data: List[Dict]) -> str:
        """生成总结提示词"""
        content_sample = "\n".join([
            f"- [{item['platform']}] {item.get('title', item.get('content', '')[:100])}"
            for item in data[:5]
        ])

        return f"""
请基于以下社交媒体内容进行舆情分析总结：

内容样本：
{content_sample}

总数据量：{len(data)}条
平台分布：{self._get_platform_distribution(data)}
总互动数：{sum(item.get('engagement', {}).get('total', 0) for item in data)}

请提供：
1. 舆情概况（50字以内）
2. 主要观点（3-5个要点）
3. 情感倾向分析
4. 建议措施
"""

    def _generate_sentiment_prompt(self, data: List[Dict]) -> str:
        """生成情感分析提示词"""
        positive_count = sum(1 for item in data if any(s[0] == 'positive' for s in item.get('sentiment_keywords', [])))
        negative_count = sum(1 for item in data if any(s[0] == 'negative' for s in item.get('sentiment_keywords', [])))

        return f"""
请进行深度情感分析：

数据统计：
- 总内容数：{len(data)}
- 正面内容：{positive_count}（{positive_count/len(data)*100:.1f}%）
- 负面内容：{negative_count}（{negative_count/len(data)*100:.1f}%）

请分析：
1. 情感倾向的主要原因
2. 正面和负面观点的具体内容
3. 可能的舆情风险
4. 应对建议
"""

    def _generate_trend_prompt(self, data: List[Dict]) -> str:
        """生成趋势分析提示词"""
        return f"""
请进行舆情趋势分析：

数据量：{len(data)}条
时间跨度：{self._get_time_span(data)}
平台分布：{self._get_platform_distribution(data)}

请分析：
1. 舆情热度变化趋势
2. 各平台的传播特点
3. 关键时间节点
4. 未来发展预测
"""

    def _generate_risk_prompt(self, data: List[Dict]) -> str:
        """生成风险预警提示词"""
        high_engagement = [item for item in data if item.get('engagement', {}).get('total', 0) > 1000]

        return f"""
请进行舆情风险评估：

数据统计：
- 总内容数：{len(data)}
- 高互动内容：{len(high_engagement)}条
- 最高互动数：{max((item.get('engagement', {}).get('total', 0) for item in data), default=0)}

请评估：
1. 舆情风险等级（低/中/高/极高）
2. 主要风险点
3. 可能的负面影响
4. 紧急应对措施
5. 长期管理建议
"""

    def _get_platform_distribution(self, data: List[Dict]) -> str:
        """获取平台分布"""
        platforms = {}
        for item in data:
            platform = item.get('platform', 'unknown')
            platforms[platform] = platforms.get(platform, 0) + 1

        return ", ".join([f"{p}:{c}" for p, c in platforms.items()])

    def _get_time_span(self, data: List[Dict]) -> str:
        """获取时间跨度"""
        if not data:
            return "未知"
        timestamps = [item.get('timestamp', '') for item in data if item.get('timestamp')]
        if timestamps:
            return f"{min(timestamps)} 至 {max(timestamps)}"
        return "未知"


# 使用示例
async def example_usage():
    """使用示例"""
    pipeline = DataAnalysisPipeline()

    # 示例数据
    sample_weibo_data = [
        {
            "note_id": "123456",
            "nickname": "用户A",
            "content": "这个产品真的很不错，强烈推荐！",
            "liked_count": 100,
            "comments_count": 50,
            "shared_count": 20,
            "create_time": "2025-02-01 10:00:00",
            "note_url": "https://weibo.com/123456"
        },
        {
            "note_id": "123457",
            "nickname": "用户B",
            "content": "服务太差了，完全不值这个价格",
            "liked_count": 200,
            "comments_count": 100,
            "shared_count": 50,
            "create_time": "2025-02-01 11:00:00",
            "note_url": "https://weibo.com/123457"
        }
    ]

    # 处理数据
    result = await pipeline.process_weibo_data(sample_weibo_data)

    print("\n=== 处理结果 ===")
    print(f"原始数据：{result['raw_count']}条")
    print(f"格式化数据：{result['formatted_count']}条")
    print(f"\n=== 分析报告 ===")
    print(result['report'])

    # 生成AI提示词
    print("\n=== AI提示词示例 ===")
    summary_prompt = pipeline.generate_ai_prompt(result['formatted_data'], "summary")
    print(summary_prompt)


if __name__ == "__main__":
    asyncio.run(example_usage())
