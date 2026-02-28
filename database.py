# -*- coding: utf-8 -*-
"""
数据库管理模块
"""

from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Float, Boolean, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime
from config import settings
from urllib.parse import quote_plus
import logging

logger = logging.getLogger(__name__)

Base = declarative_base()


class DailyNews(Base):
    """每日新闻表"""
    __tablename__ = 'daily_news'

    id = Column(Integer, primary_key=True)
    title = Column(String(500), nullable=False)
    content = Column(Text)
    source = Column(String(100), nullable=False)
    url = Column(String(500), unique=True)
    publish_time = Column(DateTime)
    hot_score = Column(Float, default=0)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    __table_args__ = (
        Index('idx_source', 'source'),
        Index('idx_created_at', 'created_at'),
    )


class DailyTopic(Base):
    """每日话题表"""
    __tablename__ = 'daily_topics'

    id = Column(Integer, primary_key=True)
    topic_name = Column(String(200), nullable=False)
    keywords = Column(Text)
    description = Column(Text)
    topic_date = Column(String(10), nullable=False)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    __table_args__ = (
        Index('idx_topic_date', 'topic_date'),
        Index('idx_created_at', 'created_at'),
    )


class CrawlTask(Base):
    """爬取任务表"""
    __tablename__ = 'crawl_tasks'

    id = Column(Integer, primary_key=True)
    platform = Column(String(50), nullable=False)
    keyword = Column(String(200), nullable=False)
    status = Column(String(20), default='pending')
    total_count = Column(Integer, default=0)
    crawled_count = Column(Integer, default=0)
    error_message = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    __table_args__ = (
        Index('idx_platform', 'platform'),
        Index('idx_status', 'status'),
        Index('idx_created_at', 'created_at'),
    )


class CrawledContent(Base):
    """爬取内容表"""
    __tablename__ = 'crawled_content'

    id = Column(Integer, primary_key=True)
    platform = Column(String(50), nullable=False)
    content_id = Column(String(200), unique=True)
    title = Column(String(500))
    content = Column(Text)
    author = Column(String(200))
    likes = Column(Integer, default=0)
    comments = Column(Integer, default=0)
    shares = Column(Integer, default=0)
    url = Column(String(500))
    publish_time = Column(DateTime)
    crawl_time = Column(DateTime, default=datetime.now)
    created_at = Column(DateTime, default=datetime.now)

    __table_args__ = (
        Index('idx_platform', 'platform'),
        Index('idx_content_id', 'content_id'),
        Index('idx_crawl_time', 'crawl_time'),
    )


class WeiboContent(Base):
    """微博内容表"""
    __tablename__ = 'weibo_content'

    id = Column(Integer, primary_key=True)
    weibo_id = Column(String(100), unique=True)
    content = Column(Text)
    author = Column(String(200))
    author_id = Column(String(100))
    likes = Column(Integer, default=0)
    comments = Column(Integer, default=0)
    reposts = Column(Integer, default=0)
    url = Column(String(500))
    publish_time = Column(DateTime)
    crawl_time = Column(DateTime, default=datetime.now)
    created_at = Column(DateTime, default=datetime.now)

    __table_args__ = (
        Index('idx_weibo_id', 'weibo_id'),
        Index('idx_author_id', 'author_id'),
        Index('idx_crawl_time', 'crawl_time'),
    )


class DouyinContent(Base):
    """抖音内容表"""
    __tablename__ = 'douyin_content'

    id = Column(Integer, primary_key=True)
    aweme_id = Column(String(100), unique=True)
    title = Column(String(500))
    content = Column(Text)
    author = Column(String(200))
    author_id = Column(String(100))
    likes = Column(Integer, default=0)
    comments = Column(Integer, default=0)
    shares = Column(Integer, default=0)
    video_url = Column(String(500))
    cover_url = Column(String(500))
    publish_time = Column(DateTime)
    crawl_time = Column(DateTime, default=datetime.now)
    created_at = Column(DateTime, default=datetime.now)

    __table_args__ = (
        Index('idx_aweme_id', 'aweme_id'),
        Index('idx_author_id', 'author_id'),
        Index('idx_crawl_time', 'crawl_time'),
    )


class XhsContent(Base):
    """小红书内容表"""
    __tablename__ = 'xhs_content'

    id = Column(Integer, primary_key=True)
    note_id = Column(String(100), unique=True)
    title = Column(String(500))
    content = Column(Text)
    author = Column(String(200))
    author_id = Column(String(100))
    likes = Column(Integer, default=0)
    comments = Column(Integer, default=0)
    shares = Column(Integer, default=0)
    image_urls = Column(Text)
    publish_time = Column(DateTime)
    crawl_time = Column(DateTime, default=datetime.now)
    created_at = Column(DateTime, default=datetime.now)

    __table_args__ = (
        Index('idx_note_id', 'note_id'),
        Index('idx_author_id', 'author_id'),
        Index('idx_crawl_time', 'crawl_time'),
    )


class BilibiliContent(Base):
    """B站内容表"""
    __tablename__ = 'bilibili_content'

    id = Column(Integer, primary_key=True)
    video_id = Column(String(100), unique=True)
    title = Column(String(500))
    description = Column(Text)
    author = Column(String(200))
    author_id = Column(String(100))
    likes = Column(Integer, default=0)
    comments = Column(Integer, default=0)
    shares = Column(Integer, default=0)
    video_url = Column(String(500))
    cover_url = Column(String(500))
    publish_time = Column(DateTime)
    crawl_time = Column(DateTime, default=datetime.now)
    created_at = Column(DateTime, default=datetime.now)

    __table_args__ = (
        Index('idx_video_id', 'video_id'),
        Index('idx_author_id', 'author_id'),
        Index('idx_crawl_time', 'crawl_time'),
    )


class ZhihuContent(Base):
    """知乎内容表"""
    __tablename__ = 'zhihu_content'

    id = Column(Integer, primary_key=True)
    content_id = Column(String(100), unique=True)
    title = Column(String(500))
    content = Column(Text)
    author = Column(String(200))
    author_id = Column(String(100))
    likes = Column(Integer, default=0)
    comments = Column(Integer, default=0)
    url = Column(String(500))
    publish_time = Column(DateTime)
    crawl_time = Column(DateTime, default=datetime.now)
    created_at = Column(DateTime, default=datetime.now)

    __table_args__ = (
        Index('idx_content_id', 'content_id'),
        Index('idx_author_id', 'author_id'),
        Index('idx_crawl_time', 'crawl_time'),
    )


class DatabaseManager:
    """数据库管理器"""

    def __init__(self):
        """初始化数据库连接"""
        self.engine = self._create_engine()
        self.SessionLocal = sessionmaker(bind=self.engine)

    def _create_engine(self):
        """创建数据库引擎"""
        db_url = (
            f"mysql+pymysql://{settings.DB_USER}:{quote_plus(settings.DB_PASSWORD)}"
            f"@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}?charset={settings.DB_CHARSET}"
        )
        return create_engine(db_url, pool_pre_ping=True, echo=False, pool_size=10, max_overflow=20)

    def init_database(self):
        """初始化数据库表"""
        try:
            Base.metadata.create_all(self.engine)
            logger.info("数据库表初始化成功")
            return True
        except Exception as e:
            logger.error(f"数据库初始化失败: {e}")
            return False

    def get_session(self) -> Session:
        """获取数据库会话"""
        return self.SessionLocal()

    def close(self):
        """关闭数据库连接"""
        self.engine.dispose()


# 全局数据库管理器实例
db_manager = DatabaseManager()
