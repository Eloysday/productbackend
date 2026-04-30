#!/bin/bash

# FastUMI API 上传到 GitHub 脚本
REPO_URL="https://github.com/LumosRobot/lumos_fastumi_data_market.git"

echo "============================================"
echo " 上传 FastUMI API 到 GitHub"
echo "============================================"
echo ""

# 检查是否已初始化 git
if [ ! -d ".git" ]; then
    echo "1. 初始化 Git 仓库..."
    git init
    git config user.email "your-email@example.com"
    git config user.name "Your Name"
fi

# 添加所有文件
echo "2. 添加所有文件..."
git add .

# 提交
echo "3. 提交代码..."
git commit -m "Initial commit: FastUMI API FastAPI service"

# 添加远程仓库
echo "4. 添加远程仓库..."
git remote add origin $REPO_URL

# 推送到默认分支（Git 自动创建）
echo "5. 推送到 GitHub..."
git push -u origin main

echo ""
echo "============================================"
echo " 上传完成!"
echo "============================================"
echo "仓库地址: $REPO_URL"
echo ""