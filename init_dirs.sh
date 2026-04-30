#!/bin/bash

# FastUMI API 目录初始化脚本
# 用于创建 Docker 部署所需的宿主机目录

echo "正在创建 FastUMI API 所需目录..."

# 创建日志目录
if [ ! -d "/opt/data/fastumi_logs" ]; then
    mkdir -p /opt/data/fastumi_logs
    echo "已创建日志目录: /opt/data/fastumi_logs"
else
    echo "日志目录已存在: /opt/data/fastumi_logs"
fi

# 创建数据库目录
if [ ! -d "/opt/data/fastumi_db" ]; then
    mkdir -p /opt/data/fastumi_db
    echo "已创建数据库目录: /opt/data/fastumi_db"
else
    echo "数据库目录已存在: /opt/data/fastumi_db"
fi

echo "目录创建完成!"
echo ""
echo "创建的目录:"
echo "  - /opt/data/fastumi_logs (日志)"
echo "  - /opt/data/fastumi_db  (数据库)"
