# -*- coding: utf-8 -*-
"""
话题提取模块 - 使用 LLM 从新闻中提取热点话题
"""

import json
import asyncio
from datetime import datetime, date
from typing import List, Dict, Optional
from loguru import logger
from config import settings
from database import db_manager, DailyNews, DailyTopic

try:
    from openai import AsyncOpenAI
except ImportError:
    logger.warning("未安装 openai 库，话题提取功能将不可用")
    AsyncOpenAI = None


class TopicExtractor:
    """话题提取器"""

    def __init__(self):
        """初始化话题提取器"""
        if AsyncOpenAI and settings.LLM_API_KEY:
            self.client = AsyncOpenAI(
                api_key=settings.LLM_API_KEY,
                base_url=settings.LLM_BASE_URL
            )
            self.model = settings.LLM_MODEL_NAME
        else:
            self.client = None
            logger.warning("LLM 未配置，将使用简单的关键词提取")

    async def extract_topics_from_news(self, news_list: List[Dict], max_topics: int = 20) -> List[Dict]:
        """
        从新闻列表中提取话题

        Args:
            news_list: 新闻列表
            max_topics: 最大话题数

        Returns:
            话题列表
        """
        if not news_list:
            logger.warning("新闻列表为空，无法提取话题")
            return []

        if self.client:
            return await self._extract_with_llm(news_list, max_topics)
        else:
            return self._extract_simple(news_list, max_topics)

    async def _extract_with_llm(self, news_list: List[Dict], max_topics: int) -> List[Dict]:
        """使用 LLM 提取话题"""
        try:
            # 构建新闻文本
            news_text = "\n".join([
                f"- {news.get('title', '')}"
                for news in news_list[:30]
            ])

            prompt = f"""
请从以下热点新闻中提取最重要的 {max_topics} 个话题和关键词：

{news_text}

请返回 JSON 格式的结果，包含以下字段：
1. topic_name: 话题名称（简洁，不超过20字）
2. keywords: 关键词列表（3-5个关键词）
3. description: 话题描述（简要说明，不超过100字）

返回格式示例：
[
    {{
        "topic_name": "AI技术突破",
        "keywords": ["AI", "大模型", "ChatGPT", "技术创新"],
        "description": "最近AI领域取得重大突破，多个大模型发布新版本"
    }}
]

请只返回 JSON 数组，不要包含其他文本。
"""

            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=2000
            )

            result_text = response.choices[0].message.content
            # 清理 markdown 代码块
            if "```json" in result_text:
                result_text = result_text.split("```json")[1].split("```")[0]
            elif "```" in result_text:
                result_text = result_text.split("```")[1].split("```")[0]

            topics = json.loads(result_text.strip())
            logger.info(f"使用 LLM 成功提取 {len(topics)} 个话题")
            return topics

        except Exception as e:
            logger.error(f"LLM 话题提取失败: {e}，使用简单提取方法")
            return self._extract_simple(news_list, max_topics)

    def _extract_simple(self, news_list: List[Dict], max_topics: int) -> List[Dict]:
        """简单的关键词提取（不依赖 LLM）"""
        topics = []

        # 从新闻标题中提取关键词
        for i, news in enumerate(news_list[:max_topics]):
            title = news.get("title", "")
            if title:
                # 简单的分词（实际应该使用 jieba 等分词库）
                keywords = [title[:10], title[10:20], title[20:30]]
                keywords = [k.strip() for k in keywords if k.strip()]

                topic = {
                    "topic_name": title[:30],
                    "keywords": keywords[:3],
                    "description": news.get("desc", "")[:100]
                }
                topics.append(topic)

        logger.info(f"使用简单方法提取 {len(topics)} 个话题")
        return topics

    def save_topics_to_db(self, topics: List[Dict], topic_date: Optional[str] = None) -> int:
        """保存话题到数据库"""
        if topic_date is None:
            topic_date = date.today().isoformat()

        session = db_manager.get_session()
        saved_count = 0

        try:
            for topic in topics:
                try:
                    # 检查是否已存在
                    existing = session.query(DailyTopic).filter_by(
                        topic_name=topic.get("topic_name"),
                        topic_date=topic_date
                    ).first()

                    if not existing:
                        daily_topic = DailyTopic(
                            topic_name=topic.get("topic_name", "")[:200],
                            keywords=json.dumps(topic.get("keywords", []), ensure_ascii=False),
                            description=topic.get("description", ""),
                            topic_date=topic_date
                        )
                        session.add(daily_topic)
                        saved_count += 1
                except Exception as e:
                    logger.warning(f"保存话题失败: {e}")
                    continue

            session.commit()
            logger.info(f"成功保存 {saved_count} 个话题到数据库")
            return saved_count

        except Exception as e:
            session.rollback()
            logger.error(f"保存话题到数据库失败: {e}")
            return 0
        finally:
            session.close()

    async def run_daily_extraction(self, max_keywords: int = 100) -> Dict:
        """运行每日话题提取"""
        logger.info("=" * 60)
        logger.info("开始每日话题提取")
        logger.info("=" * 60)

        # 获取今天的新闻
        session = db_manager.get_session()
        try:
            today = date.today().isoformat()
            news_list = session.query(DailyNews).filter(
                DailyNews.created_at >= datetime.fromisoformat(today)
            ).all()

            news_dicts = [
                {
                    "title": n.title,
                    "desc": n.content,
                    "link": n.url,
                    "hot": n.hot_score
                }
                for n in news_list
            ]

            logger.info(f"获取到 {len(news_dicts)} 条新闻")

            # 提取话题
            topics = await self.extract_topics_from_news(news_dicts, max_keywords)

            # 保存话题
            saved_count = self.save_topics_to_db(topics)

            result = {
                "success": True,
                "timestamp": datetime.now().isoformat(),
                "extraction_date": today,
                "news_count": len(news_dicts),
                "topics_count": len(topics),
                "saved_count": saved_count,
                "topics": topics
            }

            logger.info(f"话题提取完成: 共提取 {len(topics)} 个话题，保存 {saved_count} 个")
            return result

        except Exception as e:
            logger.error(f"话题提取失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
        finally:
            session.close()
