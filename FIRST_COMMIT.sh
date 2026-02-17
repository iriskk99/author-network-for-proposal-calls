#!/bin/bash
# 全新的 First Commit 脚本

echo "=========================================="
echo "准备全新的 First Commit"
echo "=========================================="
echo ""

# 1. 检查是否已有 Git 仓库
if [ -d ".git" ]; then
    echo "⚠️  检测到已有 Git 仓库"
    read -p "是否删除现有仓库并重新开始？(y/n): " confirm
    if [ "$confirm" = "y" ]; then
        echo "删除现有 Git 仓库..."
        rm -rf .git
        echo "✓ 已删除"
    else
        echo "取消操作"
        exit 1
    fi
fi

echo ""
echo "1. 初始化 Git 仓库..."
git init
echo "✓ Git 仓库已初始化"

echo ""
echo "2. 添加所有文件..."
git add .
echo "✓ 所有文件已添加"

echo ""
echo "3. 检查文件状态..."
echo "待提交的文件数: $(git status --short | wc -l | xargs)"
echo ""
echo "主要文件:"
git status --short | head -20

echo ""
echo "4. 创建 First Commit..."
git commit -m "Initial commit: UA Faculty Team Matching System

Features:
- Streamlit Web application for proposal team matching
- LLM-based proposal analysis using OpenAI
- OpenAlex API integration for faculty data
- Network science-based team recommendation algorithm
- PDF proposal parsing and extraction
- Comprehensive team matching with rationale generation

Core Components:
- app.py: Main Streamlit web application
- team_matcher.py: Core matching algorithm
- openai_integration.py: OpenAI API integration
- openalex_author_fetcher.py: OpenAlex API integration
- faculty_data_collector.py: Faculty data management
- generate_full_report.py: Report generation script"

echo ""
echo "✓ First Commit 已创建"

echo ""
echo "5. 检查提交..."
git log --oneline -1

echo ""
echo "=========================================="
echo "完成！"
echo "=========================================="
echo ""
echo "下一步："
echo "1. 添加远程仓库:"
echo "   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git"
echo ""
echo "2. 推送到 GitHub:"
echo "   git push -u origin main"
echo ""

