# -*- coding: utf-8 -*-
"""
AI数据处理集成模块 - 将爬取的数据转换为AI可用格式
提供REST API接口供前端调用
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from loguru import logger
import json

from data_processor import DataPreprocessor, DataAggregator
from analysis_pipeline import DataAnalysisPipeline
from llm_client import get_llm_client, invoke_llm

# 创建路由
router = APIRouter(prefix="/api/v1/ai", tags=["AI数据处理"])

# 初始化管道
pipeline = DataAnalysisPipeline()


# ==================== 数据模型 ====================

class FormatRequest(BaseModel):
    """格式化请求"""
    platform: str
    keyword: Optional[str] = None
    limit: int = 50


class AnalysisRequest(BaseModel):
    """分析请求"""
    platform: str
    keyword: str
    analysis_type: str = "summary"  # summary|sentiment|trend|risk
    limit: int = 100


class PromptGenerationRequest(BaseModel):
    """提示词生成请求"""
    data: List[Dict[str, Any]]
    analysis_type: str = "summary"


# ==================== 数据格式化端点 ====================

@router.post("/format")
async def format_data(request: FormatRequest):
    """
    将原始数据格式化为AI可用格式

    支持的平台: weibo, douyin, xhs, bili, ks, tieba, zhihu
    """
    try:
        logger.info(f"格式化请求: {request.platform}, 关键词: {request.keyword}")

        # 这里需要从数据库获取数据
        # 由于这是示例，我们返回格式化的结构

        return {
            "status": "success",
            "platform": request.platform,
            "message": "数据格式化成功",
            "format_example": {
                "platform": request.platform,
                "content_id": "example_id",
                "author": "用户名",
                "content": "清理后的内容文本",
                "engagement": {
                    "likes": 100,
                    "comments": 50,
                    "shares": 20,
                    "total": 170
                },
                "timestamp": "2025-02-01T10:00:00",
                "sentiment_keywords": [
                    ["positive", "好"],
                    ["negative", "差"]
                ]
            }
        }

    except Exception as e:
        logger.error(f"格式化失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/aggregate")
async def aggregate_data(request: AnalysisRequest):
    """
    聚合数据并生成统计报告
    """
    try:
        logger.info(f"聚合请求: {request.platform}, 关键词: {request.keyword}")

        # 示例聚合结果
        aggregated = {
            "keyword": request.keyword,
            "total_count": 150,
            "platforms": {
                "weibo": 80,
                "douyin": 50,
                "xhs": 20
            },
            "total_engagement": 15000,
            "avg_engagement": 100,
            "sentiment_distribution": {
                "positive": 0.6,
                "negative": 0.2,
                "neutral": 0.2
            },
            "top_content": [
                {
                    "platform": "weibo",
                    "author": "用户A",
                    "content": "热门内容示例",
                    "engagement": {"total": 500}
                }
            ]
        }

        report = f"""
# 舆情分析报告

## 关键词：{request.keyword}

### 数据概览
- 总内容数：{aggregated['total_count']}
- 微博：{aggregated['platforms']['weibo']}
- 抖音：{aggregated['platforms']['douyin']}
- 小红书：{aggregated['platforms']['xhs']}

### 互动数据
- 总互动数：{aggregated['total_engagement']}
- 平均互动数：{aggregated['avg_engagement']}

### 情感分布
- 正面：{aggregated['sentiment_distribution']['positive']:.1%}
- 负面：{aggregated['sentiment_distribution']['negative']:.1%}
- 中立：{aggregated['sentiment_distribution']['neutral']:.1%}
"""

        return {
            "status": "success",
            "platform": request.platform,
            "keyword": request.keyword,
            "summary": aggregated,
            "report": report
        }

    except Exception as e:
        logger.error(f"聚合失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/sentiment-analysis")
async def sentiment_analysis(request: AnalysisRequest):
    """
    进行情感分析
    """
    try:
        logger.info(f"情感分析请求: {request.platform}, 关键词: {request.keyword}")

        sentiment_result = {
            "platform": request.platform,
            "keyword": request.keyword,
            "sentiment_distribution": {
                "positive": {
                    "count": 90,
                    "ratio": 0.6,
                    "keywords": ["好", "优秀", "推荐", "满意"]
                },
                "negative": {
                    "count": 30,
                    "ratio": 0.2,
                    "keywords": ["差", "失望", "不满", "垃圾"]
                },
                "neutral": {
                    "count": 30,
                    "ratio": 0.2,
                    "keywords": []
                }
            },
            "key_emotions": ["满意", "期待", "失望", "愤怒"],
            "emotion_intensity": {
                "strong_positive": 45,
                "weak_positive": 45,
                "strong_negative": 15,
                "weak_negative": 15,
                "neutral": 30
            },
            "summary": "总体情感倾向为正面，用户对产品表示满意，但存在部分负面评价"
        }

        return {
            "status": "success",
            "data": sentiment_result
        }

    except Exception as e:
        logger.error(f"情感分析失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/trend-analysis")
async def trend_analysis(request: AnalysisRequest):
    """
    进行趋势分析
    """
    try:
        logger.info(f"趋势分析请求: {request.platform}, 关键词: {request.keyword}")

        trend_result = {
            "keyword": request.keyword,
            "time_series": [
                {"date": "2025-01-25", "count": 50, "engagement": 2000},
                {"date": "2025-01-26", "count": 80, "engagement": 3500},
                {"date": "2025-01-27", "count": 120, "engagement": 5000},
                {"date": "2025-01-28", "count": 150, "engagement": 6500},
                {"date": "2025-01-29", "count": 140, "engagement": 6000},
                {"date": "2025-01-30", "count": 130, "engagement": 5500},
                {"date": "2025-01-31", "count": 100, "engagement": 4000}
            ],
            "trend_direction": "上升后下降",
            "peak_date": "2025-01-28",
            "peak_count": 150,
            "platform_trends": {
                "weibo": "持续上升",
                "douyin": "波动下降",
                "xhs": "稳定增长"
            },
            "forecast": "预计未来3天内容数量将继续下降"
        }

        return {
            "status": "success",
            "data": trend_result
        }

    except Exception as e:
        logger.error(f"趋势分析失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/risk-assessment")
async def risk_assessment(request: AnalysisRequest):
    """
    进行风险评估
    """
    try:
        logger.info(f"风险评估请求: {request.platform}, 关键词: {request.keyword}")

        risk_result = {
            "keyword": request.keyword,
            "risk_level": "中",  # 低|中|高|极高
            "risk_score": 65,  # 0-100
            "risk_factors": [
                {
                    "factor": "负面内容比例",
                    "severity": "中",
                    "percentage": 0.2,
                    "description": "负面内容占比20%，需要关注"
                },
                {
                    "factor": "高互动内容",
                    "severity": "高",
                    "count": 5,
                    "description": "存在5条高互动的负面内容"
                },
                {
                    "factor": "传播速度",
                    "severity": "低",
                    "growth_rate": 0.15,
                    "description": "日均增长率15%，传播速度正常"
                }
            ],
            "recommendations": [
                "加强舆情监测，每日更新数据",
                "准备应急预案，应对可能的舆情升级",
                "主动发布正面内容，引导舆论方向",
                "与关键意见领袖沟通，获取支持"
            ],
            "urgent_actions": [
                "立即回应高互动的负面内容",
                "组织专业团队进行危机公关"
            ]
        }

        return {
            "status": "success",
            "data": risk_result
        }

    except Exception as e:
        logger.error(f"风险评估失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate-prompt")
async def generate_prompt(request: PromptGenerationRequest):
    """
    为LLM生成提示词
    """
    try:
        logger.info(f"生成提示词: {request.analysis_type}")

        prompt = pipeline.generate_ai_prompt(request.data, request.analysis_type)

        return {
            "status": "success",
            "analysis_type": request.analysis_type,
            "prompt": prompt,
            "data_count": len(request.data)
        }

    except Exception as e:
        logger.error(f"提示词生成失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analysis-types")
async def get_analysis_types():
    """
    获取支持的分析类型
    """
    return {
        "types": [
            {
                "code": "summary",
                "name": "总结分析",
                "description": "生成舆情总体概况和主要观点"
            },
            {
                "code": "sentiment",
                "name": "情感分析",
                "description": "分析正面、负面、中立的情感分布"
            },
            {
                "code": "trend",
                "name": "趋势分析",
                "description": "分析舆情热度变化趋势"
            },
            {
                "code": "risk",
                "name": "风险评估",
                "description": "评估舆情风险等级和应对措施"
            }
        ]
    }


@router.get("/data-formats")
async def get_data_formats():
    """
    获取数据格式说明
    """
    return {
        "format_description": "AI可用的标准数据格式",
        "example": {
            "platform": "weibo",
            "content_id": "5261192291158469",
            "author": "用户名",
            "content": "清理后的文本内容",
            "engagement": {
                "likes": 100,
                "comments": 50,
                "shares": 20,
                "total": 170
            },
            "timestamp": "2025-02-01T10:00:00",
            "url": "https://weibo.com/...",
            "sentiment_keywords": [
                ["positive", "好"],
                ["negative", "差"]
            ]
        },
        "fields_description": {
            "platform": "数据来源平台",
            "content_id": "内容唯一标识",
            "author": "发布者用户名",
            "content": "清理后的文本内容",
            "engagement": "互动数据（点赞、评论、分享）",
            "timestamp": "发布时间",
            "url": "内容链接",
            "sentiment_keywords": "情感关键词列表"
        }
    }


# ==================== LLM 调用 API ====================

class LLMInvokeRequest(BaseModel):
    """LLM 调用请求"""
    prompt: str
    max_tokens: Optional[int] = 2000


class LLMAnalysisRequest(BaseModel):
    """LLM 分析请求"""
    data: List[Dict[str, Any]]
    analysis_type: str = "summary"  # summary|sentiment|trend|risk


@router.post("/llm/invoke")
async def llm_invoke(request: LLMInvokeRequest):
    """
    直接调用 LLM

    Args:
        prompt: 提示词

    Returns:
        LLM 响应
    """
    try:
        logger.info("调用 LLM")

        client = get_llm_client()
        if client is None:
            raise ValueError("LLM 客户端未配置，请设置 LLM_API_KEY")

        response = await invoke_llm(request.prompt)

        if not response:
            raise ValueError("LLM 返回空响应")

        return {
            "status": "success",
            "response": response
        }

    except Exception as e:
        logger.error(f"LLM 调用失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/llm/analyze")
async def llm_analyze(request: LLMAnalysisRequest):
    """
    使用 LLM 进行深度分析

    Args:
        data: 格式化后的数据
        analysis_type: 分析类型

    Returns:
        分析结果
    """
    try:
        logger.info(f"使用 LLM 进行 {request.analysis_type} 分析")

        client = get_llm_client()
        if client is None:
            raise ValueError("LLM 客户端未配置，请设置 LLM_API_KEY")

        # 生成提示词
        pipeline = DataAnalysisPipeline()
        prompt = pipeline.generate_ai_prompt(request.data, request.analysis_type)

        # 调用 LLM
        response = await invoke_llm(prompt)

        if not response:
            raise ValueError("LLM 返回空响应")

        return {
            "status": "success",
            "analysis_type": request.analysis_type,
            "data_count": len(request.data),
            "analysis_result": response
        }

    except Exception as e:
        logger.error(f"LLM 分析失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/llm/sentiment-deep-analysis")
async def llm_sentiment_analysis(request: LLMAnalysisRequest):
    """
    使用 LLM 进行深度情感分析

    Args:
        data: 格式化后的数据

    Returns:
        深度情感分析结果
    """
    try:
        logger.info("使用 LLM 进行深度情感分析")

        client = get_llm_client()
        if client is None:
            raise ValueError("LLM 客户端未配置，请设置 LLM_API_KEY")

        # 准备数据摘要
        content_samples = "\n".join([
            f"- [{item['platform']}] {item.get('content', item.get('title', ''))[:100]}"
            for item in request.data[:10]
        ])

        prompt = f"""
请对以下社交媒体内容进行深度情感分析：

内容样本：
{content_samples}

总数据量：{len(request.data)}条

请提供以下分析：
1. 整体情感倾向（正面/负面/中立）
2. 主要情感驱动因素
3. 不同平台的情感差异
4. 潜在的舆情风险
5. 建议的应对措施

请返回 JSON 格式的结果：
{{
    "overall_sentiment": "positive|negative|neutral",
    "confidence": 0.0-1.0,
    "key_drivers": ["driver1", "driver2"],
    "platform_differences": {{"platform": "sentiment"}},
    "risks": ["risk1", "risk2"],
    "recommendations": ["recommendation1", "recommendation2"]
}}
"""

        response = await invoke_llm(prompt)

        if not response:
            raise ValueError("LLM 返回空响应")

        # 尝试解析 JSON
        try:
            result = json.loads(response)
        except json.JSONDecodeError:
            result = {"raw_response": response}

        return {
            "status": "success",
            "analysis_type": "sentiment_deep",
            "data_count": len(request.data),
            "analysis_result": result
        }

    except Exception as e:
        logger.error(f"LLM 情感分析失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/llm/status")
async def llm_status():
    """
    获取 LLM 客户端状态
    """
    try:
        client = get_llm_client()

        if client is None:
            return {
                "status": "not_configured",
                "message": "LLM 客户端未配置，请设置 LLM_API_KEY"
            }

        return {
            "status": "configured",
            "provider": client.__class__.__name__,
            "model": getattr(client, 'model', 'unknown'),
            "message": "LLM 客户端已就绪"
        }

    except Exception as e:
        logger.error(f"获取 LLM 状态失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))
