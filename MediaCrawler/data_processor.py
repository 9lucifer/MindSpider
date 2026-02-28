# -*- coding: utf-8 -*-
"""
数据预处理模块 - 将爬取的原始数据转换为AI可用的格式
"""

import json
import re
from typing import Dict, List, Any, Optional
from datetime import datetime
from loguru import logger


class DataPreprocessor:
    """数据预处理器 - 清理和格式化爬取的数据"""

    @staticmethod
    def clean_text(text: str) -> str:
        """清理文本"""
        if not text:
            return ""

        # 移除HTML标签
        text = re.sub(r'<[^>]+>', '', text)

        # 移除多余空白
        text = re.sub(r'\s+', ' ', text)

        # 移除特殊字符但保留中文、英文、数字和基本标点
        text = re.sub(r'[^\u4e00-\u9fff\u3040-\u309f\u30a0-\u30ffa-zA-Z0-9\s\.\,\!\?\-\(\)\（\）]', '', text)

        return text.strip()

    @staticmethod
    def extract_sentiment_keywords(text: str) -> List[str]:
        """提取情感关键词"""
        # 正面词汇
        positive_words = ['好', '优秀', '棒', '完美', '喜欢', '赞', '支持', '推荐', '满意', '不错']
        # 负面词汇
        negative_words = ['差', '糟糕', '讨厌', '反感', '差评', '失望', '不满', '垃圾', '坑', '骗']

        keywords = []
        text_lower = text.lower()

        for word in positive_words:
            if word in text:
                keywords.append(('positive', word))

        for word in negative_words:
            if word in text:
                keywords.append(('negative', word))

        return keywords

    @staticmethod
    def format_weibo_for_ai(weibo_data: Dict) -> Dict[str, Any]:
        """格式化微博数据为AI可用格式"""
        return {
            "platform": "weibo",
            "content_id": weibo_data.get('note_id'),
            "author": weibo_data.get('nickname', '未知用户'),
            "content": DataPreprocessor.clean_text(weibo_data.get('content', '')),
            "engagement": {
                "likes": weibo_data.get('liked_count', 0),
                "comments": weibo_data.get('comments_count', 0),
                "shares": weibo_data.get('shared_count', 0),
                "total": (weibo_data.get('liked_count', 0) +
                         weibo_data.get('comments_count', 0) +
                         weibo_data.get('shared_count', 0))
            },
            "timestamp": weibo_data.get('create_time'),
            "url": weibo_data.get('note_url'),
            "sentiment_keywords": DataPreprocessor.extract_sentiment_keywords(
                weibo_data.get('content', '')
            )
        }

    @staticmethod
    def format_douyin_for_ai(video_data: Dict) -> Dict[str, Any]:
        """格式化抖音数据为AI可用格式"""
        return {
            "platform": "douyin",
            "content_id": video_data.get('video_id'),
            "author": video_data.get('nickname', '未知用户'),
            "title": DataPreprocessor.clean_text(video_data.get('desc', '')),
            "engagement": {
                "likes": video_data.get('aweme_like_count', 0),
                "comments": video_data.get('comment_count', 0),
                "shares": video_data.get('share_count', 0),
                "total": (video_data.get('aweme_like_count', 0) +
                         video_data.get('comment_count', 0) +
                         video_data.get('share_count', 0))
            },
            "timestamp": video_data.get('create_time'),
            "sentiment_keywords": DataPreprocessor.extract_sentiment_keywords(
                video_data.get('desc', '')
            )
        }

    @staticmethod
    def format_xhs_for_ai(note_data: Dict) -> Dict[str, Any]:
        """格式化小红书数据为AI可用格式"""
        return {
            "platform": "xhs",
            "content_id": note_data.get('note_id'),
            "author": note_data.get('nickname', '未知用户'),
            "title": DataPreprocessor.clean_text(note_data.get('title', '')),
            "content": DataPreprocessor.clean_text(note_data.get('desc', '')),
            "engagement": {
                "likes": note_data.get('liked_count', 0),
                "comments": note_data.get('comment_count', 0),
                "shares": note_data.get('share_count', 0),
                "total": (note_data.get('liked_count', 0) +
                         note_data.get('comment_count', 0) +
                         note_data.get('share_count', 0))
            },
            "timestamp": note_data.get('create_time'),
            "sentiment_keywords": DataPreprocessor.extract_sentiment_keywords(
                note_data.get('title', '') + ' ' + note_data.get('desc', '')
            )
        }

    @staticmethod
    def batch_format_for_ai(data_list: List[Dict], platform: str) -> List[Dict[str, Any]]:
        """批量格式化数据"""
        formatted_data = []

        for item in data_list:
            try:
                if platform == 'weibo':
                    formatted = DataPreprocessor.format_weibo_for_ai(item)
                elif platform == 'douyin':
                    formatted = DataPreprocessor.format_douyin_for_ai(item)
                elif platform == 'xhs':
                    formatted = DataPreprocessor.format_xhs_for_ai(item)
                else:
                    continue

                formatted_data.append(formatted)
            except Exception as e:
                logger.error(f"格式化数据失败: {e}")
                continue

        return formatted_data


class SentimentAnalyzer:
    """情感分析器 - 使用LLM进行深度分析"""

    def __init__(self, llm_client):
        """初始化情感分析器"""
        self.llm_client = llm_client

    async def analyze_sentiment(self, content: str) -> Dict[str, Any]:
        """
        分析内容的情感

        Args:
            content: 要分析的内容

        Returns:
            包含情感分析结果的字典
        """
        prompt = f"""
请分析以下内容的情感倾向，返回JSON格式的结果：

内容：{content}

请返回以下格式的JSON：
{{
    "sentiment": "positive|negative|neutral",
    "confidence": 0.0-1.0,
    "key_emotions": ["emotion1", "emotion2"],
    "summary": "简短的情感总结"
}}
"""
        try:
            response = await self.llm_client.invoke(prompt)
            result = json.loads(response)
            return result
        except Exception as e:
            logger.error(f"情感分析失败: {e}")
            return {
                "sentiment": "neutral",
                "confidence": 0.0,
                "key_emotions": [],
                "summary": "分析失败"
            }

    async def extract_topics(self, content_list: List[str]) -> Dict[str, Any]:
        """
        从内容列表中提取主题

        Args:
            content_list: 内容列表

        Returns:
            包含主题信息的字典
        """
        combined_content = "\n".join(content_list[:10])  # 取前10条

        prompt = f"""
请从以下内容中提取主要话题和关键词，返回JSON格式：

内容：
{combined_content}

请返回以下格式的JSON：
{{
    "main_topics": ["topic1", "topic2", "topic3"],
    "keywords": ["keyword1", "keyword2", "keyword3"],
    "topic_distribution": {{
        "topic1": 0.4,
        "topic2": 0.3,
        "topic3": 0.3
    }},
    "summary": "内容总体概括"
}}
"""
        try:
            response = await self.llm_client.invoke(prompt)
            result = json.loads(response)
            return result
        except Exception as e:
            logger.error(f"主题提取失败: {e}")
            return {
                "main_topics": [],
                "keywords": [],
                "topic_distribution": {},
                "summary": "提取失败"
            }

    async def generate_insight(self, data_summary: Dict) -> str:
        """
        生成洞察报告

        Args:
            data_summary: 数据摘要

        Returns:
            洞察报告文本
        """
        prompt = f"""
基于以下数据摘要，生成一份舆情洞察报告：

{json.dumps(data_summary, ensure_ascii=False, indent=2)}

请生成一份专业的舆情分析报告，包括：
1. 舆情概况
2. 主要观点
3. 情感倾向
4. 风险预警
5. 建议措施
"""
        try:
            response = await self.llm_client.invoke(prompt)
            return response
        except Exception as e:
            logger.error(f"洞察生成失败: {e}")
            return "报告生成失败"


class DataAggregator:
    """数据聚合器 - 聚合多个平台的数据"""

    @staticmethod
    def aggregate_by_keyword(data_list: List[Dict], keyword: str) -> Dict[str, Any]:
        """按关键词聚合数据"""
        return {
            "keyword": keyword,
            "total_count": len(data_list),
            "platforms": {
                "weibo": len([d for d in data_list if d.get('platform') == 'weibo']),
                "douyin": len([d for d in data_list if d.get('platform') == 'douyin']),
                "xhs": len([d for d in data_list if d.get('platform') == 'xhs']),
            },
            "total_engagement": sum(d.get('engagement', {}).get('total', 0) for d in data_list),
            "avg_engagement": sum(d.get('engagement', {}).get('total', 0) for d in data_list) / len(data_list) if data_list else 0,
            "sentiment_distribution": DataAggregator._calculate_sentiment(data_list),
            "top_content": sorted(data_list, key=lambda x: x.get('engagement', {}).get('total', 0), reverse=True)[:5]
        }

    @staticmethod
    def _calculate_sentiment(data_list: List[Dict]) -> Dict[str, float]:
        """计算情感分布"""
        positive_count = 0
        negative_count = 0

        for item in data_list:
            keywords = item.get('sentiment_keywords', [])
            for sentiment, _ in keywords:
                if sentiment == 'positive':
                    positive_count += 1
                elif sentiment == 'negative':
                    negative_count += 1

        total = positive_count + negative_count
        if total == 0:
            return {"positive": 0.0, "negative": 0.0, "neutral": 1.0}

        return {
            "positive": positive_count / total,
            "negative": negative_count / total,
            "neutral": 1 - (positive_count + negative_count) / total
        }

    @staticmethod
    def generate_report(aggregated_data: Dict) -> str:
        """生成聚合报告"""
        report = f"""
# 舆情分析报告

## 关键词：{aggregated_data['keyword']}

### 数据概览
- 总内容数：{aggregated_data['total_count']}
- 微博：{aggregated_data['platforms']['weibo']}
- 抖音：{aggregated_data['platforms']['douyin']}
- 小红书：{aggregated_data['platforms']['xhs']}

### 互动数据
- 总互动数：{aggregated_data['total_engagement']}
- 平均互动数：{aggregated_data['avg_engagement']:.2f}

### 情感分布
- 正面：{aggregated_data['sentiment_distribution']['positive']:.2%}
- 负面：{aggregated_data['sentiment_distribution']['negative']:.2%}
- 中立：{aggregated_data['sentiment_distribution']['neutral']:.2%}

### 热门内容
"""
        for i, content in enumerate(aggregated_data['top_content'], 1):
            report += f"\n{i}. [{content['platform']}] {content.get('title', content.get('content', '')[:50])}\n"
            report += f"   作者：{content['author']}\n"
            report += f"   互动：{content['engagement']['total']}\n"

        return report
