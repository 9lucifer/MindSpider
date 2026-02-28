# -*- coding: utf-8 -*-
"""
MindSpider 配置管理
"""

from pydantic_settings import BaseSettings
from typing import Optional
from pydantic import Field
from pathlib import Path

PROJECT_ROOT: Path = Path(__file__).resolve().parent
CWD_ENV: Path = Path.cwd() / ".env"
ENV_FILE: str = str(CWD_ENV if CWD_ENV.exists() else (PROJECT_ROOT / ".env"))


class Settings(BaseSettings):
    """全局配置"""

    # 数据库配置
    DB_HOST: str = Field("localhost", description="数据库主机")
    DB_PORT: int = Field(3306, description="数据库端口")
    DB_USER: str = Field("mindspider", description="数据库用户名")
    DB_PASSWORD: str = Field("mindspider123", description="数据库密码")
    DB_NAME: str = Field("mindspider", description="数据库名称")
    DB_CHARSET: str = Field("utf8mb4", description="数据库字符集")

    # Redis 配置
    REDIS_HOST: str = Field("localhost", description="Redis主机")
    REDIS_PORT: int = Field(6379, description="Redis端口")
    REDIS_DB: int = Field(0, description="Redis数据库")

    # LLM 配置
    LLM_API_KEY: Optional[str] = Field(None, description="LLM API密钥")
    LLM_BASE_URL: Optional[str] = Field("https://api.deepseek.com", description="LLM API基础URL")
    LLM_MODEL_NAME: Optional[str] = Field("deepseek-chat", description="LLM模型名称")

    # 爬虫配置
    CRAWLER_TIMEOUT: int = Field(30, description="爬虫超时时间（秒）")
    CRAWLER_RETRY_COUNT: int = Field(3, description="爬虫重试次数")
    CRAWLER_DELAY: float = Field(1.0, description="爬虫请求延迟（秒）")
    CRAWLER_HEADLESS: bool = Field(True, description="是否使用无头浏览器")
    CRAWLER_USER_AGENT: str = Field(
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        description="爬虫User-Agent"
    )

    # 代理配置
    PROXY_ENABLED: bool = Field(False, description="是否启用代理")
    PROXY_URL: Optional[str] = Field(None, description="代理URL")

    # 日志配置
    LOG_LEVEL: str = Field("INFO", description="日志级别")
    LOG_DIR: str = Field("logs", description="日志目录")

    # 新闻API配置
    NEWS_API_BASE_URL: str = Field(
        "https://newsnow.busiyi.world",
        description="新闻API基础URL"
    )

    class Config:
        env_file = ENV_FILE
        env_prefix = ""
        case_sensitive = False
        extra = "allow"


settings = Settings()
