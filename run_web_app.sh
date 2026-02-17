#!/bin/bash
# 运行 Web 应用的脚本

echo "启动 UA Faculty Team Matching Web App..."
echo ""

# 检查依赖
echo "检查依赖..."
pip install -q streamlit openai networkx requests pandas PyPDF2 2>/dev/null || {
    echo "安装依赖..."
    pip install -r requirements_web.txt
}

echo ""
echo "启动 Web 应用..."
echo "访问: http://localhost:8501"
echo ""

streamlit run app.py

