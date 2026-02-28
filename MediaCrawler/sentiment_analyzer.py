# -*- coding: utf-8 -*-
"""
舆情分析模块 - 指定平台和关键字，从数据库拿 20 条数据进行分析
"""

import asyncio
import json
import os
from typing import List, Dict, Any
from loguru import logger
from dotenv import load_dotenv

# 加载 .env 文件
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

from database.db_session import get_session
from database.models import (
    WeiboNote, WeiboNoteComment,
    DouyinAweme, DouyinAwemeComment,
    BilibiliVideo, BilibiliVideoComment
)
from llm_client import get_llm_client, invoke_llm


class SentimentAnalyzer:
    """舆情分析器"""

    def __init__(self):
        # 调试：打印环境变量
        logger.info(f"LLM_API_KEY: {os.getenv('LLM_API_KEY', '未设置')[:20]}...")
        logger.info(f"LLM_PROVIDER: {os.getenv('LLM_PROVIDER', '未设置')}")
        logger.info(f"LLM_MODEL_NAME: {os.getenv('LLM_MODEL_NAME', '未设置')}")

        self.client = get_llm_client()
        if self.client:
            logger.info(f"✅ LLM 客户端初始化成功: {type(self.client).__name__}")
        else:
            logger.error("❌ LLM 客户端初始化失败")

    async def get_data_by_platform_keyword(
        self,
        platforms: list,
        keyword: str,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        根据平台和关键字从数据库获取数据

        Args:
            platforms: 平台名称列表 (weibo/douyin/bilibili/xhs/ks/tieba/zhihu)
            keyword: 搜索关键字
            limit: 每个平台获取条数

        Returns:
            格式化的数据列表
        """
        data = []

        async with get_session() as session:
            from sqlalchemy import select, desc, or_

            for platform in platforms:
                try:
                    if platform.lower() == "weibo":
                        # 微博数据
                        stmt = select(WeiboNote).where(
                            or_(
                                WeiboNote.content.contains(keyword),
                                WeiboNote.source_keyword.contains(keyword)
                            )
                        ).order_by(desc(WeiboNote.create_time)).limit(limit)

                        result = await session.execute(stmt)
                        notes = result.scalars().all()

                        for note in notes:
                            data.append({
                                "platform": "weibo",
                                "id": str(note.note_id),
                                "author": note.nickname or "未知用户",
                                "content": note.content or "",
                                "likes": int(note.liked_count or 0),
                                "comments": int(note.comments_count or 0),
                                "shares": int(note.shared_count or 0),
                                "url": note.note_url or ""
                            })
                        logger.info(f"✅ 微博: 获取 {len(notes)} 条")

                    elif platform.lower() == "douyin":
                        # 抖音数据
                        stmt = select(DouyinAweme).where(
                            or_(
                                DouyinAweme.desc.contains(keyword),
                                DouyinAweme.title.contains(keyword),
                                DouyinAweme.source_keyword.contains(keyword)
                            )
                        ).order_by(desc(DouyinAweme.create_time)).limit(limit)

                        result = await session.execute(stmt)
                        awemes = result.scalars().all()

                        for aweme in awemes:
                            data.append({
                                "platform": "douyin",
                                "id": aweme.aweme_id,
                                "author": aweme.nickname or "未知用户",
                                "content": aweme.desc or aweme.title or "",
                                "likes": int(aweme.liked_count or 0),
                                "comments": int(aweme.comment_count or 0),
                                "shares": int(aweme.share_count or 0),
                                "url": aweme.aweme_url or ""
                            })
                        logger.info(f"✅ 抖音: 获取 {len(awemes)} 条")

                    elif platform.lower() == "bilibili":
                        # B站数据
                        stmt = select(BilibiliVideo).where(
                            or_(
                                BilibiliVideo.desc.contains(keyword),
                                BilibiliVideo.title.contains(keyword),
                                BilibiliVideo.source_keyword.contains(keyword)
                            )
                        ).order_by(desc(BilibiliVideo.create_time)).limit(limit)

                        result = await session.execute(stmt)
                        videos = result.scalars().all()

                        for video in videos:
                            data.append({
                                "platform": "bilibili",
                                "id": str(video.video_id),
                                "author": video.nickname or "未知用户",
                                "content": video.desc or video.title or "",
                                "likes": int(video.liked_count or 0),
                                "comments": int(video.video_comment or 0),
                                "shares": int(video.video_share_count or 0),
                                "url": video.video_url or ""
                            })
                        logger.info(f"✅ B站: 获取 {len(videos)} 条")

                    elif platform.lower() == "xhs":
                        # 小红书数据
                        try:
                            from database.models import XhsNote
                            stmt = select(XhsNote).where(
                                or_(
                                    XhsNote.desc.contains(keyword),
                                    XhsNote.title.contains(keyword),
                                    XhsNote.source_keyword.contains(keyword)
                                )
                            ).order_by(desc(XhsNote.create_time)).limit(limit)

                            result = await session.execute(stmt)
                            notes = result.scalars().all()

                            for note in notes:
                                data.append({
                                    "platform": "xhs",
                                    "id": note.note_id,
                                    "author": note.nickname or "未知用户",
                                    "content": note.desc or note.title or "",
                                    "likes": int(note.liked_count or 0),
                                    "comments": int(note.comment_count or 0),
                                    "shares": int(note.share_count or 0),
                                    "url": note.note_url or ""
                                })
                            logger.info(f"✅ 小红书: 获取 {len(notes)} 条")
                        except Exception as e:
                            logger.warning(f"小红书数据获取失败: {e}")

                    elif platform.lower() == "ks":
                        # 快手数据
                        try:
                            from database.models import KuaishouVideo
                            stmt = select(KuaishouVideo).where(
                                or_(
                                    KuaishouVideo.desc.contains(keyword),
                                    KuaishouVideo.title.contains(keyword),
                                    KuaishouVideo.source_keyword.contains(keyword)
                                )
                            ).order_by(desc(KuaishouVideo.create_time)).limit(limit)

                            result = await session.execute(stmt)
                            videos = result.scalars().all()

                            for video in videos:
                                data.append({
                                    "platform": "ks",
                                    "id": video.video_id,
                                    "author": video.nickname or "未知用户",
                                    "content": video.desc or video.title or "",
                                    "likes": int(video.liked_count or 0),
                                    "comments": int(video.comment_count or 0),
                                    "shares": int(video.share_count or 0),
                                    "url": video.video_url or ""
                                })
                            logger.info(f"✅ 快手: 获取 {len(videos)} 条")
                        except Exception as e:
                            logger.warning(f"快手数据获取失败: {e}")

                    elif platform.lower() == "tieba":
                        # 贴吧数据
                        try:
                            from database.models import TiebaPost
                            stmt = select(TiebaPost).where(
                                or_(
                                    TiebaPost.content.contains(keyword),
                                    TiebaPost.title.contains(keyword),
                                    TiebaPost.source_keyword.contains(keyword)
                                )
                            ).order_by(desc(TiebaPost.create_time)).limit(limit)

                            result = await session.execute(stmt)
                            posts = result.scalars().all()

                            for post in posts:
                                data.append({
                                    "platform": "tieba",
                                    "id": str(post.post_id),
                                    "author": post.nickname or "未知用户",
                                    "content": post.content or post.title or "",
                                    "likes": int(post.liked_count or 0),
                                    "comments": int(post.reply_count or 0),
                                    "shares": 0,
                                    "url": post.post_url or ""
                                })
                            logger.info(f"✅ 贴吧: 获取 {len(posts)} 条")
                        except Exception as e:
                            logger.warning(f"贴吧数据获取失败: {e}")

                    elif platform.lower() == "zhihu":
                        # 知乎数据
                        try:
                            from database.models import ZhihuAnswer
                            stmt = select(ZhihuAnswer).where(
                                or_(
                                    ZhihuAnswer.content.contains(keyword),
                                    ZhihuAnswer.title.contains(keyword),
                                    ZhihuAnswer.source_keyword.contains(keyword)
                                )
                            ).order_by(desc(ZhihuAnswer.create_time)).limit(limit)

                            result = await session.execute(stmt)
                            answers = result.scalars().all()

                            for answer in answers:
                                data.append({
                                    "platform": "zhihu",
                                    "id": answer.answer_id,
                                    "author": answer.author_name or "未知用户",
                                    "content": answer.content or answer.title or "",
                                    "likes": int(answer.voteup_count or 0),
                                    "comments": int(answer.comment_count or 0),
                                    "shares": 0,
                                    "url": answer.answer_url or ""
                                })
                            logger.info(f"✅ 知乎: 获取 {len(answers)} 条")
                        except Exception as e:
                            logger.warning(f"知乎数据获取失败: {e}")

                except Exception as e:
                    logger.warning(f"获取 {platform} 数据失败: {e}")

        return data

    async def analyze_sentiment(
        self,
        data: List[Dict[str, Any]],
        keyword: str
    ) -> Dict[str, Any]:
        """
        进行舆情分析

        Args:
            data: 数据列表
            keyword: 关键字

        Returns:
            分析结果
        """
        if not self.client:
            logger.error("❌ LLM 客户端未配置")
            return {"error": "LLM 客户端未配置"}

        if not data:
            logger.error("❌ 没有数据可分析")
            return {"error": "没有数据可分析"}

        # 格式化数据为文本
        formatted_data = []
        for i, item in enumerate(data, 1):
            formatted_data.append(f"""
【{i}】{item['platform'].upper()}
作者: {item['author']}
内容: {item['content'][:150]}
互动: 👍{item['likes']} 💬{item['comments']} 🔄{item['shares']}
""")

        data_text = "\n".join(formatted_data)

        prompt = f"""请对以下关于"{keyword}"的社交媒体内容进行专业舆情分析。

【数据样本】
{data_text}

【分析要求】
请返回 JSON 格式的分析结果，包含以下字段：

1. overall_sentiment: 整体情感倾向 (positive/negative/neutral)
2. confidence: 置信度 (0-1)
3. main_topics: 主要话题列表 (3-5个)
4. sentiment_distribution: 情感分布 {{positive: %, negative: %, neutral: %}}
5. hot_content: 最热内容 (互动最多的3条)
6. risk_level: 舆情风险等级 (low/medium/high/critical)
7. risk_factors: 风险因素列表
8. platform_sentiment: 各平台情感分析
9. recommendations: 应对建议 (3-5条)
10. summary: 总体总结

【返回格式】
{{
    "overall_sentiment": "positive",
    "confidence": 0.85,
    "main_topics": ["话题1", "话题2"],
    "sentiment_distribution": {{"positive": 0.65, "negative": 0.15, "neutral": 0.20}},
    "hot_content": [
        {{"platform": "weibo", "content": "...", "engagement": 500}},
        {{"platform": "douyin", "content": "...", "engagement": 450}}
    ],
    "risk_level": "low",
    "risk_factors": ["因素1"],
    "platform_sentiment": {{"weibo": "positive", "douyin": "neutral"}},
    "recommendations": ["建议1", "建议2"],
    "summary": "总体总结"
}}"""

        logger.info("🔄 正在调用 AI 进行舆情分析...")
        response = await invoke_llm(prompt)

        if not response:
            logger.error("❌ AI 分析失败")
            return {"error": "AI 分析失败"}

        try:
            result = json.loads(response)
            logger.info("✅ 舆情分析完成")
            return result
        except json.JSONDecodeError:
            # 尝试从 markdown 代码块中提取 JSON
            try:
                json_match = response.find('```json')
                if json_match != -1:
                    start = json_match + 7
                    end = response.find('```', start)
                    if end != -1:
                        json_str = response[start:end].strip()
                        result = json.loads(json_str)
                        logger.info("✅ 舆情分析完成（从 markdown 提取）")
                        return result
            except Exception as e:
                logger.warning(f"⚠️ 无法从 markdown 提取 JSON: {e}")

            logger.warning("⚠️ 无法解析 JSON，返回原始响应")
            return {"raw_response": response}

    def format_report(self, analysis: Dict[str, Any], keyword: str, platform: str) -> str:
        """生成舆情分析报告"""
        if "error" in analysis:
            return f"❌ 分析失败: {analysis['error']}"

        if "raw_response" in analysis:
            return f"""
╔════════════════════════════════════════════════════════════════╗
║                    舆情分析报告                                  ║
║  关键字: {keyword} | 平台: {platform.upper()}
╚════════════════════════════════════════════════════════════════╝

{analysis['raw_response']}
"""

        report = f"""
╔════════════════════════════════════════════════════════════════╗
║                    舆情分析报告                                  ║
║  关键字: {keyword} | 平台: {platform.upper()}
╚════════════════════════════════════════════════════════════════╝

【整体情感倾向】
  情感: {analysis.get('overall_sentiment', 'N/A').upper()}
  置信度: {analysis.get('confidence', 0):.1%}

【主要话题】
"""
        for topic in analysis.get('main_topics', []):
            report += f"  • {topic}\n"

        dist = analysis.get('sentiment_distribution', {})
        report += f"""
【情感分布】
  正面: {dist.get('positive', 0):.1%}
  负面: {dist.get('negative', 0):.1%}
  中立: {dist.get('neutral', 0):.1%}

【高热度内容】
"""
        for i, content in enumerate(analysis.get('hot_content', []), 1):
            report += f"  {i}. [{content.get('platform', 'N/A').upper()}] {content.get('content', 'N/A')[:60]}... (互动: {content.get('engagement', 0)})\n"

        report += f"""
【舆情风险】
  风险等级: {analysis.get('risk_level', 'N/A').upper()}
"""
        for factor in analysis.get('risk_factors', []):
            report += f"  • {factor}\n"

        report += "\n【平台情感分析】\n"
        for plat, sentiment in analysis.get('platform_sentiment', {}).items():
            report += f"  {plat.upper()}: {sentiment}\n"

        report += "\n【应对建议】\n"
        for i, rec in enumerate(analysis.get('recommendations', []), 1):
            report += f"  {i}. {rec}\n"

        report += f"\n【总体总结】\n  {analysis.get('summary', 'N/A')}\n"
        report += "\n" + "="*64 + "\n"

        return report


async def analyze_sentiment_by_keyword(platforms: list, keyword: str, limit: int = 20):
    """
    主函数：指定平台和关键字进行舆情分析

    Args:
        platforms: 平台列表 (weibo/douyin/bilibili/xhs/ks/tieba/zhihu)
        keyword: 关键字
        limit: 每个平台获取条数
    """
    analyzer = SentimentAnalyzer()

    logger.info(f"📊 获取 {','.join(platforms)} 平台关于 '{keyword}' 的数据...")
    data = await analyzer.get_data_by_platform_keyword(platforms, keyword, limit)

    if not data:
        logger.error(f"❌ 没有找到关于 '{keyword}' 的数据")
        return

    logger.info(f"✅ 获取 {len(data)} 条数据")
    logger.info("🔍 进行舆情分析...")

    result = await analyzer.analyze_sentiment(data, keyword)
    report = analyzer.format_report(result, keyword, ','.join(platforms))

    print(report)

    # 保存结果
    output_file = f"sentiment_analysis_{'_'.join(platforms)}_{keyword}.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump({
            "platforms": platforms,
            "keyword": keyword,
            "data_count": len(data),
            "analysis": result
        }, f, ensure_ascii=False, indent=2)
    logger.info(f"✅ 结果已保存到 {output_file}")


if __name__ == "__main__":
    # 使用示例
    import sys

    if len(sys.argv) < 3:
        print("使用方法: python sentiment_analyzer.py <平台1,平台2,...> <keyword> [limit]")
        print("示例: python sentiment_analyzer.py weibo,douyin 'AI' 20")
        print("支持的平台: weibo, douyin, bilibili, xhs, ks, tieba, zhihu")
        sys.exit(1)

    platforms = sys.argv[1].split(',')
    keyword = sys.argv[2]
    limit = int(sys.argv[3]) if len(sys.argv) > 3 else 20

    asyncio.run(analyze_sentiment_by_keyword(platforms, keyword, limit))
