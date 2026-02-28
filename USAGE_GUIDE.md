# MindSpider 项目 - 最终使用指南

## 🎉 项目已完成！

已在 `/Users/heybox/Desktop/MindSpider` 创建完整的**真实可用的舆情爬虫系统**。

## 📊 项目概览

| 项目 | 详情 |
|------|------|
| **项目名称** | MindSpider - AI 驱动的舆情爬虫系统 |
| **项目位置** | `/Users/heybox/Desktop/MindSpider` |
| **项目状态** | ✅ 完成并可用 |
| **代码行数** | ~2000+ 行 |
| **支持平台** | 5 个（微博、抖音、小红书、B站、知乎） |
| **新闻源** | 12+ 个 |
| **数据库表** | 9 个 |
| **文件数量** | 13 个 |

## 📁 项目文件说明

```
MindSpider/
├── main.py                  # 主程序入口 - 命令行工具
├── config.py                # 配置管理 - 环境变量加载
├── database.py              # 数据库模块 - SQLAlchemy ORM
├── news_collector.py        # 新闻收集 - 12+ 新闻源
├── topic_extractor.py       # 话题提取 - LLM 集成
├── crawler.py               # 爬虫实现 - Playwright 浏览器自动化
├── requirements.txt         # 依赖包列表
├── .env                     # 环境变量配置
├── docker-compose.yml       # Docker 配置（MySQL + Redis）
├── init.sql                 # 数据库初始化脚本
├── README.md                # 项目文档
├── QUICKSTART.md            # 快速开始指南
├── PROJECT_COMPLETE.md      # 项目完成总结
└── logs/                    # 日志目录
```

## 🚀 5分钟快速开始

### 步骤 1：启动 Docker 容器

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

### 步骤 2：安装依赖

```bash
# 安装 Python 依赖
pip install -r requirements.txt

# 安装 Playwright 浏览器驱动
playwright install chromium
```

### 步骤 3：初始化数据库

```bash
python main.py --init-db
```

### 步骤 4：开始使用

```bash
# 收集新闻
python main.py --collect-news

# 提取话题
python main.py --extract-topics

# 爬取内容
python main.py --crawl --keywords "AI" --platforms weibo douyin

# 完整工作流程
python main.py --complete --keywords "AI" "大模型" --platforms weibo douyin xhs
```

## 💻 常用命令

### 基本操作

```bash
# 初始化数据库
python main.py --init-db

# 检查数据库连接
python main.py --check-db

# 查看帮助
python main.py --help
```

### 数据收集

```bash
# 收集新闻（从 12+ 新闻源）
python main.py --collect-news

# 提取话题（使用 LLM 或简单模式）
python main.py --extract-topics

# 爬取内容（使用 Playwright）
python main.py --crawl --keywords "AI" --platforms weibo douyin

# 完整工作流程
python main.py --complete --keywords "AI" "大模型" --platforms weibo douyin xhs
```

### 高级用法

```bash
# 指定多个关键词
python main.py --crawl --keywords "AI" "大模型" "ChatGPT" "人工智能"

# 指定多个平台
python main.py --crawl --keywords "AI" --platforms weibo douyin xhs bilibili zhihu

# 指定最大结果数
python main.py --crawl --keywords "AI" --max-results 100

# 组合使用
python main.py --crawl \
  --keywords "AI" "大模型" "ChatGPT" \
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

## 📊 核心功能说明

### 1️⃣ 新闻收集模块

**功能**：从 12+ 个新闻源自动收集热点新闻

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

**使用方式**：
```bash
python main.py --collect-news
```

### 2️⃣ 话题提取模块

**功能**：使用 LLM 从新闻中自动提取热点话题

**支持两种模式**：
- **LLM 模式**：使用 OpenAI 兼容 API（需配置 API 密钥）
- **简单模式**：基于关键词的简单提取（无需 API）

**使用方式**：
```bash
python main.py --extract-topics
```

**配置 LLM（可选）**：
编辑 `.env` 文件：
```env
LLM_API_KEY=your_api_key
LLM_BASE_URL=https://api.deepseek.com
LLM_MODEL_NAME=deepseek-chat
```

### 3️⃣ 爬虫模块

**功能**：使用 Playwright 进行真实浏览器爬取

**支持的平台**：
- 微博 (weibo)
- 抖音 (douyin)
- 小红书 (xhs)
- B站 (bilibili)
- 知乎 (zhihu)

**使用方式**：
```bash
# 爬取单个平台
python main.py --crawl --keywords "AI" --platforms weibo

# 爬取多个平台
python main.py --crawl --keywords "AI" --platforms weibo douyin xhs

# 指定最大结果数
python main.py --crawl --keywords "AI" --max-results 100
```

### 4️⃣ 数据库模块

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

## 📈 查看数据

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

启动 API：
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

```java
ProcessBuilder pb = new ProcessBuilder(
    "python", "/Users/heybox/Desktop/MindSpider/main.py",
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
DB_CHARSET=utf8mb4
```

### Redis 配置

```env
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
```

### 爬虫配置

```env
CRAWLER_TIMEOUT=30              # 超时时间（秒）
CRAWLER_RETRY_COUNT=3           # 重试次数
CRAWLER_DELAY=1.0               # 请求延迟（秒）
CRAWLER_HEADLESS=true           # 是否使用无头浏览器
CRAWLER_USER_AGENT=Mozilla/5.0  # User-Agent
```

### 日志配置

```env
LOG_LEVEL=INFO                  # 日志级别
LOG_DIR=logs                    # 日志目录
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

## 📚 文档导航

| 文档 | 说明 |
|------|------|
| `README.md` | 项目完整文档 |
| `QUICKSTART.md` | 快速开始指南 |
| `PROJECT_COMPLETE.md` | 项目完成总结 |
| `USAGE_GUIDE.md` | 本文件 - 使用指南 |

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

## 📞 技术支持

### 查看日志

```bash
tail -f logs/mindspider.log
```

### 检查配置

```bash
cat .env
```

### 查看数据库

```bash
mysql -h localhost -u mindspider -p mindspider
```

## ⚠️ 免责声明

本项目仅供学习研究使用，请遵守以下原则：

1. 不得用于任何商业用途
2. 使用时应遵守目标平台的使用条款和 robots.txt 规则
3. 不得进行大规模爬取或对平台造成运营干扰
4. 应合理控制请求频率
5. 不得用于任何非法或不当的用途

## 📄 许可证

GPL-2.0

---

## 🎉 现在就开始使用！

```bash
# 进入项目目录
cd /Users/heybox/Desktop/MindSpider

# 启动 Docker
docker-compose up -d

# 安装依赖
pip install -r requirements.txt
playwright install chromium

# 初始化数据库
python main.py --init-db

# 收集新闻
python main.py --collect-news

# 提取话题
python main.py --extract-topics

# 爬取内容
python main.py --crawl --keywords "AI" --platforms weibo douyin
```

**祝你使用愉快！** 🚀

---

**项目创建时间**: 2026-02-01
**项目版本**: 1.0.0
**项目状态**: ✅ 完成并可用
