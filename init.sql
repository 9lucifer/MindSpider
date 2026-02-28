-- MindSpider 数据库初始化脚本

-- 每日新闻表
CREATE TABLE IF NOT EXISTS daily_news (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(500) NOT NULL,
    content LONGTEXT,
    source VARCHAR(100) NOT NULL COMMENT '新闻来源：weibo, zhihu, bilibili等',
    url VARCHAR(500) UNIQUE,
    publish_time DATETIME,
    hot_score FLOAT DEFAULT 0 COMMENT '热度分数',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_source (source),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 每日话题表
CREATE TABLE IF NOT EXISTS daily_topics (
    id INT AUTO_INCREMENT PRIMARY KEY,
    topic_name VARCHAR(200) NOT NULL,
    keywords LONGTEXT COMMENT 'JSON格式的关键词列表',
    description LONGTEXT,
    topic_date VARCHAR(10) NOT NULL COMMENT 'YYYY-MM-DD',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_topic_date (topic_date),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 爬取任务表
CREATE TABLE IF NOT EXISTS crawl_tasks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    platform VARCHAR(50) NOT NULL COMMENT 'weibo, douyin, xhs等',
    keyword VARCHAR(200) NOT NULL,
    status VARCHAR(20) DEFAULT 'pending' COMMENT 'pending, running, completed, failed',
    total_count INT DEFAULT 0,
    crawled_count INT DEFAULT 0,
    error_message LONGTEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_platform (platform),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 爬取内容表
CREATE TABLE IF NOT EXISTS crawled_content (
    id INT AUTO_INCREMENT PRIMARY KEY,
    platform VARCHAR(50) NOT NULL,
    content_id VARCHAR(200) UNIQUE,
    title VARCHAR(500),
    content LONGTEXT,
    author VARCHAR(200),
    likes INT DEFAULT 0,
    comments INT DEFAULT 0,
    shares INT DEFAULT 0,
    url VARCHAR(500),
    publish_time DATETIME,
    crawl_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_platform (platform),
    INDEX idx_content_id (content_id),
    INDEX idx_crawl_time (crawl_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 微博内容表
CREATE TABLE IF NOT EXISTS weibo_content (
    id INT AUTO_INCREMENT PRIMARY KEY,
    weibo_id VARCHAR(100) UNIQUE,
    content LONGTEXT,
    author VARCHAR(200),
    author_id VARCHAR(100),
    likes INT DEFAULT 0,
    comments INT DEFAULT 0,
    reposts INT DEFAULT 0,
    url VARCHAR(500),
    publish_time DATETIME,
    crawl_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_weibo_id (weibo_id),
    INDEX idx_author_id (author_id),
    INDEX idx_crawl_time (crawl_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 抖音内容表
CREATE TABLE IF NOT EXISTS douyin_content (
    id INT AUTO_INCREMENT PRIMARY KEY,
    aweme_id VARCHAR(100) UNIQUE,
    title VARCHAR(500),
    content LONGTEXT,
    author VARCHAR(200),
    author_id VARCHAR(100),
    likes INT DEFAULT 0,
    comments INT DEFAULT 0,
    shares INT DEFAULT 0,
    video_url VARCHAR(500),
    cover_url VARCHAR(500),
    publish_time DATETIME,
    crawl_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_aweme_id (aweme_id),
    INDEX idx_author_id (author_id),
    INDEX idx_crawl_time (crawl_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 小红书内容表
CREATE TABLE IF NOT EXISTS xhs_content (
    id INT AUTO_INCREMENT PRIMARY KEY,
    note_id VARCHAR(100) UNIQUE,
    title VARCHAR(500),
    content LONGTEXT,
    author VARCHAR(200),
    author_id VARCHAR(100),
    likes INT DEFAULT 0,
    comments INT DEFAULT 0,
    shares INT DEFAULT 0,
    image_urls LONGTEXT COMMENT 'JSON格式的图片URL列表',
    publish_time DATETIME,
    crawl_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_note_id (note_id),
    INDEX idx_author_id (author_id),
    INDEX idx_crawl_time (crawl_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- B站内容表
CREATE TABLE IF NOT EXISTS bilibili_content (
    id INT AUTO_INCREMENT PRIMARY KEY,
    video_id VARCHAR(100) UNIQUE,
    title VARCHAR(500),
    description LONGTEXT,
    author VARCHAR(200),
    author_id VARCHAR(100),
    likes INT DEFAULT 0,
    comments INT DEFAULT 0,
    shares INT DEFAULT 0,
    video_url VARCHAR(500),
    cover_url VARCHAR(500),
    publish_time DATETIME,
    crawl_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_video_id (video_id),
    INDEX idx_author_id (author_id),
    INDEX idx_crawl_time (crawl_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 知乎内容表
CREATE TABLE IF NOT EXISTS zhihu_content (
    id INT AUTO_INCREMENT PRIMARY KEY,
    content_id VARCHAR(100) UNIQUE,
    title VARCHAR(500),
    content LONGTEXT,
    author VARCHAR(200),
    author_id VARCHAR(100),
    likes INT DEFAULT 0,
    comments INT DEFAULT 0,
    url VARCHAR(500),
    publish_time DATETIME,
    crawl_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_content_id (content_id),
    INDEX idx_author_id (author_id),
    INDEX idx_crawl_time (crawl_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
