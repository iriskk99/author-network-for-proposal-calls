# First Commit 命令指南

## 方法 1: 使用脚本（推荐）

```bash
cd "/Users/ke/Desktop/author network"
./FIRST_COMMIT.sh
```

## 方法 2: 手动执行命令

### 步骤 1: 初始化 Git 仓库

```bash
cd "/Users/ke/Desktop/author network"

# 如果已有 Git 仓库，先删除
rm -rf .git

# 初始化新仓库
git init
```

### 步骤 2: 添加所有文件

```bash
# 添加所有文件
git add .

# 检查状态
git status
```

### 步骤 3: 创建 First Commit

```bash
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
```

### 步骤 4: 验证提交

```bash
# 查看提交历史
git log --oneline

# 查看文件列表
git ls-files | wc -l
```

### 步骤 5: 添加远程仓库并推送

```bash
# 添加远程仓库（替换为你的仓库地址）
git remote add origin https://github.com/iriskk99/author-network-for-proposal-calls.git

# 推送到 GitHub
git push -u origin main
```

## 完整命令（一键执行）

```bash
cd "/Users/ke/Desktop/author network" && \
rm -rf .git && \
git init && \
git add . && \
git commit -m "Initial commit: UA Faculty Team Matching System

Features:
- Streamlit Web application for proposal team matching
- LLM-based proposal analysis using OpenAI
- OpenAlex API integration for faculty data
- Network science-based team recommendation algorithm
- PDF proposal parsing and extraction
- Comprehensive team matching with rationale generation" && \
echo "✓ First Commit 完成！" && \
echo "" && \
echo "下一步: git remote add origin YOUR_REPO_URL && git push -u origin main"
```

## 验证

提交后检查：

```bash
# 查看提交
git log --oneline -1

# 查看文件数
git ls-files | wc -l

# 查看状态
git status
```

## 注意事项

- ✅ 确保 `.gitignore` 已正确配置
- ✅ 确保没有敏感信息（API keys）
- ✅ 确保没有大文件（data/*.json）
- ✅ 确保工作目录干净

---

**执行**: `./FIRST_COMMIT.sh` 或按照上述步骤手动执行

