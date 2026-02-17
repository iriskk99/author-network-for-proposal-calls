#!/bin/bash
# 安装所有依赖的脚本

echo "=========================================="
echo "安装 UA Faculty Team Matcher 依赖"
echo "=========================================="
echo ""

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到 python3"
    exit 1
fi

echo "✓ 找到 Python: $(python3 --version)"
echo ""

# 安装 PDF 处理库
echo "安装 PDF 处理库..."
python3 -m pip install --user PyPDF2 pdfplumber || {
    echo "尝试使用 pip install..."
    pip install --user PyPDF2 pdfplumber
}

# 安装 Streamlit
echo "安装 Streamlit..."
python3 -m pip install --user streamlit || {
    pip install --user streamlit
}

# 安装其他依赖
echo "安装其他依赖..."
python3 -m pip install --user openai networkx requests pandas || {
    pip install --user openai networkx requests pandas
}

echo ""
echo "=========================================="
echo "验证安装..."
echo "=========================================="

python3 -c "
try:
    import PyPDF2
    print('✓ PyPDF2')
except:
    print('✗ PyPDF2')

try:
    import pdfplumber
    print('✓ pdfplumber')
except:
    print('✗ pdfplumber')

try:
    import streamlit
    print('✓ streamlit')
except:
    print('✗ streamlit')

try:
    import openai
    print('✓ openai')
except:
    print('✗ openai')

try:
    import networkx
    print('✓ networkx')
except:
    print('✗ networkx')
"

echo ""
echo "=========================================="
echo "安装完成！"
echo "=========================================="
echo ""
echo "启动 Web 应用:"
echo "  streamlit run app.py"
echo ""

