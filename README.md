# MindSpider - AI 驱动的舆情爬虫系统

一个基于 Python 的真实可用的舆情爬虫系统，支持多平台内容采集、话题提取和数据分析。

## 🎯 项目特性

- ✅ **真实爬虫实现** - 使用 Playwright 进行浏览器自动化爬取
- ✅ **多平台支持** - 微博、抖音、小红书、B站、知乎
- ✅ **话题提取** - 使用 LLM 从新闻中自动提取热点话题
- ✅ **新闻收集** - 从 12+ 个新闻源收集热点新闻
- ✅ **Docker 支持** - 一键启动 MySQL 和 Redis
- ✅ **异步处理** - 高效的异步爬取和数据处理
- ✅ **完整日志** - 详细的操作日志记录

## 🚀 快速开始

### 1. 启动 Docker 容器

```bash
cd /Users/heybox/Desktop/MindSpider

# 启动 MySQL 和 Redis
docker-compose up -d

# 检查容器状态
docker-compose ps
```

### 2. 安装依赖

```bash
# 安装 Python 依赖
pip install -r requirements.txt

# 安装 Playwright 浏览器驱动
playwright install chromium
```

### 3. 初始化数据库

```bash
python main.py --init-db
```

### 4. 检查数据库连接

```bash
python main.py --check-db
```

### 5. 开始使用

```bash
# 收集新闻
python main.py --collect-news

# 提取话题
python main.py --extract-topics

# 爬取关键词内容
python main.py --crawl --keywords "AI" "大模型" --platforms weibo douyin

# 运行完整工作流程
python main.py --complete --keywords "AI" "大模型" --platforms weibo douyin
```

## 📋 命令说明

### 基本命令

```bash
# 初始化数据库
python main.py --init-db

# 检查数据库连接
python main.py --check-db

# 收集新闻
python main.py --collect-news

# 提取话题
python main.py --extract-topics

# 爬取内容
python main.py --crawl --keywords <keyword1> <keyword2> ...

# 完整工作流程
python main.py --complete --keywords <keyword1> <keyword2> ...
```

### 参数说明

| 参数 | 说明 | 示例 |
|------|------|------|
| `--keywords` | 要爬取的关键词 | `--keywords "AI" "大模型"` |
| `--platforms` | 目标平台 | `--platforms weibo douyin xhs` |
| `--max-results` | 每个平台最大结果数 | `--max-results 100` |

### 支持的平台

| 平台代码 | 平台名称 |
|---------|---------|
| weibo | 微博 |
| douyin | 抖音 |
| xhs | 小红书 |
| bilibili | B站 |
| zhihu | 知乎 |

## 📊 工作流程

```
┌─────────────────────────────────────────────────────────┐
│                    用户输入                               │
│              (关键词、平台、参数等)                       │
└────────────────────┬────────────────────────────────────┘
                     │
        ┌────────────┴────────────┐
        │                         │
┌───────▼──────────┐    ┌────────▼──────────┐
│  新闻收集模块    │    │   话题提取模块     │
│ (NewsCollector)  │    │ (TopicExtractor)   │
└───────┬──────────┘    └────────┬──────────┘
        │                        │
        └────────────┬───────────┘
                     │
        ┌────────────▼────────────┐
        │   爬虫管理器            │
        │ (CrawlerManager)        │
        │                         │
    ┌───┴────┬────────┬────────┐
    │         │        │        │
┌───▼──┐ ┌───▼──┐ ┌───▼──┐ ┌──▼───┐
│微博  │ │抖音  │ │小红书│ │B站   │
│爬虫  │ │爬虫  │ │爬虫  │ │爬虫  │
└──────┘ └──────┘ └──────┘ └──────┘
        │
┌───────▼──────────────────────┐
│   数据库存储                  │
│  (MySQL + SQLAlchemy ORM)    │
└──────────────────────────────┘
```

## 🏗️ 项目结构

```
MindSpider/
├── main.py                  # 主程序入口
├── config.py                # 配置管理
├── database.py              # 数据库模型和管理
├── news_collector.py        # 新闻收集模块
├── topic_extractor.py       # 话题提取模块
├── crawler.py               # 爬虫实现
├── requirements.txt         # 依赖包列表
├── .env                     # 环境变量配置
├── docker-compose.yml       # Docker 配置
├── init.sql                 # 数据库初始化脚本
├── logs/                    # 日志目录
└── README.md                # 项目文档
```

## 🔧 配置说明

### 数据库配置

编辑 `.env` 文件：

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=mindspider
DB_PASSWORD=mindspider123
DB_NAME=mindspider
```

### LLM 配置（可选）

如果要使用 LLM 进行话题提取，配置以下参数：

```env
LLM_API_KEY=your_api_key
LLM_BASE_URL=https://api.deepseek.com
LLM_MODEL_NAME=deepseek-chat
```

### 爬虫配置

```env
CRAWLER_TIMEOUT=30              # 超时时间（秒）
CRAWLER_RETRY_COUNT=3           # 重试次数
CRAWLER_DELAY=1.0               # 请求延迟（秒）
CRAWLER_HEADLESS=true           # 是否使用无头浏览器
```

## 📚 核心模块说明

### 1. 新闻收集模块 (`news_collector.py`)

从 12+ 个新闻源收集热点新闻：
- 微博热搜
- 知乎热榜
- B站热搜
- 抖音热榜
- 今日头条
- GitHub 趋势
- 等等

### 2. 话题提取模块 (`topic_extractor.py`)

使用 LLM 从新闻中提取热点话题：
- 自动识别热点话题
- 生成关键词列表
- 生成话题描述

### 3. 爬虫模块 (`crawler.py`)

使用 Playwright 进行真实爬取：
- 微博爬虫
- 抖音爬虫
- 小红书爬虫
- B站爬虫
- 知乎爬虫

### 4. 数据库模块 (`database.py`)

使用 SQLAlchemy ORM 管理数据：
- 新闻表
- 话题表
- 爬取任务表
- 各平台内容表

## 🐳 Docker 命令

```bash
# 启动容器
docker-compose up -d

# 查看容器状态
docker-compose ps

# 查看日志
docker-compose logs -f mysql

# 停止容器
docker-compose down

# 删除数据卷
docker-compose down -v
```

## 📊 数据库表说明

### daily_news - 每日新闻表
存储从各新闻源收集的热点新闻

### daily_topics - 每日话题表
存储 AI 提取的热点话题和关键词

### crawl_tasks - 爬取任务表
管理各平台的爬取任务状态

### crawled_content - 爬取内容表
存储爬取的通用内容

### 平台特定表
- weibo_content - 微博内容
- douyin_content - 抖音内容
- xhs_content - 小红书内容
- bilibili_content - B站内容
- zhihu_content - 知乎内容

## 🔍 查看日志

```bash
# 实时查看日志
tail -f logs/mindspider.log

# 查看最后 100 行
tail -100 logs/mindspider.log

# 搜索特定内容
grep "ERROR" logs/mindspider.log
```

## 🚨 常见问题

### Q: 数据库连接失败？
A: 确保 Docker 容器已启动，运行 `docker-compose ps` 检查

### Q: Playwright 安装失败？
A: 运行 `playwright install chromium` 安装浏览器驱动

### Q: 爬虫无法访问网站？
A: 检查网络连接，或启用代理配置

### Q: 如何使用 LLM 进行话题提取？
A: 配置 `.env` 文件中的 LLM 参数，需要有效的 API 密钥

## 📝 下一步开发

- [ ] 添加代理支持
- [ ] 实现登录认证
- [ ] 添加情感分析
- [ ] 实现数据可视化
- [ ] 添加 REST API 接口
- [ ] 支持分布式爬虫
- [ ] 集成 Redis 缓存

## ⚠️ 免责声明

本项目仅供学习研究使用，请遵守以下原则：

1. 不得用于任何商业用途
2. 使用时应遵守目标平台的使用条款和 robots.txt 规则
3. 不得进行大规模爬取或对平台造成运营干扰
4. 应合理控制请求频率，避免给目标平台带来不必要的负担
5. 不得用于任何非法或不当的用途

## 📄 许可证

GPL-2.0

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

**MindSpider** - 让舆情分析变得简单高效
