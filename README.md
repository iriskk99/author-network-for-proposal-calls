# UA Faculty Team Matching System

基于 LLM 和网络科学的教师团队自动匹配系统，用于响应资助提案。

## 功能特点

- 🔥 **PDF 提案解析**: 自动从 PDF 中提取提案信息
- 🤖 **LLM 智能分析**: 使用 OpenAI GPT-4o-mini 分析提案需求和教师数据
- 👥 **智能团队推荐**: 基于网络科学算法推荐最佳团队组合
- 🌐 **Web 应用**: Streamlit 交互式 Web 界面
- 📊 **真实数据**: 集成 OpenAlex API 获取真实教师研究数据

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements_web.txt
```

### 2. 运行 Web 应用

```bash
streamlit run app.py
```

应用将在浏览器中打开：`http://localhost:8501`

### 3. 使用步骤

1. 在侧边栏设置 OpenAI API Key
2. 上传提案 PDF 文件
3. 点击"开始分析"
4. 查看推荐的团队和下载报告

## 项目结构

```
.
├── app.py                      # Streamlit Web 应用
├── team_matcher.py             # 核心匹配算法
├── openai_integration.py        # OpenAI API 集成
├── openalex_author_fetcher.py  # OpenAlex API 集成
├── faculty_data_collector.py    # 教师数据收集
├── generate_full_report.py      # 报告生成脚本
├── requirements.txt             # 基础依赖
├── requirements_web.txt        # Web 应用依赖
└── README.md                   # 本文件
```

## 主要功能

### 1. PDF 提案解析
- 支持上传 NSF、NIH 等资助机构的提案 PDF
- 自动提取文本内容
- 使用 LLM 提取结构化信息

### 2. LLM 智能分析
- **提案分析**: 提取关键主题、所需专业知识
- **教师分析**: 分析教师与提案的匹配度
- **推荐理由**: 为每个团队生成个性化推荐理由
- **合作机制**: 生成专业的合作机制说明

### 3. 团队推荐算法
- 基于网络科学的团队匹配
- 考虑专业知识覆盖、互补性、合作潜力
- 多目标优化评分系统

### 4. 数据集成
- OpenAlex API: 获取真实教师研究数据
- 本地缓存: 提高数据访问速度
- 支持批量更新教师数据

## 技术栈

- **前端**: Streamlit
- **LLM**: OpenAI GPT-4o-mini
- **数据分析**: NetworkX, Pandas
- **PDF 处理**: PyPDF2 / pdfplumber
- **API 集成**: OpenAlex, OpenAI

## 文档

- [Web 应用使用指南](WEB_APP_GUIDE.md)
- [快速开始](START_WEB_APP.md)
- [安装说明](INSTALL.md)
- [API Key 问题排查](API_KEY_TROUBLESHOOTING.md)

## 依赖

### 必需依赖
- Python 3.8+
- streamlit
- openai
- networkx
- pandas
- PyPDF2 或 pdfplumber

### 安装

```bash
pip install streamlit openai networkx pandas PyPDF2 pdfplumber
```

或使用 requirements 文件：

```bash
pip install -r requirements_web.txt
```

## 使用示例

### 命令行生成报告

```bash
export OPENAI_API_KEY="your-api-key"
python generate_full_report.py
```

### Web 应用

```bash
streamlit run app.py
```

## 注意事项

- 需要有效的 OpenAI API Key
- PDF 必须是可提取文本的格式（非扫描图片）
- 每次分析会产生 API 调用费用（约 $0.10-0.30）
- 确保网络连接正常以访问 OpenAlex API

## 许可证

本项目仅供学术研究使用。

## 贡献

欢迎提交 Issue 和 Pull Request。

---

**开始使用**: `streamlit run app.py`
