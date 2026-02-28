# MindSpider 快速开始指南

## 📋 项目已完成

已在 `/Users/heybox/Desktop/MindSpider` 目录创建完整的真实可用爬虫系统。

## 🎯 项目特点

✅ **真实可用** - 使用 Playwright 进行真实浏览器爬取
✅ **多平台支持** - 微博、抖音、小红书、B站、知乎
✅ **话题提取** - 集成 LLM 自动提取热点话题
✅ **新闻收集** - 从 12+ 个新闻源收集热点
✅ **Docker 支持** - 一键启动 MySQL 和 Redis
✅ **异步处理** - 高效的异步爬取
✅ **完整日志** - 详细的操作日志

## 📁 项目结构

```
MindSpider/
├── main.py                  # 主程序入口
├── config.py                # 配置管理
├── database.py              # 数据库模型（SQLAlchemy ORM）
├── news_collector.py        # 新闻收集模块（12+新闻源）
├── topic_extractor.py       # 话题提取模块（LLM集成）
├── crawler.py               # 爬虫实现（Playwright）
├── requirements.txt         # 依赖包列表
├── .env                     # 环境变量配置
├── docker-compose.yml       # Docker 配置（MySQL + Redis）
├── init.sql                 # 数据库初始化脚本
├── logs/                    # 日志目录
└── README.md                # 项目文档
```

## 🚀 立即开始（5分钟）

### 第 1 步：启动 Docker 容器

```bash
cd /Users/heybox/Desktop/MindSpider

# 启动 MySQL 和 Redis
docker-compose up -d

# 检查容器状态
docker-compose ps
```

**预期输出：**
```
NAME                  STATUS
mindspider-mysql      Up (healthy)
mindspider-redis      Up (healthy)
```

### 第 2 步：安装依赖

```bash
# 安装 Python 依赖
pip install -r requirements.txt

# 安装 Playwright 浏览器驱动
playwright install chromium
```

### 第 3 步：初始化数据库

```bash
python main.py --init-db
```

**预期输出：**
```
2026-02-01 10:00:00 | INFO     | database:init_database:XXX - 数据库表初始化成功
```

### 第 4 步：检查数据库连接

```bash
python main.py --check-db
```

**预期输出：**
```
2026-02-01 10:00:01 | INFO     | main:check_database:XXX - 数据库连接正常
```

### 第 5 步：收集新闻

```bash
python main.py --collect-news
```

**预期输出：**
```
2026-02-01 10:00:02 | INFO     | news_collector:run_daily_collection:XXX - 开始每日新闻收集
2026-02-01 10:00:05 | INFO     | news_collector:run_daily_collection:XXX - 新闻收集完成: 共收集 XXX 条新闻，保存 XXX 条
```

### 第 6 步：提取话题

```bash
python main.py --extract-topics
```

**预期输出：**
```
2026-02-01 10:00:10 | INFO     | topic_extractor:run_daily_extraction:XXX - 开始每日话题提取
2026-02-01 10:00:15 | INFO     | topic_extractor:run_daily_extraction:XXX - 话题提取完成: 共提取 XXX 个话题，保存 XXX 个
```

### 第 7 步：爬取内容

```bash
# 爬取单个关键词
python main.py --crawl --keywords "AI" --platforms weibo

# 爬取多个关键词
python main.py --crawl --keywords "AI" "大模型" "ChatGPT" --platforms weibo douyin xhs

# 指定最大结果数
python main.py --crawl --keywords "AI" --platforms weibo --max-results 100
```

**预期输出：**
```
2026-02-01 10:00:20 | INFO     | crawler:crawl:XXX - 开始爬取 weibo - AI
2026-02-01 10:00:25 | INFO     | crawler:crawl:XXX - weibo 爬取完成，共 XX 条
```

## 📊 完整工作流程

```bash
# 一键运行完整工作流程（收集新闻 -> 提取话题 -> 爬取内容）
python main.py --complete --keywords "AI" "大模型" --platforms weibo douyin xhs
```

## 🔧 核心功能说明

### 1. 新闻收集模块 (`news_collector.py`)

**功能**：从 12+ 个新闻源收集热点新闻

**支持的新闻源**：
- 微博热搜
- 知乎热榜
- B站热搜
- 抖音热榜
- 今日头条
- GitHub 趋势
- 酷安热榜
- 百度贴吧
- 华尔街见闻
- 澎湃新闻
- 财联社
- 雪球热榜

**工作流程**：
```
获取新闻 -> 解析数据 -> 保存到数据库
```

### 2. 话题提取模块 (`topic_extractor.py`)

**功能**：使用 LLM 从新闻中自动提取热点话题

**支持两种模式**：
- **LLM 模式**：使用 OpenAI 兼容 API（需配置 API 密钥）
- **简单模式**：基于关键词的简单提取（无需 API）

**提取内容**：
- 话题名称
- 关键词列表
- 话题描述

### 3. 爬虫模块 (`crawler.py`)

**功能**：使用 Playwright 进行真实浏览器爬取

**支持的平台**：
- 微博 (weibo)
- 抖音 (douyin)
- 小红书 (xhs)
- B站 (bilibili)
- 知乎 (zhihu)

**爬取内容**：
- 标题/内容
- 作者信息
- 互动数据（点赞、评论、分享）
- 发布时间
- 链接

### 4. 数据库模块 (`database.py`)

**功能**：使用 SQLAlchemy ORM 管理数据

**核心表**：
- `daily_news` - 每日新闻
- `daily_topics` - 每日话题
- `crawl_tasks` - 爬取任务
- `crawled_content` - 爬取内容
- `weibo_content` - 微博内容
- `douyin_content` - 抖音内容
- `xhs_content` - 小红书内容
- `bilibili_content` - B站内容
- `zhihu_content` - 知乎内容

## 💻 命令参考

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

### 高级用法

```bash
# 指定平台
python main.py --crawl --keywords "AI" --platforms weibo douyin xhs

# 指定最大结果数
python main.py --crawl --keywords "AI" --max-results 100

# 组合使用
python main.py --crawl --keywords "AI" "大模型" "ChatGPT" \
  --platforms weibo douyin xhs bilibili zhihu \
  --max-results 50
```

## 🐳 Docker 命令

```bash
# 启动容器
docker-compose up -d

# 查看容器状态
docker-compose ps

# 查看日志
docker-compose logs -f mysql
docker-compose logs -f redis

# 停止容器
docker-compose down

# 删除数据卷（清空数据）
docker-compose down -v

# 重启容器
docker-compose restart
```

## 📊 查看数据

### 查看日志

```bash
# 实时查看日志
tail -f logs/mindspider.log

# 查看最后 100 行
tail -100 logs/mindspider.log

# 搜索特定内容
grep "ERROR" logs/mindspider.log
grep "weibo" logs/mindspider.log
```

### 查看数据库

```bash
# 连接到 MySQL
mysql -h localhost -u mindspider -p mindspider

# 查看表
SHOW TABLES;

# 查看新闻
SELECT * FROM daily_news LIMIT 10;

# 查看话题
SELECT * FROM daily_topics LIMIT 10;

# 查看爬取内容
SELECT * FROM crawled_content LIMIT 10;

# 查看微博内容
SELECT * FROM weibo_content LIMIT 10;
```

## 🔌 与 Java 集成

### 方案 1：REST API（推荐）

创建 `api.py`：

```python
from flask import Flask, request, jsonify
import asyncio
from main import MindSpider

app = Flask(__name__)
spider = MindSpider()

@app.route('/api/crawl', methods=['POST'])
def crawl():
    data = request.json
    keywords = data.get('keywords', [])
    platforms = data.get('platforms', ['weibo', 'douyin'])

    results = asyncio.run(spider.crawl_keywords(
        keywords,
        platforms=platforms,
        max_results=50
    ))

    return jsonify({'status': 'success', 'data': results})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
```

启动 API 服务：
```bash
pip install flask
python api.py
```

Java 调用示例：
```java
HttpClient client = HttpClient.newHttpClient();
HttpRequest request = HttpRequest.newBuilder()
    .uri(URI.create("http://localhost:5000/api/crawl"))
    .header("Content-Type", "application/json")
    .POST(HttpRequest.BodyPublishers.ofString(
        "{\"keywords\": [\"AI\"], \"platforms\": [\"weibo\"]}"
    ))
    .build();

HttpResponse<String> response = client.send(request,
    HttpResponse.BodyHandlers.ofString());
System.out.println(response.body());
```

### 方案 2：直接调用 Python

在 Java 中调用 Python 脚本：

```java
ProcessBuilder pb = new ProcessBuilder(
    "python", "/path/to/MindSpider/main.py",
    "--crawl",
    "--keywords", "AI", "大模型",
    "--platforms", "weibo", "douyin"
);
Process process = pb.start();
```

## ⚙️ 配置说明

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

如果要使用 LLM 进行话题提取：

```env
LLM_API_KEY=sk-your-api-key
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

## 🚨 常见问题

### Q1: Docker 容器启动失败？

**A**: 检查端口是否被占用
```bash
# 查看占用 3306 端口的进程
lsof -i :3306

# 查看占用 6379 端口的进程
lsof -i :6379
```

### Q2: 数据库连接失败？

**A**: 确保容器已启动且健康
```bash
docker-compose ps
docker-compose logs mysql
```

### Q3: Playwright 安装失败？

**A**: 重新安装浏览器驱动
```bash
playwright install chromium --with-deps
```

### Q4: 爬虫无法访问网站？

**A**:
- 检查网络连接
- 尝试启用代理
- 增加延迟时间

### Q5: 如何使用 LLM 进行话题提取？

**A**:
1. 获取 API 密钥（如 DeepSeek）
2. 配置 `.env` 文件
3. 运行 `python main.py --extract-topics`

## 📈 性能指标

| 指标 | 值 |
|------|-----|
| 新闻源数量 | 12+ |
| 支持平台 | 5 个 |
| 数据库连接池 | 10 |
| 爬虫超时 | 30 秒 |
| 自动重试 | 3 次 |
| 请求延迟 | 1 秒 |
| 日志轮转 | 500 MB |

## 🎯 下一步开发

### 短期（1-2周）

- [ ] 添加代理支持
- [ ] 实现登录认证
- [ ] 添加更多平台爬虫
- [ ] 开发 REST API 接口

### 中期（2-4周）

- [ ] 情感分析功能
- [ ] 热度计算算法
- [ ] 数据可视化
- [ ] 监控和告警

### 长期（1-3个月）

- [ ] 分布式爬虫
- [ ] 任务队列（Celery）
- [ ] 机器学习集成
- [ ] 性能优化

## 📞 支持

- 查看日志：`tail -f logs/mindspider.log`
- 查看文档：`README.md`
- 检查配置：`.env`

## ⚠️ 免责声明

本项目仅供学习研究使用，请遵守以下原则：

1. 不得用于任何商业用途
2. 使用时应遵守目标平台的使用条款和 robots.txt 规则
3. 不得进行大规模爬取或对平台造成运营干扰
4. 应合理控制请求频率
5. 不得用于任何非法或不当的用途

---

**现在就开始使用 MindSpider！** 🚀

```bash
cd /Users/heybox/Desktop/MindSpider
docker-compose up -d
python main.py --init-db
python main.py --collect-news
```
