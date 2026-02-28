#!/bin/bash

# MindSpider 启动脚本

echo "================================"
echo "MindSpider 舆情爬虫系统"
echo "================================"
echo ""

# 激活 conda 环境
source /opt/anaconda3/bin/activate mindspider

# 检查是否在 MediaCrawler 目录
if [ ! -f "backend.py" ]; then
    echo "错误: 请在 MediaCrawler 目录下运行此脚本"
    exit 1
fi

# 创建日志目录
mkdir -p logs

echo "启动后端 API 服务..."
echo "后端地址: http://localhost:8000"
echo ""

# 启动后端
python backend.py
