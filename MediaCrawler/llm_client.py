# -*- coding: utf-8 -*-
"""
LLM 客户端 - 支持多个 AI 服务商
支持: OpenAI, DeepSeek, Claude等
"""

import os
import json
import httpx
from typing import Optional, Dict, Any
from loguru import logger
from abc import ABC, abstractmethod


class LLMClient(ABC):
    """LLM 客户端基类"""

    @abstractmethod
    async def invoke(self, prompt: str) -> str:
        """调用 LLM"""
        pass

    @abstractmethod
    async def stream_invoke(self, prompt: str):
        """流式调用 LLM"""
        pass


class OpenAIClient(LLMClient):
    """OpenAI 客户端"""

    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo", base_url: str = "https://api.openai.com/v1"):
        """
        初始化 OpenAI 客户端

        Args:
            api_key: OpenAI API Key
            model: 模型名称
            base_url: API 基础 URL
        """
        self.api_key = api_key
        self.model = model
        self.base_url = base_url
        logger.info(f"初始化 OpenAI 客户端: {model}")

    async def invoke(self, prompt: str) -> str:
        """调用 OpenAI API"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": self.model,
                        "messages": [
                            {"role": "system", "content": "你是一个专业的舆情分析助手"},
                            {"role": "user", "content": prompt}
                        ],
                        "temperature": 0.7,
                        "max_tokens": 2000
                    },
                    timeout=30.0
                )

                if response.status_code == 200:
                    data = response.json()
                    return data["choices"][0]["message"]["content"]
                else:
                    logger.error(f"OpenAI API 错误: {response.status_code}")
                    return ""

        except Exception as e:
            logger.error(f"调用 OpenAI 失败: {e}")
            return ""

    async def stream_invoke(self, prompt: str):
        """流式调用 OpenAI API"""
        try:
            async with httpx.AsyncClient() as client:
                async with client.stream(
                    "POST",
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": self.model,
                        "messages": [
                            {"role": "system", "content": "你是一个专业的舆情分析助手"},
                            {"role": "user", "content": prompt}
                        ],
                        "temperature": 0.7,
                        "max_tokens": 2000,
                        "stream": True
                    },
                    timeout=30.0
                ) as response:
                    async for line in response.aiter_lines():
                        if line.startswith("data: "):
                            data_str = line[6:]
                            if data_str == "[DONE]":
                                break
                            try:
                                data = json.loads(data_str)
                                content = data["choices"][0]["delta"].get("content", "")
                                if content:
                                    yield content
                            except json.JSONDecodeError:
                                continue

        except Exception as e:
            logger.error(f"流式调用 OpenAI 失败: {e}")


class DeepSeekClient(LLMClient):
    """DeepSeek 客户端"""

    def __init__(self, api_key: str, model: str = "deepseek-chat", base_url: str = "https://api.deepseek.com"):
        """
        初始化 DeepSeek 客户端

        Args:
            api_key: DeepSeek API Key
            model: 模型名称
            base_url: API 基础 URL
        """
        self.api_key = api_key
        self.model = model
        self.base_url = base_url
        logger.info(f"初始化 DeepSeek 客户端: {model}")

    async def invoke(self, prompt: str) -> str:
        """调用 DeepSeek API"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": self.model,
                        "messages": [
                            {"role": "system", "content": "你是一个专业的舆情分析助手"},
                            {"role": "user", "content": prompt}
                        ],
                        "temperature": 0.7,
                        "max_tokens": 2000
                    },
                    timeout=30.0
                )

                if response.status_code == 200:
                    data = response.json()
                    return data["choices"][0]["message"]["content"]
                else:
                    logger.error(f"DeepSeek API 错误: {response.status_code}")
                    return ""

        except Exception as e:
            logger.error(f"调用 DeepSeek 失败: {e}")
            return ""

    async def stream_invoke(self, prompt: str):
        """流式调用 DeepSeek API"""
        try:
            async with httpx.AsyncClient() as client:
                async with client.stream(
                    "POST",
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": self.model,
                        "messages": [
                            {"role": "system", "content": "你是一个专业的舆情分析助手"},
                            {"role": "user", "content": prompt}
                        ],
                        "temperature": 0.7,
                        "max_tokens": 2000,
                        "stream": True
                    },
                    timeout=30.0
                ) as response:
                    async for line in response.aiter_lines():
                        if line.startswith("data: "):
                            data_str = line[6:]
                            if data_str == "[DONE]":
                                break
                            try:
                                data = json.loads(data_str)
                                content = data["choices"][0]["delta"].get("content", "")
                                if content:
                                    yield content
                            except json.JSONDecodeError:
                                continue

        except Exception as e:
            logger.error(f"流式调用 DeepSeek 失败: {e}")


class LLMFactory:
    """LLM 客户端工厂"""

    @staticmethod
    def create_client(
        provider: str = "deepseek",
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        base_url: Optional[str] = None
    ) -> Optional[LLMClient]:
        """
        创建 LLM 客户端

        Args:
            provider: 服务商 (openai, deepseek)
            api_key: API Key
            model: 模型名称
            base_url: API 基础 URL

        Returns:
            LLM 客户端实例
        """
        # 从环境变量读取配置
        if not api_key:
            api_key = os.getenv("LLM_API_KEY")

        if not api_key:
            logger.warning("未配置 LLM_API_KEY，LLM 功能将不可用")
            return None

        if provider.lower() == "openai":
            model = model or os.getenv("LLM_MODEL_NAME", "gpt-3.5-turbo")
            base_url = base_url or os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
            return OpenAIClient(api_key, model, base_url)

        elif provider.lower() == "deepseek":
            model = model or os.getenv("LLM_MODEL_NAME", "deepseek-chat")
            base_url = base_url or os.getenv("LLM_BASE_URL", "https://api.deepseek.com")
            return DeepSeekClient(api_key, model, base_url)

        else:
            logger.error(f"不支持的 LLM 服务商: {provider}")
            return None


# 全局 LLM 客户端实例
_llm_client = None


def get_llm_client() -> Optional[LLMClient]:
    """获取全局 LLM 客户端"""
    global _llm_client

    if _llm_client is None:
        provider = os.getenv("LLM_PROVIDER", "deepseek")
        _llm_client = LLMFactory.create_client(provider)

    return _llm_client


async def invoke_llm(prompt: str) -> str:
    """
    调用 LLM

    Args:
        prompt: 提示词

    Returns:
        LLM 响应
    """
    client = get_llm_client()

    if client is None:
        logger.warning("LLM 客户端未初始化")
        return ""

    return await client.invoke(prompt)


async def stream_invoke_llm(prompt: str):
    """
    流式调用 LLM

    Args:
        prompt: 提示词

    Yields:
        LLM 响应片段
    """
    client = get_llm_client()

    if client is None:
        logger.warning("LLM 客户端未初始化")
        return

    async for chunk in client.stream_invoke(prompt):
        yield chunk
