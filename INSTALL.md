# 安装说明

## 安装 PDF 处理库和 Web 应用依赖

由于系统权限限制，请手动运行以下命令安装依赖：

### 方法 1: 使用 pip 安装（推荐）

```bash
# 安装 PDF 处理库
pip install PyPDF2 pdfplumber

# 安装 Streamlit Web 框架
pip install streamlit

# 安装其他依赖
pip install openai networkx requests pandas
```

### 方法 2: 使用 requirements 文件安装

```bash
# 安装 Web 应用所有依赖
pip install -r requirements_web.txt

# 或者安装所有依赖
pip install -r requirements.txt
```

### 方法 3: 如果遇到权限问题

如果遇到权限错误，可以尝试：

```bash
# 使用 --user 标志安装到用户目录
pip install --user PyPDF2 pdfplumber streamlit

# 或者使用 conda（如果使用 Anaconda）
conda install -c conda-forge pypdf2 pdfplumber streamlit
```

## 验证安装

安装完成后，运行以下命令验证：

```bash
python -c "import PyPDF2; import pdfplumber; import streamlit; print('✓ 所有依赖已安装')"
```

## 启动 Web 应用

安装完成后，运行：

```bash
streamlit run app.py
```

应用将在浏览器中打开：`http://localhost:8501`

## 依赖说明

### 必需依赖

- **PyPDF2** 或 **pdfplumber**: PDF 文本提取
- **streamlit**: Web 应用框架
- **openai**: OpenAI API 客户端
- **networkx**: 网络分析
- **pandas**: 数据处理
- **requests**: HTTP 请求

### 可选依赖

- **pdfplumber**: 更强大的 PDF 处理（推荐，比 PyPDF2 更好）

## 故障排除

### 问题 1: Permission denied

**解决方案**:
```bash
pip install --user PyPDF2 pdfplumber streamlit
```

### 问题 2: ModuleNotFoundError

**解决方案**:
确保在正确的 Python 环境中安装：
```bash
# 检查 Python 版本
python --version

# 使用 python3
python3 -m pip install PyPDF2 pdfplumber streamlit
```

### 问题 3: 使用虚拟环境（推荐）

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# macOS/Linux:
source venv/bin/activate
# Windows:
# venv\Scripts\activate

# 安装依赖
pip install -r requirements_web.txt
```

---

**安装完成后，运行**: `streamlit run app.py`

