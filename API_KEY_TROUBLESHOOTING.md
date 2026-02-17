# API Key 问题排查指南

## 常见错误

### 错误 1: 401 - Invalid API Key

**错误信息**:
```
Error code: 401 - {'error': {'message': 'Incorrect API key provided...'}}
```

**可能原因**:
1. API Key 输入时包含多余的空格
2. API Key 格式不正确
3. API Key 已过期或无效
4. API Key 被撤销

**解决方案**:

1. **检查 API Key 格式**
   - 正确的格式：`sk-proj-...` 或 `sk-...`
   - 长度：通常 50+ 字符
   - 不应包含空格或换行符

2. **清理 API Key**
   ```python
   # 去除首尾空格
   api_key = api_key.strip()
   ```

3. **验证 API Key**
   - 访问 https://platform.openai.com/account/api-keys
   - 检查 Key 是否仍然有效
   - 如果无效，创建新的 API Key

4. **重新输入**
   - 在 Web 应用的侧边栏重新输入 API Key
   - 确保复制完整，没有遗漏字符

## 使用步骤

### 1. 获取 API Key

1. 访问 https://platform.openai.com/account/api-keys
2. 登录您的 OpenAI 账户
3. 点击 "Create new secret key"
4. 复制完整的 API Key（只显示一次！）

### 2. 在 Web 应用中设置

1. 打开 Web 应用
2. 在左侧边栏找到 "OpenAI API Key" 输入框
3. 粘贴 API Key（确保没有多余空格）
4. 系统会自动验证格式

### 3. 验证设置

- 如果看到 "✓ API Key 已设置（格式正确）"，说明设置成功
- 如果看到错误提示，请检查上述问题

## 代码改进

应用已添加以下改进：

1. **自动清理**: 自动去除 API Key 首尾空格
2. **格式验证**: 检查 API Key 是否以 'sk-' 开头
3. **错误提示**: 更清晰的错误信息
4. **格式检查**: 验证 API Key 长度

## 测试 API Key

可以使用以下 Python 代码测试 API Key：

```python
from openai import OpenAI

api_key = "your-api-key-here"  # 替换为您的 API Key
client = OpenAI(api_key=api_key)

try:
    response = client.models.list()
    print("✓ API Key 有效")
except Exception as e:
    print(f"✗ API Key 无效: {e}")
```

## 注意事项

1. **不要分享 API Key**: API Key 是私密信息，不要提交到代码仓库
2. **定期更换**: 如果怀疑泄露，立即撤销并创建新 Key
3. **使用环境变量**: 生产环境建议使用环境变量存储 API Key
4. **检查余额**: 确保 OpenAI 账户有足够余额

## 环境变量设置

如果不想在 Web 界面输入，可以设置环境变量：

```bash
# macOS/Linux
export OPENAI_API_KEY="sk-your-key-here"

# Windows
set OPENAI_API_KEY=sk-your-key-here
```

然后在 Web 应用中，API Key 会自动从环境变量读取。

---

**需要帮助？** 访问 https://platform.openai.com/docs/guides/error-codes

